"""Private projections over immutable reports. Never run inference from a read."""

from datetime import UTC, date, datetime
from typing import Annotated, Literal, get_args
from uuid import UUID

from fastapi import APIRouter, Query, Request
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import and_, func, literal, or_, select, union_all

from .matches import Pair, identity
from .schema import (
    application,
    draft,
    event,
    evidence,
    fact,
    job,
    match_run,
    report,
    resume,
    revision,
    source,
    version,
)
from .storage import one
from .tracker import Cursor, Limit, Status, current, listings, tips

router = APIRouter(prefix="/api/v1")


class Activity(BaseModel):
    action: str
    label: str
    at: datetime


class Dashboard(BaseModel):
    counts: dict[str, int]
    recent: list[Activity]


@router.get("/dashboard")
def dashboard(request: Request) -> Dashboard:
    with request.app.state.engine.connect() as c:
        counts = {
            name: c.scalar(select(func.count()).select_from(table))
            for name, table in dict(
                jobs=job, versions=version, matches=report, drafts=draft
            ).items()
        }
        counts["imported"] = c.scalar(
            select(func.count())
            .select_from(revision.join(source, source.c.revision_id == revision.c.id))
            .where(source.c.content_hash == revision.c.digest)
        )
        counts["submitted"] = c.scalar(
            select(func.count(func.distinct(event.c.application_id))).where(
                event.c.status == "applied"
            )
        )
        totals = dict(
            c.execute(
                select(tips.c.status, func.count())
                .where(tips.c.position == 1)
                .group_by(tips.c.status)
            ).all()
        )
        counts.update({s: totals.get(s, 0) for s in get_args(Status)})
        activity = union_all(
            select(
                literal("Job imported").label("action"),
                revision.c.created_at.label("at"),
                revision.c.title.label("label"),
            )
            .join(source, source.c.revision_id == revision.c.id)
            .where(source.c.content_hash == revision.c.digest),
            select(literal("Version added"), version.c.created_at, resume.c.label).join(
                resume
            ),
            select(
                literal("Match completed"), match_run.c.created_at, revision.c.title
            ).join(revision),
            select(literal("Draft saved"), draft.c.updated_at, revision.c.title).join(
                revision
            ),
            select(event.c.status, event.c.occurred_at, revision.c.title).select_from(
                event.join(application)
                .join(
                    current,
                    and_(
                        current.c.job_id == application.c.job_id,
                        current.c.position == 1,
                    ),
                )
                .join(revision, revision.c.id == current.c.revision_id)
            ),
        ).subquery()
        recent = [
            Activity(action=row.action, label=row.label, at=row.at.replace(tzinfo=UTC))
            for row in c.execute(
                select(activity)
                .order_by(activity.c.at.desc(), activity.c.action, activity.c.label)
                .limit(6)
            )
        ]
        return Dashboard(counts=counts, recent=recent)


class Version(BaseModel):
    id: UUID
    label: str
    sequence: int
    latest_id: UUID


class Versions(BaseModel):
    items: list[Version]
    next_cursor: int | None


latest_id = (
    func.first_value(version.c.id, type_=version.c.id.type)
    .over(partition_by=version.c.resume_id, order_by=version.c.sequence.desc())
    .label("latest_id")
)
choices = (
    select(
        version.c.id,
        resume.c.label,
        version.c.sequence,
        version.c.created_at,
        latest_id,
    )
    .join(resume)
    .subquery()
)


@router.get("/versions")
def versions(request: Request, cursor: Cursor = 0, limit: Limit = 25) -> Versions:
    with request.app.state.engine.connect() as c:
        q = select(choices).order_by(
            choices.c.created_at.desc(), choices.c.sequence.desc(), choices.c.id
        )
        rows = c.execute(q.offset(cursor).limit(limit + 1)).mappings().all()
        return Versions(
            items=rows[:limit],
            next_cursor=cursor + limit if len(rows) > limit else None,
        )


Term = Annotated[str, Field(max_length=150)]


class Filters(BaseModel):
    model_config = ConfigDict(extra="forbid")
    version_id: UUID
    scope: Literal["current", "partial", "historical", "unmatched", "all"] = "current"
    title: Term = ""
    company: Term = ""
    location: Term = ""
    missing: Term = ""
    status: Status | Literal["untracked"] | None = None
    eligibility: Literal["meets", "unknown", "conflict", "not applicable"] | None = None
    min_score: int | None = Field(None, ge=0, le=100)
    min_coverage: int | None = Field(None, ge=0, le=100)
    since: date | None = None
    sort: Literal[
        "score",
        "coverage",
        "title",
        "company",
        "location",
        "status",
        "eligibility",
        "missing",
        "newest",
        "oldest",
    ] = "score"
    limit: int = Field(10, ge=1, le=100)
    cursor: int = Field(0, ge=0, le=10**8)


class Opportunity(BaseModel):
    job_id: UUID
    title: str
    company: str | None
    location: str | None
    imported_at: datetime
    revision_id: UUID
    latest_revision_id: UUID
    status: Status | None
    match_id: UUID | None
    score: float | None
    coverage: float | None
    partial: bool | None
    eligibility: str | None
    reference_date: str | None
    scoring_profile: str | None
    missing: int


class Opportunities(BaseModel):
    items: list[Opportunity]
    next_cursor: int | None
    reference_date: str
    latest_id: UUID


class Gap(BaseModel):
    kind: Literal["required", "preferred"]
    skill: str
    count: int


class Gaps(BaseModel):
    analyzed: int
    items: list[Gap]


def projection(c, f):
    selected = one(c, select(choices).where(choices.c.id == f.version_id))
    pair = Pair(version_id=f.version_id, revision_id=UUID(int=0))
    payload = report.c.payload
    runs = (
        select(
            match_run.c.id,
            match_run.c.job_revision_id,
            match_run.c.score,
            revision.c.job_id,
            revision.c.title,
            revision.c.company,
            revision.c.location,
            match_run.c.created_at,
            match_run.c.config_hash,
            payload["partial"].as_boolean().label("partial"),
            payload["coverage"].as_float().label("coverage"),
            *(
                payload[k].as_string().label(k)
                for k in ["reference_date", "eligibility", "scoring_profile"]
            ),
        )
        .join(report)
        .join(revision)
        .where(match_run.c.resume_version_id == f.version_id)
    )
    past = f.scope == "historical"
    # Keep the historical join key available for a temporary job index.
    # Flattening this relation can pair every run with every latest source.
    runs = (
        runs.cte("historical_runs").prefix_with("MATERIALIZED", dialect="sqlite")
        if past
        else runs.subquery()
    )
    valid = and_(
        runs.c.job_revision_id == current.c.revision_id,
        runs.c.config_hash == identity(pair),
        selected.latest_id == f.version_id,
    )
    join = listings.outerjoin(runs, runs.c.job_id == job.c.id if past else valid)
    meta = runs.c if past else revision.c
    q = select(
        job.c.id.label("job_id"),
        meta.title,
        meta.company,
        meta.location,
        job.c.created_at.label("imported_at"),
        (runs.c.job_revision_id if past else current.c.revision_id).label(
            "revision_id"
        ),
        current.c.revision_id.label("latest_revision_id"),
        tips.c.status,
        runs.c.id.label("match_id"),
        runs.c.score,
        runs.c.coverage,
        runs.c.partial,
        runs.c.eligibility,
        runs.c.reference_date,
        runs.c.scoring_profile,
    ).select_from(join)
    if past:
        q = q.where(runs.c.id.is_not(None), ~valid)
    elif f.scope == "unmatched":
        q = q.where(runs.c.id.is_(None), selected.latest_id == f.version_id)
    else:
        q = q.where(runs.c.id.is_not(None))
        if f.scope != "all":
            q = q.where(runs.c.partial == (f.scope == "partial"))
    for name in ["title", "company", "location"]:
        if text := getattr(f, name).strip():
            q = q.where(meta[name].icontains(text, autoescape=True))
    if f.status:
        q = q.where(
            tips.c.status.is_(None)
            if f.status == "untracked"
            else tips.c.status == f.status
        )
    if f.since:
        q = q.where(job.c.created_at >= datetime.combine(f.since, datetime.min.time()))
    if f.eligibility:
        q = q.where(runs.c.eligibility == f.eligibility)
    if f.min_score is not None:
        q = q.where(runs.c.score >= f.min_score)
    if f.min_coverage is not None:
        q = q.where(runs.c.coverage >= f.min_coverage / 100)
    # Expand only assessments in SQL. Never load entire evidence/candidate arrays into Python.
    assessments = func.json_each(report.c.payload, "$.assessments").table_valued(
        "value", joins_implicitly=True
    )
    field = func.json_extract
    value = assessments.c.value
    missing = (
        select(func.count())
        .select_from(report, assessments)
        .where(
            report.c.run_id == runs.c.id,
            field(value, "$.state") == "missing",
            field(value, "$.kind").in_(["required", "preferred"]),
        )
    )
    if f.missing:
        q = q.where(
            missing.where(
                field(value, "$.requirement").icontains(f.missing, autoescape=True)
            ).scalar_subquery()
            > 0
        )
    order = {
        "score": runs.c.score.desc(),
        "coverage": runs.c.coverage.desc(),
        "title": meta.title,
        "company": meta.company,
        "location": meta.location,
        "status": tips.c.status,
        "eligibility": runs.c.eligibility,
        "missing": missing.scalar_subquery(),
        "newest": job.c.created_at.desc(),
        "oldest": job.c.created_at,
    }[f.sort]
    if past and f.sort in ("score", "coverage"):
        order = runs.c.created_at.desc()
    return (
        q.add_columns(missing.scalar_subquery().label("missing")).order_by(
            runs.c.partial, order, job.c.id, runs.c.id
        ),
        selected.latest_id,
        pair.reference_date,
    )


@router.get("/opportunities")
def opportunities(
    request: Request, filters: Annotated[Filters, Query()]
) -> Opportunities:
    with request.app.state.engine.connect() as c:
        q, key, month = projection(c, filters)
        rows = (
            c.execute(q.limit(filters.limit + 1).offset(filters.cursor))
            .mappings()
            .all()
        )
        return Opportunities(
            items=[
                dict(r, imported_at=r.imported_at.replace(tzinfo=UTC))
                for r in rows[: filters.limit]
            ],
            next_cursor=filters.cursor + filters.limit
            if len(rows) > filters.limit
            else None,
            reference_date=month,
            latest_id=key,
        )


@router.get("/gaps")
def gaps(request: Request, filters: Annotated[Filters, Query()]) -> Gaps:
    with request.app.state.engine.connect() as c:
        q, _, _ = projection(c, filters)
        empty = Gaps(analyzed=0, items=[])
        if filters.scope in ("historical", "unmatched") or c.scalar(
            select(evidence.c.id)
            .outerjoin(fact)
            .where(
                evidence.c.resume_version_id == filters.version_id,
                fact.c.review_state.is_distinct_from("reviewed"),
            )
            .limit(1)
        ):
            return empty
        active = (
            q.where(
                or_(
                    tips.c.status.is_(None),
                    tips.c.status.not_in(["rejected", "withdrawn"]),
                )
            )
            .order_by(None)
            .subquery()
        )
        # Project only recognized, reviewed skill groups. Group by job before
        # aggregation so repeated requirements and citations cannot inflate a rate.
        each = func.json_each(report.c.payload, "$.assessments").table_valued(
            "value", joins_implicitly=True
        )

        def field(name):
            return func.json_extract(each.c.value, "$." + name)

        skills = (
            select(
                active.c.job_id,
                field("kind").label("kind"),
                field("group").label("skill"),
                field("state").label("state"),
            )
            .select_from(
                report.join(active, active.c.match_id == report.c.run_id), each
            )
            .where(
                field("reviewed") == 1,
                field("group").is_not(None),
                field("kind").in_(["required", "preferred"]),
                field("state").in_(["missing", "supported"]),
            )
            .distinct()
            .cte()
        )
        count = func.count().label("count")
        query = (
            select(
                skills.c.kind,
                skills.c.skill,
                count,
                select(func.count(func.distinct(skills.c.job_id)))
                .scalar_subquery()
                .label("total"),
            )
            .group_by(skills.c.kind, skills.c.skill, skills.c.state)
            .having(skills.c.state == "missing")
            .order_by(count.desc(), skills.c.kind, skills.c.skill)
        )
        rows = c.execute(query).mappings().all()
        analyzed = (
            rows[0].total
            if rows
            else c.scalar(select(func.count(func.distinct(skills.c.job_id))))
        )
        return Gaps(analyzed=analyzed, items=rows)
