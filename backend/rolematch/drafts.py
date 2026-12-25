"""Private Studio API. Read snapshots, release DB, plan, then check again on write."""

from datetime import UTC, datetime
from uuid import UUID

from fastapi import APIRouter, HTTPException, Query, Request
from pydantic import BaseModel, Field
from sqlalchemy import func, select

from . import matches
from .contracts import Review
from .generation import (
    PROMPT,
    TEMPLATE,
    Consent,
    Generate,
    Mode,
    Operation,
    Preference,
    Preview,
    Selection,
    SourceBlock,
    Studio,
    inspect,
    order_check,
)
from .ingestion import remove
from .providers import DIGEST, MODELS, Limits, digest, encode
from .schema import draft
from .sessions import COOKIE, valid
from .storage import add, one, write

router = APIRouter(prefix="/api/v1")


class Edit(Review):
    base_version: int = Field(strict=True, ge=1)
    order: list[UUID] = Field(min_length=1, max_length=24)
    edits: dict[UUID, str] = Field(max_length=24)


class Summary(BaseModel):
    id: UUID
    provider: Mode
    status: str
    version: int
    updated_at: datetime
    historical: bool


class Saved(Summary):
    match_id: UUID
    version_id: UUID
    revision_id: UUID
    created_at: datetime
    model: str
    config_hash: str
    prompt_policy: str
    template_policy: str
    approved_ids: list[UUID]
    operations: list[Operation]
    blocks: list[SourceBlock]
    edits: dict[UUID, str]


class Page(BaseModel):
    items: list[Summary]
    next_cursor: int | None


class Availability(BaseModel):
    model: str
    available: bool


class Options(BaseModel):
    provider: Mode
    modes: dict[Mode, Availability]
    limits: Limits


class Approval(BaseModel):
    approval: str
    expires_in: int = 120


def saved(c, key) -> Saved:
    row = one(c, select(draft).where(draft.c.id == key))
    studio = inspect(c, row.match_run_id)
    available = {str(b.id): b for b in studio.blocks}
    return Saved(
        **dict(
            row,
            updated_at=row.updated_at.replace(tzinfo=UTC),
            created_at=row.created_at.replace(tzinfo=UTC),
        ),
        historical=studio.historical,
        match_id=row.match_run_id,
        version_id=row.resume_version_id,
        revision_id=row.job_revision_id,
        blocks=[available[i] for i in row.ordering],
    )


@router.get("/matches/{key}/studio")
def studio(request: Request, key: UUID) -> Studio:
    with request.app.state.engine.connect() as c:
        return inspect(c, key)


@router.post("/matches/{key}/preview")
def preview(request: Request, key: UUID, body: Selection) -> Preview:
    return request.app.state.providers.plan(studio(request, key), body)[1]


@router.post("/matches/{key}/consent")
async def consent(request: Request, key: UUID, body: Consent) -> Approval:
    if body.provider != "gemini":
        raise HTTPException(403)
    p = request.app.state.providers
    context = studio(request, key)
    blocks, result = p.plan(context, body)
    if body.payload_hash != result.payload_hash:
        raise HTTPException(403)
    binding = p.binding(request.cookies[COOKIE], context, blocks, result)
    return Approval(approval=p.approve(binding))


@router.post("/matches/{key}/drafts", status_code=201)
async def create(request: Request, key: UUID, body: Generate) -> Saved:
    context = studio(request, key)
    p = request.app.state.providers
    blocks, plan = p.plan(context, body)
    ops = await p.run(
        request.app.state.engine, request.cookies[COOKIE], context, body, blocks, plan
    )
    if not valid(request) or await request.is_disconnected():
        raise HTTPException(403)
    with write(request.app.state.engine) as c:
        match = matches.load(c, key)
        if match.historical or (context.version_id, context.revision_id) != (
            match.version_id,
            match.revision_id,
        ):
            raise HTTPException(409)
        identity = digest(
            encode(
                [
                    match.config_hash,
                    body.provider,
                    plan.model,
                    PROMPT,
                    TEMPLATE,
                    DIGEST if body.provider == "ollama" else None,
                    p.limits.model_dump(),
                ]
            )
        )
        draft_id = add(
            c,
            draft,
            match_run_id=key,
            resume_version_id=context.version_id,
            job_revision_id=context.revision_id,
            provider=body.provider,
            model=plan.model,
            prompt_policy=PROMPT,
            template_policy=TEMPLATE,
            config_hash=identity,
            approved_ids=[str(b.id) for b in blocks],
            operations=[op.model_dump(mode="json") for op in ops],
            ordering=[str(op.id) for op in ops],
            edits={},
            version=1,
            status="grounded",
        )
        return saved(c, draft_id)


@router.get("/drafts")
def listing(
    request: Request,
    match_id: UUID,
    limit: int = Query(25, ge=1, le=100),
    cursor: int = Query(0, ge=0, le=10**8),
) -> Page:
    with request.app.state.engine.connect() as c:
        match = matches.load(c, match_id)
        rows = (
            c.execute(
                select(draft)
                .where(draft.c.match_run_id == match_id)
                .order_by(draft.c.updated_at.desc(), draft.c.id)
                .offset(cursor)
                .limit(limit + 1)
            )
            .mappings()
            .all()
        )
        return Page(
            items=[
                Summary(
                    **dict(r, updated_at=r.updated_at.replace(tzinfo=UTC)),
                    historical=match.historical,
                )
                for r in rows[:limit]
            ],
            next_cursor=cursor + limit if len(rows) > limit else None,
        )


@router.get("/drafts/{key}")
def detail(request: Request, key: UUID) -> Saved:
    with request.app.state.engine.connect() as c:
        return saved(c, key)


@router.patch("/drafts/{key}")
def edit(request: Request, key: UUID, body: Edit) -> Saved:
    with write(request.app.state.engine) as c:
        current = saved(c, key)
        if current.historical or body.base_version != current.version:
            raise HTTPException(409)
        order_check(current.blocks, body.order, 422)
        if len(body.order) != len(current.blocks) or not body.edits.keys() <= set(
            body.order
        ):
            raise HTTPException(422)
        if any(
            not text.strip() or len(text) > 6000 or "\x00" in text
            for text in body.edits.values()
        ):
            raise HTTPException(422)
        c.execute(
            draft.update()
            .where(draft.c.id == key)
            .values(
                ordering=list(map(str, body.order)),
                edits=body.model_dump(mode="json")["edits"],
                version=current.version + 1,
                updated_at=func.current_timestamp(),
                status="edited" if body.edits else "grounded",
            )
        )
        return saved(c, key)


@router.delete("/drafts/{key}", status_code=204)
def delete(request: Request, key: UUID):
    remove(request, f"drafts/{key}", draft, key)


@router.get("/settings")
async def settings(request: Request) -> Options:
    p = request.app.state.providers
    pref = request.app.state.sessions[request.cookies[COOKIE]][2]
    return Options(
        provider=pref,
        limits=p.limits,
        modes={
            mode: Availability(model=model, available=await p.available(mode))
            for mode, model in MODELS.items()
        },
    )


@router.patch("/settings")
async def preference(request: Request, body: Preference) -> Options:
    if not request.app.state.providers.enabled(body.provider):
        raise HTTPException(503)
    records = request.app.state.sessions
    key = request.cookies[COOKIE]
    records[key] = (*records[key][:2], body.provider)
    return await settings(request)
