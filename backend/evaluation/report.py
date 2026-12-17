import json
from collections import Counter
from statistics import mean

from rolematch.scoring import assess
from rolematch.vectors import Encoder, checked, chunks, retrieve

from .run import ROOT, baseline, corpus, keyword, pair, pools, ranking


def ratio(n, d):
    return round(n / d, 5) if d else None


def metrics(counts):
    out = {}
    for kind in ("required", "preferred"):
        tp, actual, expected = [counts[kind + n] for n in ("tp", "pred", "gold")]
        out[kind] = dict(
            n=expected,
            precision=ratio(tp, actual),
            recall=ratio(tp, expected),
            f1=ratio(2 * tp, actual + expected),
        )
    for name in ("proof", "top_candidate", "missing"):
        out[name] = dict(
            n=counts[name], rate=ratio(counts[name + "correct"], counts[name])
        )
    return out


def run():
    data = corpus()
    assert baseline() == json.loads((ROOT / "keyword-v1.json").read_text())
    model = Encoder()
    vectors = {}
    results = {}
    for i, p in enumerate(data["profiles"]):
        for j, q in enumerate(data["jobs"]):
            ev, req = pair(i, p, j, q)
            left = chunks(ev, model.tokenizer)
            right = chunks(req, model.tokenizer, True)
            missing = {
                c.digest: c.input for c in left + right if c.digest not in vectors
            }
            if missing:
                vectors.update(
                    {
                        k: checked(v)
                        for k, v in zip(
                            missing, model.encode(list(missing.values())), strict=True
                        )
                    }
                )
            result = assess(q["title"], ev, req, retrieve(left, right, vectors))
            score = result["score"]
            results[i, j] = dict(
                scores=[
                    keyword(ev, req),
                    result["components"]["semantic"],
                    score / 100,
                ],
                items=result["assessments"],
                partial=result["partial"],
                req=req,
            )
    output = {}
    for split, profiles, jobs in pools(data):
        row = {}
        all_counts = Counter()
        failures = []
        for i, p in profiles:
            counts = Counter()
            grades = [q["grades"][i] for j, q in jobs]
            scores = [results[i, j]["scores"] for j, q in jobs]
            ranks = {
                name: ranking(grades, list(col))
                for name, col in zip(
                    ["keyword", "semantic", "hybrid"], zip(*scores), strict=True
                )
            }
            for j, q in jobs:
                pair_result = results[i, j]
                for k, label in enumerate(q["labels"]):
                    # Count extraction once per posting, grouped by target job role.
                    if q["role"] == p["role"]:
                        gold = "required" if label == "experience" else label
                        actual = next(
                            (
                                r["kind"]
                                for r in pair_result["req"]
                                if r["concept"] == q["lines"][k]
                            ),
                            "absent",
                        )
                        counts[gold + "gold"] += 1
                        counts[actual + "pred"] += 1
                        counts[gold + "tp"] += int(actual == gold)
                for n, group in enumerate(q["groups"], 1):
                    acceptable = {
                        f"p{i}-{m}"
                        for m, s in enumerate(p["support"])
                        if set(s) & set(group)
                    }
                    a = next(
                        (
                            a
                            for a in pair_result["items"]
                            if a["requirement"] == q["lines"][n]
                        ),
                        None,
                    )
                    proofs = a["citations"] if a else []
                    for key, items in [
                        ("proof", proofs),
                        ("top_candidate", a["candidates"][:1] if a else []),
                    ]:
                        for x in items:
                            counts[key] += 1
                            counts[key + "correct"] += int(
                                x["evidence_id"] in acceptable
                            )
                    if not acceptable:
                        counts["missing"] += 1
                        counts["missingcorrect"] += int(
                            a is not None and a["state"] == "missing"
                        )
            best = sorted(range(len(jobs)), key=lambda k: -scores[k][2])[:5]
            for k in best:
                if grades[k] < 2:
                    failures.append([i, jobs[k][0], grades[k], round(scores[k][2], 4)])
            row[p["role"]] = dict(ranks=ranks, **metrics(counts))
            all_counts.update(counts)
        row["aggregate"] = dict(
            ranks={
                name: [mean(a["ranks"][name][m] for a in row.values()) for m in [0, 1]]
                for name in ranks
            },
            **metrics(all_counts),
        )
        output[split] = dict(
            metrics=row,
            false_positive_top5=failures,
            partial=sum(results[i, j]["partial"] for i, _ in profiles for j, _ in jobs),
        )
        print(split, row["aggregate"])
    output["pairs"] = [
        dict(
            profile=i,
            job=j,
            grade=data["jobs"][j]["grades"][i],
            scores=result["scores"],
        )
        for (i, j), result in results.items()
    ]
    (ROOT / "results-v1.json").write_text(json.dumps(output, indent=2) + "\n")
