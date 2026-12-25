"""Frozen study 6. Computing results never calls a tracked v1 output writer."""

import contextlib
import io
import json
import math
import shutil
import tempfile
from collections import Counter
from pathlib import Path
from statistics import mean

from evaluation import report
from evaluation.run import keyword
from rolematch import jobs, scoring, vectors
from rolematch.model_setup import MODEL, REVISION

from .fixtures import FAMILIES, ROOT, check


def replay():
    home = report.ROOT
    with tempfile.TemporaryDirectory() as scratch:
        try:
            report.ROOT = Path(scratch)
            shutil.copy(home / "keyword-v1.json", scratch)
            with contextlib.redirect_stdout(io.StringIO()):
                report.run()
            if (report.ROOT / "results-v1.json").read_bytes() != (
                home / "results-v1.json"
            ).read_bytes():
                raise ValueError("v1 differs")
        finally:
            report.ROOT = home


def grade(rows, method):
    scores = sorted(
        [r for r in rows if method in r],
        key=lambda r: (-(r[method] if r[method] is not None else -1), r["j"]),
    )
    top = scores[:5]

    def gain(items):
        return sum(
            (2 ** r["grade"] - 1) / math.log2(2 + k) for k, r in enumerate(items[:5])
        )

    ideal = gain(sorted(rows, key=lambda r: -r["grade"]))
    relevant = sum(r["grade"] >= 2 for r in rows)
    hits = sum(r["grade"] >= 2 for r in top)
    return dict(
        ndcg=gain(top) / ideal if ideal else None,
        recall=hits / relevant if relevant else None,
        precision=hits / 5,
        retained=len(scores),
        top=[r["j"] for r in top],
    )


def summary(rows, indices, methods):
    queries = {
        i: {m: grade([r for r in rows if r["i"] == i], m) for m in methods}
        for i in indices
    }

    def macro(ids):
        return {
            m: {
                name: round(
                    mean(x for i in ids if (x := queries[i][m][name]) is not None), 5
                )
                for name in ("ndcg", "recall", "precision", "retained")
            }
            for m in methods
        }

    return dict(
        queries=queries,
        macro=macro(indices),
        families={
            family: macro([i for i in indices if (i if i < 6 else (i - 6) // 2) == k])
            for k, family in enumerate(FAMILIES)
        },
    )


def alternatives(group):
    # The frozen taxonomy includes CI/CD as one skill.
    return {group} if group in scoring.ALIASES["skills"] else set(group.split("/"))


def evidence_metrics(a, profile, spec, counts):
    for kind in ("required", "preferred"):
        for group in spec[kind]:
            terms = alternatives(group)
            accepted = {
                str(n)
                for n, line in enumerate(profile["acceptable"])
                if terms.intersection(line)
            }
            matches = [
                x
                for x in a
                if x["kind"] == kind and x["group"] == " or ".join(sorted(terms))
            ]
            if not accepted:
                counts["missing_gold"] += 1
                counts["missing_found"] += any(x["state"] == "missing" for x in matches)
            for x in matches:
                if x["state"] == "supported":
                    for cite in x["citations"]:
                        counts["cited"] += 1
                        counts["correct"] += cite["evidence_id"] in accepted
    counts["unresolved"] += sum(
        x["state"] in ("unknown", "ambiguous", "unverified") for x in a
    )
    counts["assessments"] += len(a)


def simulate(r):
    for percent in (40, 50, 60):
        if r["coverage"] >= percent / 100:
            r[str(percent)] = r["v2"]
    weights = dict(scoring.WEIGHTS, required=45, semantic=15)
    pairs = [(weights[k], v) for k, v in r["components"].items() if v is not None]
    r["alternate"] = (
        100 * sum(w * v for w, v in pairs) / sum(w for w, _ in pairs) if pairs else None
    )


def extraction(pool, expected):
    out = {}
    for kind in ("required", "preferred"):
        truth = {
            (j, n)
            for j in pool
            for n, x in enumerate(expected[j]["kinds"])
            if x == kind
        }
        found = {
            (j, n) for j in pool for n, x in enumerate(pool[j]) if x["kind"] == kind
        }
        hits = len(truth & found)
        out[kind] = dict(
            tp=hits,
            predicted=len(found),
            gold=len(truth),
            precision=hits / len(found),
            recall=hits / len(truth),
            f1=2 * hits / (len(truth) + len(found)),
        )
    return out


def skill_extraction(pool, expected):
    # Post-hoc group check supplements the frozen line classification metric.
    out = {}
    for kind in ("required", "preferred"):
        truth = {
            (j, tuple(sorted(alternatives(g)))) for j in pool for g in expected[j][kind]
        }
        found = {
            (j, group)
            for j in pool
            for req, group, _ in scoring.lexical([], pool[j], strict=True)
            if req["kind"] == kind
        }
        hits = len(truth & found)
        out[kind] = dict(
            tp=hits,
            predicted=len(found),
            gold=len(truth),
            precision=hits / len(found),
            recall=hits / len(truth),
            f1=2 * hits / (len(found) + len(truth)),
        )
    return out


def evaluate():
    check()
    d = json.loads((ROOT / "corpus.json").read_text())
    gold = json.loads((ROOT / "labels.json").read_text())
    enc = vectors.Encoder()
    profiles = []
    listings = []
    unique = {}
    for p in d["people"]:
        ev = [
            dict(
                id=str(n),
                text=x["text"],
                section=x["section"],
                locator=f"line {n + 1}",
                review_state="reviewed" if x["reviewed"] else "unreviewed",
                start=0,
                end=len(x["text"]),
            )
            for n, x in enumerate(p["lines"])
        ]
        left = vectors.chunks(ev, enc.tokenizer)
        profiles.append((ev, left))
        unique.update({x.digest: x.input for x in left})
    for j, role in enumerate(d["jobs"]):
        reqs = [
            dict(x, id=f"{j}-{n}", reviewed=True)
            for n, x in enumerate(jobs.requirements("\n".join(role["lines"])))
        ]
        right = vectors.chunks(reqs, enc.tokenizer, True)
        listings.append((reqs, right))
        unique.update({x.digest: x.input for x in right})
    vec = dict(zip(unique, enc.encode(list(unique.values())), strict=True))
    result = dict(
        profile=scoring.PROFILE,
        weights=scoring.WEIGHTS,
        reference="2026-12",
        model=MODEL,
        revision=REVISION,
        policy=vectors.POLICY,
        rows=[],
    )
    for side, people, roles in [
        ("dev", range(6), range(18)),
        ("held", range(6, 18), range(18, 36)),
    ]:
        count = Counter()
        eligibility = Counter()
        cover = Counter()
        rows = []
        for i in people:
            p = gold["profiles"][i]
            ev, left = profiles[i]
            for j, (reqs, right) in enumerate(listings):
                candidates = vectors.retrieve(left, right, vec)
                args = (d["jobs"][j]["title"], ev, reqs, candidates)
                one = scoring.assess(*args)
                two = scoring.assess(*args, reference="2026-12")
                r = dict(
                    i=i,
                    j=j,
                    grade=p["grade"][j],
                    keyword=keyword(ev, reqs),
                    semantic=two["components"]["semantic"],
                    v1=one["score"],
                    v2=two["score"],
                    coverage=two["coverage"],
                    eligibility=two["eligibility"],
                    components=two["components"],
                )
                result["rows"].append(r)
                if j not in roles:
                    continue
                rows.append(r)
                spec = gold["roles"][j]
                evidence_metrics(two["assessments"], p, spec, count)
                expected = spec["eligibility"]
                if expected == "sponsorship":
                    expected = p["sponsorship"]
                eligibility[expected + " -> " + r["eligibility"]] += 1
                cover[str(r["coverage"])] += 1
                r["states"] = [x["state"] for x in two["assessments"]]
                if side == "dev":
                    simulate(r)
        methods = ["keyword", "semantic", "v1", "v2"]
        if side == "dev":
            methods += ["40", "50", "60", "alternate"]
        result[side] = dict(
            **summary(rows, people, methods),
            coverage=cover,
            eligibility=eligibility,
            evidence=count,
            skill_groups=skill_extraction(
                {j: listings[j][0] for j in roles}, gold["roles"]
            ),
            extraction=extraction({j: listings[j][0] for j in roles}, gold["roles"]),
        )
    return result


if __name__ == "__main__":
    replay()
    print("v1 byte-identical")
    result = evaluate()
    path = ROOT / "results.json"
    raw = (
        json.dumps(result, sort_keys=True, allow_nan=False, separators=(",", ":"))
        + "\n"
    )
    if path.exists():
        if path.read_text() != raw:
            raise ValueError("Review numerical drift before replacing results")
    else:
        path.write_text(raw)
    print("v2", len(result["rows"]), result["held"]["macro"])
