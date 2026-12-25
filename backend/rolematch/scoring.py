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
PROFILE = "hybrid-v2"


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


def interval_months(lines, reference=REFERENCE):
    months = set()

    def month(s):
        year, m = map(int, s.split("-"))
        return year * 12 + m

    for text in lines:
        for a, b in re.findall(
            r"\b((?:19|20)\d\d-(?:0[1-9]|1[0-2]))\s*(?:to|[-–—])\s*((?:19|20)\d\d-(?:0[1-9]|1[0-2])|present)\b",
            norm(text),
        ):
            end = month(reference if b == "present" else b)
            if end <= month(reference):
                months.update(range(month(a), end + 1))
    return len(months) or None


def weighted(components):
    denominator = sum(WEIGHTS[k] for k, v in components.items() if v is not None)
    total = sum(WEIGHTS[k] * v for k, v in components.items() if v is not None)
    return (100 * total / denominator if denominator else None, denominator / 100)


# v1 callers omit the reference and retain the frozen rules. Online matches use v2.
DOUBT = re.compile(
    r"n['’]t\b|\?|\b(?:unable|lack(?:ing|ed)?|none|except|limited|incomplete|in progress|pending|ongoing|candidate|coursework|expected|pursuing|preparing|studying|exam|training|expired|revoked|scheduled|planned|seeking|goal|failed|unclear|maybe|might|currently enrolled|will|would|could)\b"
)


def uncertain(text):
    return bool(UNCERTAIN.search(text) or DOUBT.search(text))


def unclear_group(line):
    # Admit only flat OR alternatives or parenthesized OR clauses joined by AND.
    text = norm(line)
    if re.search(r"\band/or\b|[|&]", text):
        return True
    if re.search(r"\band\b|,|;", text) and any(
        not SKILLS[1].search(p) for p in re.split(r"\band\b|,|;", text)
    ):
        return True
    if not re.search(r"\bor\b|[()]", text):
        return False
    for part in re.split(r",|;|\band\b", text):
        if re.search(r"\bor\b", part):
            if part != text and not re.search(r"\([^()]*\bor\b[^()]*\)", part):
                return True
            if any(
                len(list(SKILLS[1].finditer(alt))) != 1
                for alt in re.split(r"\bor\b", part)
            ):
                return True
        if part.count("(") != part.count(")") or part.count("(") > 1:
            return True
    return False


def ambiguous_requirement(text):
    years = re.findall(r"\byears?\b", text)
    if years and (len(years) != 1 or re.search(r"\bor\b|\d\s*[-–.]\s*\d", text)):
        return True
    if re.search(r"\b(?:certified|certifications?|certificates?)\b", text) and skills(
        text
    ) != {"cka"}:
        return True
    return uncertain(text) or unclear_group(text)


def lexical(evidence, requirements, *, strict=False):
    found = {}
    for item in evidence:
        if strict and (
            item["review_state"] != "reviewed" or uncertain(norm(item["text"]))
        ):
            continue
        if item["section"] not in {"unknown", "education"}:
            for term in skills(item["text"]):
                if term == "cka" and item["section"] != "certifications":
                    continue
                if (
                    strict
                    and term == "cka"
                    and not re.fullmatch(
                        r"(?:earned |obtained |active )?(?:cka|certified kubernetes administrator)[.]?",
                        norm(item["text"]),
                    )
                ):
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
        if UNCERTAIN.search(norm(line)) or (
            strict and ambiguous_requirement(norm(line))
        ):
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


def assess(title, evidence, requirements, candidates, *, reference=None):
    from .vectors import is_duty

    strict = reference is not None
    hits = lexical(evidence, requirements, strict=strict)
    if strict:
        rejected = {str(e["id"]) for e in evidence if e["review_state"] != "reviewed"}
        candidates = {
            k: [dict(p, reviewed=str(p["evidence_id"]) not in rejected) for p in rows]
            for k, rows in candidates.items()
        }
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
                and (not strict or (e in reviewed and not uncertain(norm(e["text"]))))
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
        elif strict and ambiguous_requirement(text):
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
                and (not strict or not uncertain(norm(e["text"])))
                and interval_months([e["text"]], reference or REFERENCE)
            ]
            months = interval_months(
                [e["text"] for e in relevant], reference or REFERENCE
            )
            values[
                "preferred" if strict and kind == "preferred" else "experience"
            ].append(min(1, (months or 0) / needed))
            record(
                "unknown"
                if months is None
                else "supported"
                if months >= needed
                else "shortfall",
                relevant,
                f"{months if months else 'unknown'} / {needed} months",
            )
        elif strict and re.search(r"\b(?:bachelor|master|phd|degree)", text):
            degrees = set(re.findall(r"\b(bachelor|master|phd)\b", text))
            proof = []
            if len(degrees) == 1 and re.fullmatch(
                r"(?:(?:required|preferred):\s*)?(?:a )?(?:bachelor|master|phd)(?:['’]s)?(?: degree)?[.]?",
                text,
            ):
                degree = next(iter(degrees))
                for e in reviewed:
                    value = norm(e["text"])
                    if (
                        e["section"] == "education"
                        and not uncertain(value)
                        and re.fullmatch(
                            rf"(?:earned|completed|awarded) (?:a )?{degree}(?:['’]s)?(?: degree)?(?: in [\w -]+)?[.]?",
                            value,
                        )
                    ):
                        proof = [e]
                        break
            values["preferred" if kind == "preferred" else "education"].append(
                int(bool(proof))
            )
            record("supported" if proof else "unknown", proof)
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
                and (not strict or not uncertain(norm(e["text"])))
                and re.search(r"\b" + level + r"\b", norm(e["text"]))
                and not UNCERTAIN.search(norm(e["text"]))
            ]
            values[
                "preferred" if strict and kind == "preferred" else "experience"
            ].append(int(bool(proof)))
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
    if strict:
        for item in role_proofs:
            item["reviewed"] = True
        for a in assessments:
            for item in a["citations"]:
                item["reviewed"] = True
        warnings.append(
            "Reviewed categories are user classifications, not independent credential verification."
        )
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
