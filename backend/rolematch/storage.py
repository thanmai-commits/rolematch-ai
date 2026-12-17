from contextlib import contextmanager
from datetime import UTC, datetime

from fastapi import HTTPException
from sqlalchemy import false, select

from .contracts import Page
from .schema import job, resume, revision, source, version


@contextmanager
def write(engine):
    # Acquire SQLite's writer lock before reading identity or revision state.
    with engine.begin() as c:
        c.execute(job.update().where(false()).values(external_key=None))
        yield c


def add(c, table, **fields):
    return c.execute(table.insert().values(**fields)).inserted_primary_key[0]


def one(c, statement):
    row = c.execute(statement).mappings().first()
    if not row:
        raise HTTPException(404)
    return row


def history(c, table, key):
    parent = version.c.resume_id if table is version else source.c.job_id
    seq = version.c.sequence if table is version else source.c.sequence
    stmt = select(table.c.id, seq, table.c.created_at)
    if table is revision:
        stmt = stmt.join(source, source.c.revision_id == revision.c.id)
    return [
        dict(row, created_at=row.created_at.replace(tzinfo=UTC))
        for row in c.execute(stmt.where(parent == key).order_by(seq.desc())).mappings()
    ]


def library(engine, jobs, cursor, limit):
    if jobs:
        query = select(
            job.c.id,
            revision.c.title.label("label"),
            revision.c.company,
            revision.c.id.label("current_id"),
            source.c.sequence,
        ).select_from(
            job.join(source).join(revision, source.c.revision_id == revision.c.id)
        )
    else:
        query = select(
            resume.c.id,
            resume.c.label,
            version.c.id.label("current_id"),
            version.c.sequence,
        ).join(version)
    from sqlalchemy import func

    q = query.subquery()
    ranked = select(
        q,
        func.row_number()
        .over(partition_by=q.c.id, order_by=q.c.sequence.desc())
        .label("rank"),
    ).subquery()
    with engine.connect() as c:
        rows = (
            c.execute(
                select(ranked)
                .where(ranked.c.rank == 1)
                .order_by(ranked.c.id)
                .offset(cursor)
                .limit(limit + 1)
            )
            .mappings()
            .all()
        )
        return Page(
            items=rows[:limit],
            next_cursor=cursor + limit if len(rows) > limit else None,
        )


def utc(value):
    return (
        value.replace(tzinfo=UTC).isoformat()
        if isinstance(value, datetime)
        else str(value)
    )
