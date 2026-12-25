import pytest
from httpx import ASGITransport, AsyncClient

from rolematch.config import Settings
from rolematch.db import migrate
from rolematch.main import create_app

pytestmark = pytest.mark.anyio
origin = "http://127.0.0.1:5173"


@pytest.fixture
async def client(tmp_path):
    cfg = Settings(data_dir=tmp_path)
    migrate(cfg)
    app = create_app(cfg)
    async with (
        app.router.lifespan_context(app),
        AsyncClient(transport=ASGITransport(app), base_url=origin + "/api/v1/") as c,
    ):
        yield c


async def test_session(client):
    c = client
    for url in ["resumes", "jobs", "export", "versions/bogus"]:
        assert (await c.get(url)).status_code == 403
    assert (await c.post("session", headers={"origin": origin})).status_code == 403
    c.headers["X-RoleMatch"] = "local"
    for headers in [
        {},
        {"origin": "https://foreign.invalid"},
        {"origin": "null"},
        {"origin": origin, "host": "example.invalid"},
    ]:
        assert (await c.post("session", headers=headers)).status_code == 403
    c.headers["origin"] = origin
    r = await c.post("session")
    assert r.status_code == 200
    assert (
        "httponly" in r.headers["set-cookie"].lower()
        and "samesite=strict" in r.headers["set-cookie"].lower()
    )
    assert (await c.get("jobs")).status_code == 403
    c.headers["X-Session"] = "bogus"
    assert (await c.get("jobs")).status_code == 403
    c.headers["X-Session"] = r.json()["token"]
    assert (
        await c.post(
            "jobs/import", data={"x": "y"}, headers={"origin": "https://evil.test"}
        )
    ).status_code == 403
    del c.headers["origin"]
    assert (await c.post("jobs/import")).status_code == 403
    c.headers["origin"] = origin
    assert (await c.delete("session")).status_code == 204
    assert (await c.get("jobs")).status_code == 403


@pytest.fixture
async def api(client):
    client.headers.update({"origin": origin, "X-RoleMatch": "local"})
    client.headers["X-Session"] = (await client.post("session")).json()["token"]
    return client


async def test_library(api):
    content = b"Skills\nLinux\nExperience\nMaintained servers"
    files = {"file": ("test.txt", content, "text/plain")}
    r = await api.post("resumes", files=files)
    assert r.status_code == 201, r.text
    v = r.json()
    path = "resumes/" + v["resume_id"]
    assert v["evidence"][0]["text"] == "Linux"
    assert v["evidence"][0]["locator"] == "line 2"
    assert (await api.get("versions/" + v["version_id"])).json() == v
    review = {
        "base_version_id": v["version_id"],
        "changes": {v["evidence"][0]["id"]: "projects"},
    }
    new = (await api.post(path + "/review", json=review)).json()
    assert new["sequence"] == 2 and new["evidence"][0]["section"] == "projects"
    assert (await api.post(path + "/review", json=review)).status_code == 409
    assert (await api.post(path + "/versions", files=files)).json()["sequence"] == 3
    assert (await api.get("resumes")).json()["items"][0]["id"] == v["resume_id"]
    export = await api.get("export")
    assert api.headers["X-Session"] not in export.text and "Linux" in export.text
    assert (await api.delete(path)).status_code == 403
    assert (await api.delete(path, headers={"X-Confirm": path})).status_code == 204
    assert "Linux" not in (await api.get("export")).text


async def test_jobs(api):
    import asyncio

    job = {
        "title": "SRE",
        "description": "Required: Go\nPreferred: Linux\nMaybe SQL",
        "external_id": "j1",
        "source_url": "https://example.org/j/1?utm_source=x",
    }

    async def send(row):
        return (await api.post("jobs/import", json=[row])).json()["results"][0]

    first, second = await asyncio.gather(send(job), send(job))
    assert {first["status"], second["status"]} == {"duplicate", "created"}
    assert (await send(dict(job, description="New")))["status"] == "revised"
    assert (await send(job))["status"] == "duplicate"
    assert (await send(dict(job, source_url="https://else.example/")))[
        "status"
    ] == "conflict"
    path = "jobs/" + first["job_id"]
    detail = (await api.get(path)).json()
    req = detail["requirements"][0]
    body = {
        "base_revision_id": detail["revision_id"],
        "changes": {req["id"]: "preferred"},
    }
    assert (await api.post(path + "/revisions", json=body)).status_code == 201
    assert (await api.post(path + "/revisions", json=body)).status_code == 409
    assert (await send(dict(job, description="New")))["status"] == "duplicate"
    assert (await api.get(path)).json()["requirements"][0]["kind"] == "preferred"


async def test_csv(api):
    data = b"title,description,company\nSRE,Go,A\n,Invalid,B\nSRE,Go,B"
    r = await api.post("jobs/import", files={"file": ("jobs.csv", data, "text/csv")})
    assert [x["status"] for x in r.json()["results"]] == [
        "created",
        "invalid",
        "created",
    ]
    page = (await api.get("jobs?limit=1")).json()
    assert len(page["items"]) == 1 and page["next_cursor"]
    assert (await api.get("jobs?limit=101")).status_code == 422
    assert (await api.delete("data", headers={"X-Confirm": "data"})).status_code == 204
    assert (await api.get("jobs")).json()["items"] == []


async def test_facts_and_deletion(api):
    text = "Example\r\nSkills: Linux, SQL\r\nEducation\nExample University\nCertifications\nExample credential"
    r = await api.post("resumes", files={"file": ("example.txt", text, "text/plain")})
    v = r.json()
    assert [x["value"] for x in v["facts"]] == [
        None,
        "linux",
        "sql",
        "example university",
        "example credential",
    ]
    for s in v["evidence"]:
        assert text[s["start"] : s["end"]] == s["text"]
    target = "versions/" + v["version_id"]
    assert (await api.delete(target, headers={"x-confirm": target})).status_code == 204
    assert (await api.get("resumes")).json()["items"] == []
    exported = (await api.get("export")).json()
    assert exported["schema_version"] == 4 and not exported["fact"]


async def test_limits(api):
    for name, data, mime, status in [
        ("fake.pdf", b"plain", "application/pdf", 422),
        ("fake.txt", b"plain", "image/png", 415),
        ("fake.dat", b"plain", "text/plain", 415),
        ("test.txt", b"A" * (5242881), "text/plain", 413),
    ]:
        assert (
            await api.post("resumes", files={"file": (name, data, mime)})
        ).status_code == status
    assert (await api.post("jobs/import", json=[{}] * 101)).status_code == 413
    assert (
        await api.post("jobs/import", json=["x" * (2 * 1024**2)])
    ).status_code == 413
    assert (
        await api.post(
            "jobs/import", json=[{"title": "SRE", "description": "x" * 50001}]
        )
    ).json()["results"][0]["status"] == "invalid"
    assert (await api.get("resumes")).json()["items"] == []


async def test_json_file_and_sources(api):
    import json

    base = {
        "title": "Example",
        "description": "Required:\nLinux\nMaybe SQL\nPreferred: Go\nEligibility: citizenship",
        "source_url": "https://example.org/j?utm_campaign=test",
    }
    data = json.dumps(
        [
            base,
            dict(base, source_url="https://EXAMPLE.org/j"),
            dict(base, source_url="javascript:bad"),
        ]
    )
    r = await api.post(
        "jobs/import", files={"file": ("x.json", data, "application/json")}
    )
    results = r.json()["results"]
    assert [x["status"] for x in results] == ["created", "duplicate", "invalid"]
    path = "jobs/" + results[0]["job_id"]
    detail = (await api.get(path)).json()
    assert [x["kind"] for x in detail["requirements"]] == [
        "required",
        "unknown",
        "preferred",
        "eligibility",
    ]
    for x in detail["requirements"]:
        a, b = map(int, x["source_span"].split(":"))
        assert base["description"][a:b] == x["concept"]
    assert (await api.delete(path, headers={"x-confirm": path})).status_code == 204
    assert not (await api.get("export")).json()["requirement"]


async def test_expiry(api, monkeypatch):
    from rolematch import sessions

    monkeypatch.setattr(sessions, "monotonic", lambda: 1e16)
    assert (await api.get("export")).status_code == 403


async def test_rollback(api, monkeypatch):
    from sqlalchemy.exc import IntegrityError

    from rolematch import jobs

    save = jobs.persist

    def fail(*args):
        key = save(*args)
        if args[3].title == "Broken":
            raise IntegrityError("synthetic", {}, ValueError())
        return key

    monkeypatch.setattr(jobs, "persist", fail)
    r = await api.post(
        "jobs/import",
        json=[{"title": x, "description": "Go"} for x in ("Ok", "Broken", "Last")],
    )
    assert [x["status"] for x in r.json()["results"]] == [
        "created",
        "conflict",
        "created",
    ]
    export = (await api.get("export")).json()
    assert len(export["job"]) == len(export["job_revision"]) == 2


async def test_batch_observation(api):
    from time import perf_counter

    rows = [
        {
            "title": f"Example {i}",
            "description": "Required: Linux\nPreferred: SQL\nMaybe Go",
        }
        for i in range(100)
    ]
    for status in ("created", "duplicate"):
        start = perf_counter()
        response = await api.post("jobs/import", json=rows)
        elapsed = perf_counter() - start
        assert [x["status"] for x in response.json()["results"]] == [status] * 100
        print(f"100 {status}: {elapsed * 1000:.1f} ms")


async def test_document_endpoints(api):
    from test_documents import pdf, word

    for kind, mime, body, locator in [
        ("pdf", "application/pdf", pdf(), "page 1"),
        (
            "docx",
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            word(),
            "paragraph 2",
        ),
    ]:
        result = await api.post(
            "resumes", files={"file": ("private-name." + kind, body, mime)}
        )
        assert result.status_code == 201
        item = result.json()
        assert item["evidence"][0]["locator"] == locator
        assert item["evidence"][0]["text"] == "Linux"
        assert "private-name" not in (await api.get("export")).text
    no_text = await api.post(
        "resumes", files={"file": ("scan.pdf", pdf(blank=True), "application/pdf")}
    )
    assert no_text.status_code == 422 and "No readable text" in no_text.text


async def test_chunked_body_and_auth(api, caplog):
    import logging

    caplog.set_level(logging.INFO, logger="uvicorn.error.rolematch")

    async def stream():
        for _ in range(33):
            yield b" " * 65536

    assert (
        await api.post(
            "jobs/import",
            content=stream(),
            headers={"Content-Type": "application/json"},
        )
    ).status_code == 413
    assert (
        await api.get("export", headers={"Host": "127.0.0.1.evil.test:5173"})
    ).status_code == 403
    assert (
        await api.post(
            "resumes", files={"file": ("ignored.txt", b"PRIVATE_MARKER", "text/plain")}
        )
    ).status_code == 201
    assert (
        "PRIVATE_MARKER" not in caplog.text
        and api.headers["X-Session"] not in caplog.text
    )
    api.cookies.clear()
    assert (await api.get("export")).status_code == 403


async def test_private_deadline(api, monkeypatch, caplog):
    from rolematch import ingestion

    async def timeout(*args):
        raise TimeoutError("PRIVATE")

    monkeypatch.setattr(ingestion, "file_input", timeout)
    res = await api.post("resumes", files={"file": ("x.txt", b"fixture", "text/plain")})
    assert res.status_code == 504 and "PRIVATE" not in res.text + caplog.text


async def test_multipart_budget(api):
    res = await api.post(
        "resumes", files={"file": ("x" * 8200 + ".txt", b"ok", "text/plain")}
    )
    assert res.status_code == 400


async def test_protected_matches(client):
    assert (await client.get("matches")).status_code == 403
    assert (await client.post("matches", json={})).status_code == 403


async def matching_pair(api):
    r = (
        await api.post(
            "resumes",
            files={
                "file": (
                    "sample.txt",
                    b"Experience\nUsed Linux and Python",
                    "text/plain",
                )
            },
        )
    ).json()
    j = (
        await api.post(
            "jobs/import",
            json=[
                {
                    "title": "DevOps",
                    "description": "Required: Linux\nYou will maintain systems",
                }
            ],
        )
    ).json()["results"][0]
    return dict(version_id=r["version_id"], revision_id=j["revision_id"]), r, j


async def test_match_lifecycle(api, monkeypatch):
    import asyncio

    import numpy as np

    from rolematch import vectors

    class Fake:
        calls = 0

        def tokenizer(self, text, **kwargs):
            return {"input_ids": [1]}

        def encode(self, texts):
            Fake.calls += 1
            return np.eye(1, 384).repeat(len(texts), axis=0)

    monkeypatch.setattr(vectors, "Encoder", Fake)
    pair, r, j = await matching_pair(api)
    a, b = await asyncio.gather(*(api.post("matches", json=pair) for _ in range(2)))
    assert a.status_code in (200, 201), a.text
    assert a.json()["id"] == b.json()["id"] and Fake.calls == 1
    assert (await api.post("matches", json=pair)).status_code == 200
    result = a.json()
    assert result["components"]["required"] == 0 and not result["historical"]
    assert result["assessments"][0]["candidates"][0]["reviewed"] is False
    assert (await api.get("matches")).json()["items"][0]["id"] == result["id"]
    url = "matches/" + result["id"]
    export = (await api.get("export")).json()
    assert "embedding" not in export and export["match_report"]
    await api.post(
        "resumes/" + r["resume_id"] + "/versions",
        files={"file": ("v.txt", b"Experience\nDraft", "text/plain")},
    )
    assert (await api.get(url)).json()["historical"]
    path = "jobs/" + j["job_id"]
    await api.delete(path, headers={"x-confirm": path})
    assert (await api.get(url)).status_code == 404
    assert not (await api.get("export")).json()["match_report"]


async def test_unavailable(api, tmp_path, monkeypatch):
    monkeypatch.setenv("ROLEMATCH_MODEL_HOME", str(tmp_path / "empty"))
    pair, _, _ = await matching_pair(api)
    assert (await api.post("matches", json=pair)).status_code == 503


async def test_vector_reuse_and_delete_during_work(api, monkeypatch):
    import asyncio
    import threading

    import numpy as np
    from sqlalchemy import func, select

    from rolematch import vectors
    from rolematch.matches import Matcher
    from rolematch.schema import embedding

    instances = []
    original = Matcher.compute

    def capture(m, pair):
        instances.append(m)
        return original(m, pair)

    monkeypatch.setattr(Matcher, "compute", capture)
    ready = threading.Event()
    resume = threading.Event()

    class Fake:
        calls = []

        def tokenizer(self, text, **kw):
            return {"input_ids": [0]}

        def encode(self, texts):
            Fake.calls.append(texts)
            if len(Fake.calls) == 2:
                ready.set()
                resume.wait(3)
            return np.eye(1, 384).repeat(len(texts), axis=0)

    monkeypatch.setattr(vectors, "Encoder", Fake)
    pair, record, j = await matching_pair(api)
    assert (await api.post("matches", json=pair)).status_code == 201
    job = (
        await api.post(
            "jobs/import", json=[{"title": "Example", "description": "Required: Go"}]
        )
    ).json()["results"][0]
    pending = asyncio.create_task(
        api.post("matches", json={**pair, "revision_id": job["revision_id"]})
    )
    assert await asyncio.to_thread(ready.wait, 2)
    assert Fake.calls[1] == ["Required: Go"]
    path = "resumes/" + record["resume_id"]
    assert (await api.delete(path, headers={"X-Confirm": path})).status_code == 204
    resume.set()
    assert (await pending).status_code == 404
    with instances[0].engine.connect() as c:
        assert (
            c.scalar(
                select(func.count())
                .select_from(embedding)
                .where(embedding.c.evidence_id.is_not(None))
            )
            == 0
        )
    assert not (await api.get("matches")).json()["items"]
