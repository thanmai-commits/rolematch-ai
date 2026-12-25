import csv
import hashlib
import io
import json
import re
import unicodedata
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from fastapi import HTTPException
from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from .contracts import Batch, JobDetail, Listing, Outcome
from .json_input import parse
from .schema import job, requirement, revision, source
from .storage import add, history, one, write


def normalize(value):
    return " ".join(unicodedata.normalize("NFKC", value or "").casefold().split())


def digest(*values):
    return hashlib.sha256(json.dumps(values).encode()).hexdigest()


def identity(row, content):
    url = urlsplit(row.source_url or "")
    host = url.netloc.lower()
    if row.external_id:
        return "id:" + digest(
            host or normalize(row.company), normalize(row.external_id)
        )
    if host:
        params = sorted(
            (k, v)
            for k, v in parse_qsl(url.query, keep_blank_values=True)
            if not k.lower().startswith("utm_") and k.lower() not in {"fbclid", "gclid"}
        )
        return "url:" + urlunsplit(
            (url.scheme, host, url.path or "/", urlencode(params), "")
        )
    return "body:" + content


HEADINGS = {
    "required": "required",
    "required qualifications": "required",
    "minimum qualifications": "required",
    "preferred": "preferred",
    "preferred qualifications": "preferred",
    "nice to have": "preferred",
    "eligibility": "eligibility",
}


def requirements(text):
    group = "unknown"
    result = []
    for m in re.finditer(r"[^\r\n]+", text):
        line = m.group()
        phrase = line.strip().lstrip("-•* ").casefold()
        if not phrase:
            continue
        head, _, tail = phrase.partition(":")
        explicit = HEADINGS.get(head.strip())
        if explicit and not tail.strip():
            group = explicit
            continue
        if phrase.endswith(":") or phrase in {
            "benefits",
            "about us",
            "responsibilities",
            "about the role",
        }:
            group = "unknown"
            continue
        kind = explicit or group
        if (
            "preferred" in phrase
            and ("required" in phrase or (not explicit and group == "required"))
        ) or re.search(
            r"\b(may|might|maybe|not|optional|could|nice if|bonus|unclear|possibly|or equivalent)\b",
            phrase,
        ):
            kind = "unknown"
        elif re.search(
            r"\b(clearance|citizenship|work authorization|visa sponsorship)\b", phrase
        ):
            kind = "eligibility"
        elif phrase.startswith(("must ", "required ")):
            kind = "required"
        elif phrase.startswith("preferred "):
            kind = "preferred"
        result.append(
            dict(kind=kind, concept=line, source_span=f"{m.start()}:{m.end()}")
        )
        if len(result) > 2000:
            raise ValueError
    return result


def persist(c, parent, seq, row, content, fingerprint, items):
    rid = add(
        c,
        revision,
        job_id=parent,
        digest=fingerprint,
        **row.model_dump(exclude={"external_id"}),
    )
    add(
        c,
        source,
        revision_id=rid,
        job_id=parent,
        sequence=seq,
        external_id=row.external_id,
        content_hash=content,
    )
    if items:
        c.execute(
            requirement.insert(), [dict(job_revision_id=rid, **item) for item in items]
        )
    return rid


def ingest(engine, index, row):
    content = digest(
        *(normalize(x) for x in (row.title, row.company, row.location, row.description))
    )
    key = identity(row, content)
    items = requirements(row.description)
    with write(engine) as c:
        parent = c.scalar(select(job.c.id).where(job.c.external_key == key))
        hits = (
            c.execute(
                select(source)
                .where(source.c.content_hash == content)
                .order_by(source.c.sequence.desc())
            )
            .mappings()
            .all()
        )
        for hit in hits:
            if hit.job_id == parent:
                return Outcome(
                    index=index,
                    status="duplicate",
                    job_id=parent,
                    revision_id=hit.revision_id,
                )
        if hits:
            return Outcome(
                index=index,
                status="conflict",
                error="Same content under another identity. Review before importing.",
                job_id=hits[0].job_id,
            )
        status = "revised" if parent else "created"
        if not parent:
            parent = add(c, job, external_key=key)
        records = history(c, revision, parent)
        rid = persist(
            c,
            parent,
            records[0]["sequence"] + 1 if records else 1,
            row,
            content,
            content,
            items,
        )
        return Outcome(index=index, status=status, job_id=parent, revision_id=rid)


def decode(raw, kind):
    try:
        text = raw.decode("utf-8-sig")
        if kind == "csv":
            reader = csv.reader(io.StringIO(text, newline=""), strict=True)
            headers = next(reader)
            if len(set(headers)) != len(headers) or not {"title", "description"} <= set(
                headers
            ):
                raise ValueError
            rows = []
            for values in reader:
                if len(rows) >= 100:
                    raise HTTPException(413)
                rows.append(
                    dict(zip(headers, values, strict=True))
                    if len(headers) == len(values)
                    else None
                )
        else:
            rows = parse(text)
        if not isinstance(rows, list) or not rows:
            raise ValueError
        if len(rows) > 100:
            raise HTTPException(413)
        return rows
    except (ValueError, csv.Error, StopIteration, RecursionError) as exc:
        raise HTTPException(400) from exc


def batch(engine, raw, kind):
    results = []
    for index, data in enumerate(decode(raw, kind)):
        try:
            row = Listing.model_validate(data)
            result = ingest(engine, index, row)
        except ValidationError as exc:
            field = exc.errors(include_input=False)[0]["loc"]
            name = field[0] if field and field[0] in Listing.model_fields else "row"
            result = Outcome(index=index, status="invalid", error=f"Check {name}")
        except ValueError, UnicodeError:
            result = Outcome(
                index=index, status="invalid", error="Invalid text or too many lines"
            )
        except IntegrityError:
            result = Outcome(
                index=index,
                status="conflict",
                error="Listing changed. Refresh and retry.",
            )
        results.append(result)
    return Batch(results=results)


def detail(c, parent, key=None):
    records = history(c, revision, parent)
    if not records:
        raise HTTPException(404)
    key = key or records[0]["id"]
    row = one(
        c,
        select(revision, source.c.sequence, source.c.external_id)
        .join(source, source.c.revision_id == revision.c.id)
        .where(revision.c.id == key, revision.c.job_id == parent),
    )
    items = (
        c.execute(select(requirement).where(requirement.c.job_revision_id == key))
        .mappings()
        .all()
    )
    return JobDetail(
        **{k: row[k] for k in Listing.model_fields},
        job_id=parent,
        revision_id=key,
        sequence=row.sequence,
        history=records,
        requirements=sorted(items, key=lambda i: int(i.source_span.split(":")[0])),
    )


def review(engine, parent, body):
    with write(engine) as c:
        current = detail(c, parent)
        if current.revision_id != body.base_revision_id:
            raise HTTPException(409)
        if not body.changes.keys() <= {r.id for r in current.requirements}:
            raise HTTPException(422)
        row = Listing(**current.model_dump(include=set(Listing.model_fields)))
        items = [
            dict(
                kind=body.changes.get(r.id, r.kind),
                reviewed=r.reviewed or r.id in body.changes,
                concept=r.concept,
                source_span=r.source_span,
            )
            for r in current.requirements
        ]
        content = c.scalar(
            select(source.c.content_hash).where(
                source.c.revision_id == current.revision_id
            )
        )
        rid = persist(
            c,
            parent,
            current.sequence + 1,
            row,
            content,
            digest(str(current.revision_id), items),
            items,
        )
        return detail(c, parent, rid)
