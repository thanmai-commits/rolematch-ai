import hashlib
import re
import unicodedata

from fastapi import HTTPException
from sqlalchemy import select

from .contracts import Fact, ResumeDetail
from .schema import document, evidence, fact, resume, version
from .storage import add, history, one, write

HEADINGS = {
    "skills": "skills",
    "technical skills": "skills",
    "education": "education",
    "projects": "projects",
    "experience": "experience",
    "work experience": "experience",
    "professional experience": "experience",
    "certifications": "certifications",
}
LOCATORS = {"txt": "line", "pdf": "page", "docx": "paragraph"}


def spans(kind, parts):
    offset = 0
    section = "unknown"
    result = []
    for block, part in enumerate(parts, 1):
        for line, match in enumerate(re.finditer(r"[^\r\n]*(?:\r\n?|\n|$)", part), 1):
            text = match.group().rstrip("\r\n")
            head, separator, tail = text.partition(":")
            heading = HEADINGS.get(head.strip().casefold())
            if heading:
                section = heading
                text = tail if separator else ""
            if not text.strip():
                continue
            start = (
                offset + match.start() + len(match.group().rstrip("\r\n")) - len(text)
            )
            locator = f"{LOCATORS[kind]} {line if kind == 'txt' else block}"
            # Split only explicit skill lists. Never infer dates or credentials.
            pattern = r"[^,;]+" if section == "skills" else r".+"
            for token in re.finditer(pattern, text):
                value = token.group().strip()
                if not value:
                    continue
                begin = (
                    start
                    + token.start()
                    + len(token.group())
                    - len(token.group().lstrip())
                )
                result.append(
                    dict(
                        section=section,
                        locator=locator,
                        text=value,
                        start=begin,
                        end=begin + len(value),
                        review_state="unreviewed",
                    )
                )
                if len(result) > 2000:
                    raise HTTPException(413)
        offset += len(part) + 1
    return result


def detail(c, key):
    row = one(
        c,
        select(version, document, resume.c.label)
        .join(document)
        .join(resume, version.c.resume_id == resume.c.id)
        .where(version.c.id == key),
    )
    items = (
        c.execute(
            select(
                evidence.c.id,
                evidence.c.text,
                evidence.c.locator,
                evidence.c.section,
                fact.c.normalized_value,
                fact.c.start,
                fact.c.end,
                fact.c.review_state,
            )
            .join(fact)
            .where(evidence.c.resume_version_id == key)
            .order_by(fact.c.start)
        )
        .mappings()
        .all()
    )
    return ResumeDetail(
        **row,
        facts=[
            Fact(
                evidence_id=r.id,
                kind=r.section,
                value=r.normalized_value,
                review_state=r.review_state,
            )
            for r in items
        ],
        history=history(c, version, row.resume_id),
        evidence=items,
    )


def save(c, parent, seq, metadata, doc, items):
    key = add(c, version, resume_id=parent, sequence=seq, **metadata)
    add(c, document, version_id=key, **doc)
    for item in items:
        eid = add(
            c,
            evidence,
            resume_version_id=key,
            section=item["section"],
            locator=item["locator"],
            text=item["text"],
        )
        add(
            c,
            fact,
            evidence_id=eid,
            normalized_value=None
            if item["section"] == "unknown"
            else " ".join(
                unicodedata.normalize("NFKC", item["text"]).casefold().split()
            ),
            start=item["start"],
            end=item["end"],
            review_state=item["review_state"],
        )
    return detail(c, key)


def upload(engine, parent, label, kind, raw, parts):
    items = spans(kind, parts)
    doc = dict(kind=kind, byte_count=len(raw), extracted_text="\n".join(parts))
    meta = dict(content_hash=hashlib.sha256(raw).hexdigest(), parser_version="2.0")
    with write(engine) as c:
        if parent is None:
            parent = add(c, resume, label=label)
        else:
            one(c, select(resume).where(resume.c.id == parent))
        versions = history(c, version, parent)
        return save(
            c, parent, versions[0]["sequence"] + 1 if versions else 1, meta, doc, items
        )


def review(engine, parent, body):
    with write(engine) as c:
        old = detail(c, body.base_version_id)
        if old.resume_id != parent or old.history[0].id != old.version_id:
            raise HTTPException(409)
        if not body.changes.keys() <= {s.id for s in old.evidence}:
            raise HTTPException(422)
        items = []
        for s in old.evidence:
            if s.id in body.changes:
                s.section = body.changes[s.id]
                s.review_state = "reviewed"
            items.append(s.model_dump())
        return save(
            c,
            parent,
            old.sequence + 1,
            old.model_dump(include={"content_hash", "parser_version"}),
            old.model_dump(include={"kind", "byte_count", "extracted_text"}),
            items,
        )
