"""Versioned, local-only match orchestration. One in-flight inference per process."""

import asyncio
import hashlib
import json
from datetime import UTC, datetime
from typing import Literal
from uuid import UUID

import numpy as np
from fastapi import APIRouter, HTTPException, Query, Request, Response
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import func, select
from sqlalchemy.dialects.sqlite import insert

from . import jobs, resumes, scoring, vectors
from .model_setup import MODEL, REVISION
from .schema import embedding, match_run, report, revision, source, version
from .storage import add, one, write

router = APIRouter(prefix="/api/v1")


class Pair(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    version_id: UUID
    revision_id: UUID
    scoring_profile: Literal["hybrid-v2"] = scoring.PROFILE
    reference_date: str = Field(
        default_factory=lambda: datetime.now(UTC).strftime("%Y-%m"),
        pattern=r"^(19|20)\d{2}-(0[1-9]|1[0-2])$",
    )


class Citation(BaseModel):
    evidence_id: UUID
    text: str
    locator: str
    start: int
    end: int
    reviewed: bool | None = None
    similarity: float | None = None


class Assessment(BaseModel):
    reviewed: bool
    requirement_id: UUID
    requirement: str
    kind: str
    source_span: str
    group: str | None
    state: str
    citations: list[Citation]
    candidates: list[Citation]


class Summary(Pair):
    scoring_profile: Literal["hybrid-v1", "hybrid-v2"]
    id: UUID
    job_id: UUID
    title: str
    historical: bool
    score: float | None
    partial: bool
    coverage: float
    eligibility: str


class Match(Summary):
    components: dict[str, float | None]
    role_citations: list[Citation]
    assessments: list[Assessment]
    warnings: list[str]
    model: str
    model_revision: str
    chunk_policy: str
    config_hash: str


class Page(BaseModel):
    items: list[Summary]
    next_cursor: int | None


def identity(pair):
    config = [
        MODEL,
        REVISION,
        vectors.POLICY,
        vectors.DIM,
        vectors.MAX_TOKENS,
        "cpu-f32-v1",
        scoring.ALIASES,
        scoring.WEIGHTS,
        pair.reference_date,
        pair.scoring_profile,
    ]
    return hashlib.sha256(json.dumps(config, sort_keys=True).encode()).hexdigest()


def historical(c, pair):
    v = one(c, select(version).where(version.c.id == pair.version_id))
    j = one(c, select(source).where(source.c.revision_id == pair.revision_id))
    return bool(
        c.scalar(
            select(func.max(version.c.sequence)).where(
                version.c.resume_id == v.resume_id
            )
        )
        != v.sequence
        or c.scalar(
            select(func.max(source.c.sequence)).where(source.c.job_id == j.job_id)
        )
        != j.sequence
    )


def load(c, key):
    payload = one(c, select(report).where(report.c.run_id == key)).payload
    owner = c.scalar(
        select(revision.c.job_id).where(revision.c.id == UUID(payload["revision_id"]))
    )
    pair = Match(**payload, id=key, job_id=owner, historical=False)
    stale = (
        pair.scoring_profile != scoring.PROFILE
        or historical(c, pair)
        or payload["config_hash"] != identity(pair)
    )
    return pair.model_copy(update={"historical": stale})


def existing(c, pair, config):
    return c.scalar(
        select(match_run.c.id).where(
            match_run.c.resume_version_id == pair.version_id,
            match_run.c.job_revision_id == pair.revision_id,
            match_run.c.config_hash == config,
        )
    )


def cache(c, left, right, config):
    found = {}
    stored = set()
    for pool, col in [
        (left, embedding.c.evidence_id),
        (right, embedding.c.requirement_id),
    ]:
        if not pool:
            continue
        rows = c.execute(
            select(embedding).where(
                col.in_({UUID(x.owner) for x in pool}),
                embedding.c.config_hash == config,
            )
        ).mappings()
        for row in rows:
            found[row.text_hash] = vectors.checked(
                np.frombuffer(row.vector, dtype="<f4")
            )
            stored.add((str(row[col]), row.chunk_index, row.text_hash))
    return found, stored


class Matcher:
    def __init__(self, engine):
        self.engine = engine
        self.encoder = None
        self.active = None
        self.pair = None
        self.waiters = 0

    async def run(self, pair, timeout=25):
        if self.active and not self.active.done():
            if self.pair != pair or self.waiters >= 4:
                raise HTTPException(429)
            joined = True
        else:
            joined = False
            self.pair = pair
            self.active = asyncio.create_task(asyncio.to_thread(self.compute, pair))
            self.active.add_done_callback(
                lambda task: None if task.cancelled() else task.exception()
            )
        self.waiters += 1
        try:
            result, created = await asyncio.wait_for(
                asyncio.shield(self.active), timeout
            )
            return result, created and not joined
        except OverflowError as exc:
            raise HTTPException(413) from exc
        finally:
            self.waiters -= 1

    async def close(self):
        if self.active:
            await asyncio.gather(self.active, return_exceptions=True)

    def compute(self, pair):
        config = identity(pair)
        with self.engine.connect() as c:
            key = existing(c, pair, config)
            if key:
                return load(c, key), False
            resume = resumes.detail(c, pair.version_id)
            owner = one(
                c, select(revision).where(revision.c.id == pair.revision_id)
            ).job_id
            job = jobs.detail(c, owner, pair.revision_id)
        if self.encoder is None:
            self.encoder = vectors.Encoder()
        ev = [x.model_dump() for x in resume.evidence]
        req = [x.model_dump() for x in job.requirements]
        left = vectors.chunks(ev, self.encoder.tokenizer)
        right = vectors.chunks(req, self.encoder.tokenizer, True)
        if len(left) + len(right) > 512:
            raise OverflowError
        with self.engine.connect() as c:
            values, stored = cache(c, left, right, config)
        missing = {x.digest: x.input for x in left + right if x.digest not in values}
        if missing:
            encoded = self.encoder.encode(list(missing.values()))
            for k, vec in zip(missing, encoded, strict=True):
                values[k] = vectors.checked(vec)
        candidates = vectors.retrieve(left, right, values)
        result = scoring.assess(
            job.title, ev, req, candidates, reference=pair.reference_date
        )
        result["warnings"].append(
            "Check extracted requirement categories. Similarity is not proof."
        )
        payload = dict(
            **pair.model_dump(mode="json"),
            **result,
            title=job.title,
            model=MODEL,
            model_revision=REVISION,
            chunk_policy=vectors.POLICY,
            config_hash=config,
        )
        if len(json.dumps(payload).encode()) > 4 * 1024**2:
            raise OverflowError
        with write(self.engine) as c:
            key = existing(c, pair, config)
            if key:
                return load(c, key), False
            historical(
                c, pair
            )  # Recheck both owners after inference, rejecting deletion.
            for pool, column in [(left, "evidence_id"), (right, "requirement_id")]:
                rows = [
                    {
                        column: UUID(x.owner),
                        "chunk_index": x.index,
                        "start": x.start,
                        "end": x.end,
                        "text_hash": x.digest,
                        "model": MODEL,
                        "revision": REVISION,
                        "policy": vectors.POLICY,
                        "config_hash": config,
                        "dimension": vectors.DIM,
                        "vector": values[x.digest].tobytes(),
                    }
                    for x in pool
                    if (x.owner, x.index, x.digest) not in stored
                ]
                if rows:
                    c.execute(insert(embedding).on_conflict_do_nothing(), rows)
            key = add(
                c,
                match_run,
                resume_version_id=pair.version_id,
                job_revision_id=pair.revision_id,
                config_hash=config,
                score=result["score"],
            )
            add(c, report, run_id=key, payload=payload)
            return load(c, key), True


@router.post("/matches", responses={201: {"model": Match}})
async def create(request: Request, response: Response, pair: Pair) -> Match:
    if pair.reference_date > datetime.now(UTC).strftime("%Y-%m"):
        raise HTTPException(422)
    result, created = await request.app.state.matcher.run(pair)
    response.status_code = 201 if created else 200
    return result


@router.get("/matches/{key}")
def get_match(request: Request, key: UUID) -> Match:
    with request.app.state.engine.connect() as c:
        return load(c, key)


@router.get("/matches")
def list_matches(
    request: Request,
    version_id: UUID | None = None,
    limit: int = Query(25, ge=1, le=100),
    cursor: int = Query(0, ge=0, le=10**8),
) -> Page:
    with request.app.state.engine.connect() as c:
        query = select(match_run.c.id).join(report)
        if version_id:
            query = query.where(match_run.c.resume_version_id == version_id)
        ids = c.scalars(
            query.order_by(match_run.c.score.desc(), match_run.c.id)
            .offset(cursor)
            .limit(limit + 1)
        ).all()
        return Page(
            items=[
                Summary.model_validate(load(c, key), from_attributes=True)
                for key in ids[:limit]
            ],
            next_cursor=cursor + limit if len(ids) > limit else None,
        )
