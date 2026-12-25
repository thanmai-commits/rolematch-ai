import asyncio
import json
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from starlette.concurrency import run_in_threadpool
from starlette.datastructures import UploadFile
from starlette.formparsers import MultiPartException, MultiPartParser

from . import documents, jobs, resumes
from .api import ErrorResponse
from .contracts import (
    Batch,
    JobDetail,
    JobReview,
    Listing,
    Page,
    ResumeDetail,
    ResumeReview,
)
from .schema import job, metadata, resume, version
from .storage import library, utc, write

router = APIRouter(
    prefix="/api/v1",
    responses={
        code: {"model": ErrorResponse}
        for code in (400, 403, 404, 409, 413, 415, 422, 429, 500, 503, 504)
    },
)
UPLOAD_SCHEMA = {
    "type": "object",
    "required": ["file"],
    "properties": {
        "file": {"type": "string", "format": "binary"},
        "label": {"type": "string", "maxLength": 120},
    },
}
RESUME_INPUT = {
    "requestBody": {
        "required": True,
        "content": {"multipart/form-data": {"schema": UPLOAD_SCHEMA}},
    }
}
JOB_INPUT = {
    "requestBody": {
        "required": True,
        "content": {
            "multipart/form-data": {"schema": UPLOAD_SCHEMA},
            "application/json": {
                "schema": {
                    "type": "array",
                    "items": Listing.model_json_schema(),
                    "maxItems": 100,
                }
            },
        },
    }
}

LIMIT = 2 * 1024**2
Limit = Annotated[int, Query(ge=1, le=100)]
Cursor = Annotated[int, Query(ge=0, le=10**8)]
TYPES = {
    "pdf": {"application/pdf"},
    "docx": {"application/vnd.openxmlformats-officedocument.wordprocessingml.document"},
    "txt": {"text/plain"},
    "csv": {"text/csv", "application/vnd.ms-excel"},
    "json": {"application/json"},
}


class MemoryForm(MultiPartParser):
    spool_max_size = documents.MAX_BYTES + 65536
    complete = False
    header_bytes = 0

    def on_end(self):
        self.complete = True

    def count(self, size):
        self.header_bytes += size
        if self.header_bytes > 8192:
            raise MultiPartException("Excessive headers")

    def on_header_field(self, data, start, end):
        self.count(end - start)
        super().on_header_field(data, start, end)

    def on_header_value(self, data, start, end):
        self.count(end - start)
        super().on_header_value(data, start, end)

    def on_header_end(self):
        self.count(4)
        super().on_header_end()


async def bounded(request, maximum):
    total = 0
    async for chunk in request.stream():
        total += len(chunk)
        if total > maximum:
            raise HTTPException(413)
        yield chunk


async def file_input(request, allowed, maximum):
    ct = request.headers.get("content-type", "")
    if ct.split(";")[0].lower() != "multipart/form-data" or len(ct) > 256:
        raise HTTPException(415)
    try:
        parser = MemoryForm(
            request.headers,
            bounded(request, maximum + 16384),
            max_files=1,
            max_fields=1,
            max_part_size=512,
        )
        form = await parser.parse()
        try:
            file = form.get("file")
            if (
                not parser.complete
                or len(form.multi_items()) != len(form)
                or not isinstance(file, UploadFile)
                or not file.filename
                or set(form) - {"label", "file"}
            ):
                raise HTTPException(400)
            if (
                any(x in file.filename for x in ("/", "\\", "\0"))
                or "." not in file.filename
            ):
                raise HTTPException(415)
            ext = file.filename.rsplit(".", 1)[1].lower()
            if (
                ext not in allowed
                or (file.content_type or "").split(";")[0].lower() not in TYPES[ext]
            ):
                raise HTTPException(415)
            raw = await file.read(maximum + 1)
            if len(raw) > maximum:
                raise HTTPException(413)
            label = form.get("label") or "My resume"
            if not isinstance(label, str) or not label.strip() or len(label) > 120:
                raise HTTPException(422)
            return ext, raw, label.strip()
        finally:
            await form.close()
    except (MultiPartException, ValueError, LookupError) as exc:
        raise HTTPException(400) from exc


async def upload(request, parent=None):
    state = request.app.state
    if state.parsers.locked():
        raise HTTPException(429)
    async with state.parsers:
        async with asyncio.timeout(15):
            kind, raw, label = await file_input(
                request, {"txt", "pdf", "docx"}, documents.MAX_BYTES
            )
        parts = await documents.parse(kind, raw)
        return await run_in_threadpool(
            resumes.upload, state.engine, parent, label, kind, raw, parts
        )


@router.post("/resumes", status_code=201, openapi_extra=RESUME_INPUT)
async def create(request: Request) -> ResumeDetail:
    return await upload(request)


@router.post("/resumes/{parent}/versions", status_code=201, openapi_extra=RESUME_INPUT)
async def append(request: Request, parent: UUID) -> ResumeDetail:
    return await upload(request, parent)


@router.get("/resumes")
def resume_library(request: Request, cursor: Cursor = 0, limit: Limit = 25) -> Page:
    return library(request.app.state.engine, False, cursor, limit)


@router.get("/versions/{key}")
def version_info(request: Request, key: UUID) -> ResumeDetail:
    with request.app.state.engine.connect() as c:
        return resumes.detail(c, key)


@router.post("/resumes/{parent}/review", status_code=201)
def resume_review(request: Request, parent: UUID, body: ResumeReview) -> ResumeDetail:
    return resumes.review(request.app.state.engine, parent, body)


@router.post("/jobs/import", openapi_extra=JOB_INPUT)
async def ingest(request: Request) -> Batch:
    slots = request.app.state.imports
    if slots.locked():
        raise HTTPException(429)
    async with slots:
        return await import_batch(request)


async def import_batch(request):
    async with asyncio.timeout(15):
        kind, raw = await job_payload(request)
    return await run_in_threadpool(jobs.batch, request.app.state.engine, raw, kind)


async def job_payload(request):
    if request.headers.get("content-type", "").split(";")[0] == "application/json":
        kind = "json"
        raw = b"".join([chunk async for chunk in bounded(request, LIMIT)])
    else:
        kind, raw, _ = await file_input(request, {"json", "csv"}, LIMIT)
    return kind, raw


@router.get("/jobs")
def inbox(request: Request, cursor: Cursor = 0, limit: Limit = 25) -> Page:
    return library(request.app.state.engine, True, cursor, limit)


@router.get("/jobs/{parent}")
def job_info(
    request: Request, parent: UUID, revision_id: UUID | None = None
) -> JobDetail:
    with request.app.state.engine.connect() as c:
        return jobs.detail(c, parent, revision_id)


@router.post("/jobs/{parent}/revisions", status_code=201)
def revise(request: Request, parent: UUID, body: JobReview) -> JobDetail:
    return jobs.review(request.app.state.engine, parent, body)


def records(engine):
    with engine.connect() as c:
        yield '{"schema_version":4'
        for name in (
            "resume",
            "resume_version",
            "document",
            "evidence",
            "fact",
            "job",
            "job_revision",
            "listing_source",
            "requirement",
            "match_run",
            "match_report",
            "draft",
            "application",
            "status_event",
        ):
            table = metadata.tables[name]
            yield ',"' + table.name + '":['
            for i, row in enumerate(c.execute(select(table)).mappings()):
                yield ("," if i else "") + json.dumps(dict(row), default=utc)
            yield "]"
        yield "}"


@router.get("/export")
def export(request: Request):
    return StreamingResponse(
        records(request.app.state.engine),
        media_type="application/json",
        headers={
            "Content-Disposition": 'attachment; filename="rolematch-private.json"'
        },
    )


def remove(request, scope, table=None, key=None):
    if request.headers.getlist("x-confirm") != [scope]:
        raise HTTPException(403)
    engine = request.app.state.engine
    with write(engine) as c:
        if table is None:
            c.execute(resume.delete())
            c.execute(job.delete())
        else:
            if table is version:
                owner = c.scalar(select(version.c.resume_id).where(version.c.id == key))
            if c.execute(table.delete().where(table.c.id == key)).rowcount != 1:
                raise HTTPException(404)
            if table is version:
                c.execute(
                    resume.delete().where(
                        resume.c.id == owner,
                        ~select(version)
                        .where(version.c.resume_id == resume.c.id)
                        .exists(),
                    )
                )
    # Checkpoint outside the deletion transaction. A reader can defer truncation.
    with engine.connect() as c:
        driver = c.connection.driver_connection
        driver.autocommit = True
        try:
            result = driver.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchone()
            if result[0]:
                request.state.checkpoint_pending = True
        finally:
            driver.autocommit = False


@router.delete("/resumes/{key}", status_code=204)
def remove_resume(request: Request, key: UUID):
    remove(request, f"resumes/{key}", resume, key)


@router.delete("/versions/{key}", status_code=204)
def remove_version(request: Request, key: UUID):
    remove(request, f"versions/{key}", version, key)


@router.delete("/jobs/{key}", status_code=204)
def remove_job(request: Request, key: UUID):
    remove(request, f"jobs/{key}", job, key)


@router.delete("/data", status_code=204)
def clear(request: Request):
    remove(request, "data")
