"""Deterministic Studio policy. Provider handles are scoped to a single plan."""

from collections import defaultdict
from itertools import groupby
from typing import Literal
from uuid import UUID

from fastapi import HTTPException
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select

from . import jobs, matches, resumes
from .contracts import Review, Section, Span
from .schema import revision
from .scoring import groups
from .storage import one
from .vectors import is_duty

TEMPLATE = "blocks-v1"
PROMPT = "select-v1"
Mode = Literal["template", "ollama", "gemini"]
# Exact fictional pair admitted by the mock Gemini transport. No client label or flag.
EXAMPLE_RESUME = "Skills\nLinux, Python\nExperience\nFictional Labs 2020-01 to 2021-05\nMaintained Linux hosts."
EXAMPLE_JOB = (
    "Required: Linux\nPreferred: Python\nRequired: Terraform\nYou will operate servers."
)


class Preference(Review):
    provider: Mode = "template"


class Selection(Preference):
    approved_ids: list[UUID] = Field(min_length=1, max_length=24)


class Generate(Selection):
    approval: str | None = Field(None, max_length=100)


class Consent(Selection):
    payload_hash: str = Field(pattern="^[0-9a-f]{64}$")
    confirm: Literal[True]


class Operation(Review):
    op: Literal["select"] = "select"
    id: UUID


class SourceBlock(BaseModel):
    id: UUID
    section: Section
    spans: list[Span]


class Block(SourceBlock):
    supports: list[str]
    related: list[str]
    priority: int


class Studio(BaseModel):
    match_id: UUID
    version_id: UUID
    revision_id: UUID
    historical: bool
    reviewed: bool
    eligibility: str
    blocks: list[Block]
    gaps: list[matches.Assessment]
    fictional: bool


class Preview(BaseModel):
    operations: list[Operation]
    model: str
    payload: str
    payload_hash: str


class Proposed(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    op: Literal["select"]
    id: str = Field(pattern=r"^e(?:[0-9]|1[0-9]|2[0-3])$")


class Proposal(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    operations: list[Proposed] = Field(min_length=1, max_length=24)


def blocks_for(spans, assessments):
    support = defaultdict(dict)
    related = defaultdict(dict)
    for a in assessments:
        if not a.reviewed or a.kind == "eligibility":
            continue
        if a.state == "supported":
            # A citation for one skill group cannot prove the whole job line.
            # Inspect the original line because matching can deduplicate groups.
            label = a.requirement
            if a.group:
                criteria = groups(a.requirement)
                if len(criteria) > 1 and any(
                    " or ".join(g) == a.group for g in criteria
                ):
                    label = f"{a.kind.capitalize()}: {a.group}"
            for cite in a.citations:
                support[cite.evidence_id][label] = 0 if a.kind == "required" else 2
        for cite in a.candidates:
            related[cite.evidence_id][a.requirement] = (
                1 if is_duty(a.requirement) else 3
            )
    # Work history and other contextual sections are indivisible, in source order.
    result = []
    for section, items in groupby(spans, key=lambda e: e.section):
        group = list(items)
        if section == "unknown":
            continue
        for unit in [[e] for e in group] if section == "skills" else [group]:
            if any(e.review_state != "reviewed" for e in unit):
                continue
            explicit = {k: v for e in unit for k, v in support[e.id].items()}
            similar = {
                k: v
                for e in unit
                for k, v in related[e.id].items()
                if k not in explicit
            }
            priority = min([*explicit.values(), *similar.values()], default=4)
            result.append(
                Block(
                    id=unit[0].id,
                    section=section,
                    spans=unit,
                    supports=list(explicit)[:8],
                    related=list(similar)[:3],
                    priority=priority,
                )
            )
    return result


def inspect(c, key):
    m = matches.load(c, key)
    r = resumes.detail(c, m.version_id)
    parent = one(c, select(revision).where(revision.c.id == m.revision_id)).job_id
    j = jobs.detail(c, parent, m.revision_id)
    req = {a.id: a for a in j.requirements}
    reviewed = (
        bool(req)
        and all(a.reviewed for a in req.values())
        and set(req) == {a.requirement_id for a in m.assessments}
    )
    if any(
        a.requirement_id not in req
        or a.requirement != req[a.requirement_id].concept
        or a.kind != req[a.requirement_id].kind
        or not a.reviewed
        for a in m.assessments
    ):
        reviewed = False
    if any(r.extracted_text[e.start : e.end] != e.text for e in r.evidence):
        raise HTTPException(409)
    return Studio(
        match_id=m.id,
        version_id=m.version_id,
        revision_id=m.revision_id,
        historical=m.historical,
        reviewed=reviewed,
        eligibility=m.eligibility,
        blocks=blocks_for(r.evidence, m.assessments),
        gaps=[
            a
            for a in m.assessments
            if a.state not in {"supported", "duplicate", "meets"}
        ],
        fictional=r.extracted_text == EXAMPLE_RESUME
        and j.description == EXAMPLE_JOB
        and j.title == "Example",
    )


def select_blocks(studio: Studio, body: Selection, limit: int) -> list[Block]:
    if studio.historical or not studio.reviewed:
        raise HTTPException(409)
    ids = set(body.approved_ids)
    chosen = [b for b in studio.blocks if b.id in ids]
    if len(chosen) != len(ids) or len(ids) != len(body.approved_ids):
        raise HTTPException(422)
    spans = [s for b in chosen for s in b.spans]
    if len(spans) > 64 or sum(len(s.text.encode()) for s in spans) > limit:
        raise HTTPException(413)
    return sorted(chosen, key=lambda b: (b.priority, b.spans[0].start))


def order_check(blocks: list[SourceBlock], order: list[UUID], status: int):
    if len(set(order)) != len(order) or not set(order) <= {b.id for b in blocks}:
        raise HTTPException(status)
    for section in {"experience", "education", "projects", "certifications"}:
        original = sorted(
            (b for b in blocks if b.section == section and b.id in order),
            key=lambda b: b.spans[0].start,
        )
        selected = {b.id for b in original}
        if [b.id for b in original] != [i for i in order if i in selected]:
            raise HTTPException(status)


def template(blocks: list[Block]) -> list[Operation]:
    # First occurrence sets section priority. Keep each section together.
    sections = defaultdict(list)
    for b in blocks:
        sections[b.section].append(b)
    result = []
    for section, items in sections.items():
        if section != "skills":
            items.sort(key=lambda b: b.spans[0].start)
        result.extend(Operation(id=b.id) for b in items)
    return result
