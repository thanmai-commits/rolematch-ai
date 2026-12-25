"""Application log. Serialize precondition checks and append in one short write."""

from datetime import UTC, datetime, timedelta
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, HTTPException, Query, Request, Response
from pydantic import BaseModel, ConfigDict, model_validator
from sqlalchemy import func, select

from .schema import (
    application,
    draft,
    event,
    job,
    match_run,
    resume,
    revision,
    source,
    version,
)
from .storage import add, one, write

router = APIRouter(prefix="/api/v1")
Status = Literal["saved", "applied", "interviewing", "offer", "rejected", "withdrawn"]
Limit = Annotated[int, Query(ge=1, le=100)]
Cursor = Annotated[int, Query(ge=0, le=10**8)]


class Change(BaseModel):
    model_config = ConfigDict(extra="forbid")
    request_id: UUID
    previous_event_id: UUID | None
    status: Status
    version_id: UUID | None = None

    @model_validator(mode="after")
    def submission(self):
        if "version_id" in self.model_fields_set and self.status != "applied":
            raise ValueError("Version belongs to an application submission")
        return self


class Event(BaseModel):
    id: UUID
    application_id: UUID
    status: Status
    occurred_at: datetime


class Record(BaseModel):
    job_id: UUID
    title: str
    company: str | None
    status: Status | None
    version_id: UUID | None
    submitted_label: str | None
    match_id: UUID | None
    draft_id: UUID | None
    draft_match_id: UUID | None
    history: list[Event]
    history_cursor: int | None


class Applications(BaseModel):
    items: list[Record]
    next_cursor: int | None


def as_event(row):
    return Event(**dict(row, occurred_at=row.occurred_at.replace(tzinfo=UTC)))


def timeline(key):
    return (
        select(event)
        .where(event.c.application_id == key)
        .order_by(event.c.occurred_at.desc(), event.c.id.desc())
    )


@router.post("/applications/{job_id}/events", responses={201: {"model": Event}})
def append(request: Request, response: Response, job_id: UUID, change: Change) -> Event:
    with write(request.app.state.engine) as c:
        one(c, select(job.c.id).where(job.c.id == job_id))
        app = c.execute(
            select(application).where(application.c.job_id == job_id)
        ).first()
        key = app.id if app else add(c, application, job_id=job_id)
        last = c.execute(timeline(key).limit(2)).mappings().all()
        latest = last[0] if last else None
        update = "version_id" in change.model_fields_set
        same_version = (
            not update or (app.resume_version_id if app else None) == change.version_id
        )
        if latest and latest.id == change.request_id:
            if (
                same_version
                and latest.status == change.status
                and change.previous_event_id == (last[1].id if len(last) > 1 else None)
            ):
                return as_event(latest)
            raise HTTPException(409)
        if (
            change.previous_event_id != (latest.id if latest else None)
            or (latest and latest.status == change.status and same_version)
            or c.scalar(select(event.c.id).where(event.c.id == change.request_id))
        ):
            raise HTTPException(409)
        if update:
            if change.version_id:
                one(c, select(version.c.id).where(version.c.id == change.version_id))
            c.execute(
                application.update()
                .where(application.c.id == key)
                .values(resume_version_id=change.version_id)
            )
        now = datetime.now(UTC).replace(tzinfo=None)
        if latest:
            now = max(now, latest.occurred_at + timedelta(microseconds=1))
        add(
            c,
            event,
            id=change.request_id,
            application_id=key,
            status=change.status,
            occurred_at=now,
        )
        response.status_code = 201
        return as_event(one(c, timeline(key)))


# Select one immutable revision and the tip of each application history.
def latest(table, owner, order):
    return select(
        table,
        func.row_number().over(partition_by=owner, order_by=order).label("position"),
    ).subquery()


tips = latest(
    event, event.c.application_id, [event.c.occurred_at.desc(), event.c.id.desc()]
)
current = latest(source, source.c.job_id, source.c.sequence.desc())
listings = (
    job.join(current, (current.c.job_id == job.c.id) & (current.c.position == 1))
    .join(revision, revision.c.id == current.c.revision_id)
    .outerjoin(application, application.c.job_id == job.c.id)
    .outerjoin(
        tips, (tips.c.application_id == application.c.id) & (tips.c.position == 1)
    )
)


def record(c, row, offset):
    history = (
        c.execute(timeline(row.id).offset(offset).limit(21)).mappings().all()
        if row.id
        else []
    )
    runs = select(match_run.c.id).join(revision).where(revision.c.job_id == row.job_id)
    if row.resume_version_id:
        runs = runs.where(match_run.c.resume_version_id == row.resume_version_id)
    match = c.scalar(
        runs.order_by(match_run.c.created_at.desc(), match_run.c.id).limit(1)
    )
    saved = c.execute(
        select(draft.c.id, draft.c.match_run_id)
        .where(draft.c.match_run_id.in_(runs))
        .order_by(draft.c.updated_at.desc(), draft.c.id)
        .limit(1)
    ).first()
    return Record(
        job_id=row.job_id,
        title=row.title,
        company=row.company,
        status=row.status,
        version_id=row.resume_version_id,
        submitted_label=f"{row.label} · v{row.sequence}" if row.label else None,
        match_id=match,
        draft_id=saved.id if saved else None,
        draft_match_id=saved.match_run_id if saved else None,
        history=[as_event(x) for x in history[:20]],
        history_cursor=offset + 20 if len(history) > 20 else None,
    )


@router.get("/applications")
def applications(
    request: Request,
    job_id: UUID | None = None,
    status: Status | None = None,
    limit: Limit = 10,
    cursor: Cursor = 0,
    history_cursor: Cursor = 0,
) -> Applications:
    q = select(
        job.c.id.label("job_id"),
        revision.c.title,
        revision.c.company,
        application.c.id,
        application.c.resume_version_id,
        tips.c.status,
        resume.c.label,
        version.c.sequence,
    ).select_from(
        listings.outerjoin(
            version, version.c.id == application.c.resume_version_id
        ).outerjoin(resume, resume.c.id == version.c.resume_id)
    )
    q = (
        q.where(job.c.id == job_id)
        if job_id
        else q.where(application.c.id.is_not(None))
    )
    if status:
        q = q.where(tips.c.status == status)
    if history_cursor and not job_id:
        raise HTTPException(422)
    with request.app.state.engine.connect() as c:
        rows = c.execute(
            q.order_by(tips.c.occurred_at.desc(), job.c.id)
            .offset(cursor)
            .limit(limit + 1)
        ).all()
        return Applications(
            items=[record(c, row, history_cursor) for row in rows[:limit]],
            next_cursor=cursor + limit if len(rows) > limit else None,
        )
