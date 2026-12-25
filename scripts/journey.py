"""Fictional HTTP acceptance inside a disposable image. Requires a test-only flag."""

import io
import os
import platform
import sqlite3
import sys
import time
from pathlib import Path
from uuid import uuid4

import httpx
from docx import Document
from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject
from rolematch.config import Settings
from rolematch.db import database

assert os.environ["ROLEMATCH_DISPOSABLE"] == "yes"
base = "http://127.0.0.1:8000"
c = httpx.Client(base_url=base + "/api/v1/", trust_env=False, timeout=90)
for attempt in range(90):
    try:
        if c.get("ready").status_code == 200:
            break
    except httpx.ConnectError:
        pass
    time.sleep(1)
else:
    raise RuntimeError("Packaged readiness failed")
assert c.get("health").is_success
assert c.get(base).headers["x-content-type-options"] == "nosniff"
assert c.get("dashboard").status_code == 403
assert (
    c.get(
        "health", headers={"Host": "untrusted.invalid", "X-Forwarded-Host": "127.0.0.1"}
    ).status_code
    == 403
)
c.headers.update({"X-RoleMatch": "local", "Origin": base})
assert c.post("session", headers={"Origin": "http://127.0.0.1:4173"}).status_code == 403
c.headers["X-Session"] = c.post("session").raise_for_status().json()["token"]
assert (
    c.post(
        "jobs/import", json=[], headers={"Origin": "https://foreign.invalid"}
    ).status_code
    == 403
)


def get(path):
    return c.get(path).raise_for_status().json()


def post(path, **body):
    return c.post(path, json=body).raise_for_status().json()


def upload(name, data, mime):
    return (
        c.post("resumes", files={"file": (name, data, mime)}).raise_for_status().json()
    )


def populate():
    assert not get("jobs")["items"]
    buf = io.BytesIO()
    doc = Document()
    doc.add_paragraph("Skills")
    doc.add_paragraph("Linux")
    doc.save(buf)
    assert (
        "Linux"
        in upload(
            "example.docx",
            buf.getvalue(),
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        )["extracted_text"]
    )
    pdf = PdfWriter()
    page = pdf.add_blank_page(400, 400)
    font = DictionaryObject(
        {
            NameObject("/Type"): NameObject("/Font"),
            NameObject("/Subtype"): NameObject("/Type1"),
            NameObject("/BaseFont"): NameObject("/Helvetica"),
        }
    )
    page[NameObject("/Resources")] = DictionaryObject(
        {NameObject("/Font"): DictionaryObject({NameObject("/F1"): font})}
    )
    stream = DecodedStreamObject()
    stream.set_data(b"BT /F1 10 Tf 10 300 Td (Python) Tj ET")
    page[NameObject("/Contents")] = stream
    buf = io.BytesIO()
    pdf.write(buf)
    assert (
        "Python"
        in upload("example.pdf", buf.getvalue(), "application/pdf")["extracted_text"]
    )
    r = upload(
        "example.txt",
        b"Skills\nLinux, Python\nExperience\nFictional Lab 2020-01 to 2021-05\nMaintained Linux hosts.",
        "text/plain",
    )
    r = post(
        "resumes/" + r["resume_id"] + "/review",
        base_version_id=r["version_id"],
        changes={e["id"]: e["section"] for e in r["evidence"]},
    )
    key = r["version_id"]
    jobs = (
        c.post(
            "jobs/import",
            json=[
                {
                    "title": "Lab " + skill,
                    "description": f"Required: {skill}\nPreferred: Terraform\nYou will operate servers.",
                }
                for skill in ["Linux", "Docker", "AWS"]
            ],
        )
        .raise_for_status()
        .json()["results"]
    )
    runs = []
    for job in jobs:
        url = "jobs/" + job["job_id"]
        j = get(url)
        reviewed = post(
            url + "/revisions",
            base_revision_id=j["revision_id"],
            changes={a["id"]: a["kind"] for a in j["requirements"]},
        )
        reply = c.post(
            "matches", json={"version_id": key, "revision_id": reviewed["revision_id"]}
        )
        assert reply.status_code == 201, reply.status_code
        m = reply.json()
        assert m["score"] is not None and m["scoring_profile"] == "hybrid-v2"
        runs.append(m)
    assert len(get("opportunities?version_id=" + key)["items"]) == 3
    assert get("gaps?version_id=" + key)["analyzed"] == 3
    assert get("dashboard")["counts"]["matches"] == 3
    path = "matches/" + runs[0]["id"]
    ids = [b["id"] for b in get(path + "/studio")["blocks"]]
    preview = post(path + "/preview", approved_ids=ids)
    draft = post(path + "/drafts", approved_ids=ids)
    assert draft["operations"] == preview["operations"] and draft["operations"]
    assert get("versions/" + key) == r
    previous = None
    for status in ("saved", "applied", "interviewing"):
        body = {
            "request_id": str(uuid4()),
            "previous_event_id": previous,
            "status": status,
        }
        if status == "applied":
            body["version_id"] = key
        post("applications/" + jobs[0]["job_id"] + "/events", **body)
        previous = body["request_id"]


def check(clean):
    a = get("applications")["items"][0]
    assert [e["status"] for e in a["history"]] == ["interviewing", "applied", "saved"]
    assert get("drafts/" + a["draft_id"])["status"] == "grounded"
    export = get("export")
    assert len(export["match_report"]) == 3 and "embedding" not in export
    assert get("versions/" + a["version_id"])["history"][0]["sequence"] == 2
    if clean:
        for path in ("versions/" + a["version_id"], "jobs/" + a["job_id"]):
            assert c.delete(path, headers={"X-Confirm": path}).status_code == 204
            remaining = get("export")
            assert not remaining["draft"] and not remaining["match_run"]
            if path.startswith("versions"):
                assert (
                    remaining["application"][0]["resume_version_id"] is None
                    and len(remaining["status_event"]) == 3
                )
            else:
                assert not remaining["application"] and not remaining["status_event"]


db = Path(os.environ["ROLEMATCH_DATA_DIR"]) / "rolematch.sqlite3"
assert os.getuid() == 10001 and db.stat().st_mode & 0o077 == 0
with database(Settings.load()).connect() as connection:
    for name, expected in [("journal_mode", "wal"), ("foreign_keys", 1)]:
        assert connection.exec_driver_sql("PRAGMA " + name).scalar() == expected
    assert not connection.exec_driver_sql("PRAGMA foreign_key_check").all()
mode = sys.argv[1]
if mode in ("create", "offline"):
    populate()
check(mode in ("delete", "offline"))
print(mode, platform.machine(), platform.python_version(), sqlite3.sqlite_version, "OK")
