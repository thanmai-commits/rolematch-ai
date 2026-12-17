"""Pure, deterministic lexical and rubric operations."""

import json
import re
import unicodedata
from pathlib import Path

ALIASES = json.loads(Path(__file__).with_name("aliases.json").read_text())
WEIGHTS = {
    "required": 35,
    "semantic": 25,
    "experience": 20,
    "preferred": 10,
    "education": 5,
    "role": 5,
}
REFERENCE = "2026-12"
PROFILE = "hybrid-v1"


def norm(text):
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split())


def lookup(category):
    values = {}
    for name, aliases in ALIASES[category].items():
        for alias in aliases + ([] if name == "actions" else [name]):
            key = norm(alias)
            if key in values and values[key] != name:
                raise ValueError("Ambiguous alias")
            values[key] = name
    pattern = "|".join(map(re.escape, sorted(values, key=len, reverse=True)))
    return values, re.compile(r"(?<![\w+#])(" + pattern + r")(?![\w+#])")


SKILLS = lookup("skills")
ROLES = lookup("roles")
UNCERTAIN = re.compile(
    r"\b(no|not|never|without|lack|lacks|unfamiliar|objective|learning|learn|training goal|aim to|aspiring|intend|plan to|interested in|keywords only|wish to|exposure only)\b"
)


GO_VERB = re.compile(r"\bgo (?:to|into|on|through|ahead|live|beyond|back|out)\b")


def mentions(text, index=SKILLS):
    names, pattern = index
    for clause in re.split(r"[.;!?\n]", unicodedata.normalize("NFKC", text)):
        cleaned = norm(clause)
        if UNCERTAIN.search(cleaned):
            continue
        for hit in pattern.finditer(cleaned):
            raw = hit[1]
            if raw == "go" and (
                GO_VERB.search(cleaned)
                or (not re.search(r"\bGo\b", clause) and cleaned != "go")
            ):
                continue
            yield names[raw]


def skills(text):
    return set(mentions(text))


def groups(line):
    result = []
    for part in re.split(r",|;|\band\b", norm(line)):
        hits = list(dict.fromkeys(SKILLS[0][m[1]] for m in SKILLS[1].finditer(part)))
        if GO_VERB.search(part):
            hits = [t for t in hits if t != "go"]
        options = (
            [tuple(sorted(hits))]
            if hits and re.search(r"\bor\b", part)
            else [(v,) for v in hits]
        )
        for item in options:
            if item not in result:
                result.append(item)
    return result


def interval_months(lines):
    months = set()

    def month(s):
        year, m = map(int, s.split("-"))
        return year * 12 + m

    for text in lines:
        for a, b in re.findall(
            r"\b((?:19|20)\d\d-(?:0[1-9]|1[0-2]))\s*(?:to|[-–—])\s*((?:19|20)\d\d-(?:0[1-9]|1[0-2])|present)\b",
            norm(text),
        ):
            end = month(REFERENCE if b == "present" else b)
            if end <= month(REFERENCE):
                months.update(range(month(a), end + 1))
    return len(months) or None


def weighted(components):
    denominator = sum(WEIGHTS[k] for k, v in components.items() if v is not None)
    total = sum(WEIGHTS[k] * v for k, v in components.items() if v is not None)
    return (100 * total / denominator if denominator else None, denominator / 100)


def lexical(evidence, requirements):
    found = {}
    for item in evidence:
        if item["section"] not in {"unknown", "education"}:
            for term in skills(item["text"]):
                if term == "cka" and item["section"] != "certifications":
                    continue
                found.setdefault(term, item)
    result = []
    seen = set()
    for req in requirements:
        kind = req["kind"]
        line = req["concept"]
        if kind not in ("required", "preferred") or re.search(
            r"\byears?\b|bachelor|master|degree", norm(line)
        ):
            continue
        if UNCERTAIN.search(norm(line)):
            continue
        for group in groups(line):
            if (kind, group) in seen:
                continue
            seen.add((kind, group))
            proof = next((found[s] for s in group if s in found), None)
            result.append((req, group, proof))
    return result


def citation(item):
    return dict(
        evidence_id=str(item["id"]),
        **{k: item[k] for k in ("text", "locator", "start", "end")},
    )


def assess(title, evidence, requirements, candidates):
    from .vectors import is_duty

    hits = lexical(evidence, requirements)
    values = {k: [] for k in WEIGHTS}
    assessments = []
    warnings = []
    eligibility = []
    reviewed = [e for e in evidence if e["review_state"] == "reviewed"]
    roles = set(mentions(title, ROLES))
    role_proofs = []
    for role in sorted(roles):
        found = next(
            (
                e
                for e in evidence
                if e["section"] in ("experience", "projects")
                and role in mentions(e["text"], ROLES)
            ),
            None,
        )
        values["role"].append(int(bool(found)))
        if found:
            role_proofs.append(citation(found))
    for req in requirements:
        key = str(req["id"])
        line = req["concept"]
        kind = req["kind"]
        text = norm(line)
        nearest = candidates.get(key, [])
        outcome = dict(
            reviewed=req.get("reviewed", False),
            requirement_id=key,
            requirement=line,
            kind=kind,
            source_span=req["source_span"],
            candidates=nearest,
        )

        def record(state, proofs=(), group=None):
            assessments.append(
                dict(
                    **outcome,
                    group=group,
                    state=state,
                    citations=[citation(p) for p in proofs],
                )
            )

        if kind == "eligibility":
            state = "unknown"
            proof = []
            if re.search(r"no (?:visa )?sponsorship|without sponsorship", text):
                for e in reviewed:
                    if re.search(
                        r"\bi (need|require) (visa )?sponsorship\b", norm(e["text"])
                    ):
                        state, proof = "conflict", [e]
                        break
                    if re.search(
                        r"\bi do not (need|require) (visa )?sponsorship\b",
                        norm(e["text"]),
                    ):
                        state, proof = "meets", [e]
            eligibility.append(state)
            record(state, proof)
        elif kind == "unknown":
            if is_duty(line):
                values["semantic"].append(
                    max(0, nearest[0]["similarity"]) if nearest else 0
                )
                record("candidate" if nearest else "missing")
            else:
                record("ambiguous")
        elif years := re.search(r"\b([1-9]\d?)\+? years?\b", text):
            needed = 12 * int(years[1])
            terms = skills(line)
            # Without a recognized target, only explicitly generic tenure is scorable.
            generic = re.fullmatch(
                r"(?: of)?(?: professional| work)?(?: experience)?[.]?",
                text[years.end() :],
            )
            relevant = [
                e
                for e in reviewed
                if e["section"] == "experience"
                and ((not terms and generic) or (terms and terms <= skills(e["text"])))
                and interval_months([e["text"]])
            ]
            months = interval_months([e["text"] for e in relevant])
            values["experience"].append(min(1, (months or 0) / needed))
            record(
                "unknown"
                if months is None
                else "supported"
                if months >= needed
                else "shortfall",
                relevant,
                f"{months if months else 'unknown'} / {needed} months",
            )
        elif re.search(r"bachelor|master|degree", text):
            degrees = {d for d in ["bachelor", "master", "phd"] if d in text}
            proof = [
                e
                for e in evidence
                if e["section"] == "education"
                and any(d in norm(e["text"]) for d in degrees)
                and not UNCERTAIN.search(norm(e["text"]))
            ]
            values["education"].append(int(bool(proof)))
            record("supported" if proof else "missing", proof[:1])
        elif re.search(r"\b(senior|junior|staff)\b", text) and not groups(line):
            level = re.search(r"\b(senior|junior|staff)\b", text)[1]
            proof = [
                e
                for e in reviewed
                if e["section"] == "experience"
                and re.search(r"\b" + level + r"\b", norm(e["text"]))
                and not UNCERTAIN.search(norm(e["text"]))
            ]
            values["experience"].append(int(bool(proof)))
            record("supported" if proof else "unknown", proof[:1])
        else:
            selected = [(g, p) for r, g, p in hits if r is req]
            if not selected:
                if groups(line):
                    record("duplicate" if not UNCERTAIN.search(text) else "ambiguous")
                else:
                    values[kind].append(0)
                    record("unverified")
            for group, proof in selected:
                values[kind].append(int(bool(proof)))
                record(
                    "supported" if proof else "missing",
                    [proof] if proof else [],
                    " or ".join(group),
                )
    components = {k: sum(v) / len(v) if v else None for k, v in values.items()}
    score, coverage = weighted(components)
    if any(e["review_state"] != "reviewed" for e in evidence):
        warnings.append("Contains unreviewed resume evidence.")
    if any(a["state"] in {"ambiguous", "unknown", "unverified"} for a in assessments):
        warnings.append("Review unresolved requirements.")
    state = next(
        (s for s in ("conflict", "unknown", "meets") if s in eligibility),
        "not applicable",
    )
    return dict(
        score=score,
        coverage=coverage,
        partial=coverage < 0.5,
        components=components,
        eligibility=state,
        assessments=assessments,
        role_citations=role_proofs,
        warnings=warnings,
    )
