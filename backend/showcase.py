"""Generate the static, fictional walkthrough. No document, database or URL inputs."""

import hashlib
import json
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

from rolematch import generation, jobs, matches, resumes, scoring, vectors
from rolematch.contracts import Span
from rolematch.model_setup import MODEL, REVISION

SOURCE = "d0a8bddb598fa5534c31aa23a80518b2e4b4b64d"
MONTH = "2026-12"
PROFILES = {
    "Systems student": "Skills\nLinux, Python, Git, Docker\nProjects\nBuilt a campus lab monitor with Python on Linux.\nRan Docker containers for the student platform.",
    "Cloud intern": "Skills\nAWS, Terraform, Linux, Bash\nExperience\nCloud infrastructure intern at Fictional Orchard, 2025-05 to 2025-08\nProvisioned a sandbox with Terraform and AWS.",
}
ROLES = [
    (
        "Platform engineer",
        "Paper Kite Lab",
        "Required: Linux\nRequired: Docker\nPreferred: Terraform\nYou will maintain the student platform.",
        ["Saved", "Applied", "Interviewing"],
    ),
    (
        "Cloud associate",
        "Cedar Atlas",
        "Required: AWS\nRequired: Linux\nPreferred: Terraform\nYou will deploy cloud infrastructure.\nEligibility: Security clearance",
        ["Saved"],
    ),
    (
        "Reliability intern",
        "Comet Workshop",
        "Required: Linux\nRequired: Terraform\nPreferred: Python\nYou will monitor service health.",
        ["Saved", "Applied"],
    ),
]


def identifier(text):
    return uuid5(NAMESPACE_URL, "rolematch:fictional:" + text)


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def scenario(encoder, text):
    spans = [
        Span(**dict(x, id=identifier(text + str(i)), review_state="reviewed"))
        for i, x in enumerate(resumes.spans("txt", [text]))
    ]
    ev = [s.model_dump() for s in spans]
    left = vectors.chunks(ev, encoder.tokenizer)
    rows = []
    for title, company, description, history in ROLES:
        req = [
            dict(x, id=identifier(title + str(i)), reviewed=True)
            for i, x in enumerate(jobs.requirements(description))
        ]
        pair = matches.Pair(
            version_id=identifier(text),
            revision_id=identifier(description),
            reference_date=MONTH,
        )
        right = vectors.chunks(req, encoder.tokenizer, True)
        unique = {x.digest: x.input for x in left + right}
        values = dict(zip(unique, encoder.encode(list(unique.values())), strict=True))
        result = scoring.assess(
            title, ev, req, vectors.retrieve(left, right, values), reference=MONTH
        )
        assessments = [matches.Assessment(**x) for x in result["assessments"]]
        blocks = generation.blocks_for(spans, assessments)
        approved = sorted(
            (b for b in blocks if b.supports or b.section != "skills"),
            key=lambda b: (b.priority, b.spans[0].start),
        )
        order = generation.template(approved)
        by_id = {b.id: b for b in approved}
        rows.append(
            dict(
                title=title,
                company=company,
                description=description,
                history=[
                    dict(status=s, date=f"2026-12-{i * 5 + 2:02}")
                    for i, s in enumerate(history)
                ],
                fixture_hash=digest(json.dumps([title, company, description, history])),
                id=str(identifier(text + title)),
                **pair.model_dump(mode="json"),
                config_hash=matches.identity(pair),
                historical=False,
                **result,
                draft=[by_id[o.id].model_dump(mode="json") for o in order],
            )
        )
    return dict(resume=text, fixture_hash=digest(text), rows=rows)


def build():
    encoder = vectors.Encoder()
    return dict(
        schema_version=1,
        source_revision=SOURCE,
        model=MODEL,
        model_revision=REVISION,
        scoring_profile=scoring.PROFILE,
        weights=scoring.WEIGHTS,
        chunk_policy=vectors.POLICY,
        template=generation.TEMPLATE,
        scenarios=[
            dict(label=name, **scenario(encoder, text))
            for name, text in PROFILES.items()
        ],
    )


if __name__ == "__main__":
    out = Path(__file__).resolve().parents[1] / "frontend/src/showcase.json"
    out.write_text(
        json.dumps(build(), indent=2, sort_keys=True, allow_nan=False) + "\n"
    )
