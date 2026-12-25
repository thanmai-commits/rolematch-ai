"""Private workspace contracts. All records live in pytest's temporary directory."""

import asyncio
from uuid import uuid4

import httpx
import pytest
from test_generation_v1 import JOB, ORIGIN, login, prepare, seed
from test_generation_v1 import local as local

from rolematch.config import Settings
from rolematch.main import create_app

pytestmark = pytest.mark.anyio


def change(status, previous=None, **kw):
    return dict(
        request_id=str(uuid4()), previous_event_id=previous, status=status, **kw
    )


async def test_empty_and_private(local):
    c, _ = local
    d = await c.get("dashboard")
    assert d.status_code == 200 and "no-store" in d.headers["cache-control"]
    assert not any(d.json()["counts"].values()) and not d.json()["recent"]
    assert (await c.get("applications")).json()["items"] == []
    assert (await c.get(f"gaps?version_id={uuid4()}")).status_code == 404
    assert (await c.get("opportunities?limit=101")).status_code == 422
    path = f"applications/{uuid4()}/events"
    assert (await c.post(path, content=b"x" * 32769)).status_code == 413
    assert (await c.post(path, json=change("sent"))).status_code == 422
    assert (
        await c.post(
            path, json=change("saved"), headers={"Origin": "https://example.invalid"}
        )
    ).status_code == 403
    del c.headers["X-Session"]
    for url in ("applications", "dashboard", "gaps", "opportunities", "versions"):
        assert (await c.get(url)).status_code == 403
    assert (await c.post(path, json=change("saved"))).status_code == 403


async def test_tracker_races(local):
    c, _ = local
    _, r, j = await seed(c)
    path = "applications/" + j["job_id"] + "/events"
    body = change("saved")
    assert sorted(
        x.status_code
        for x in await asyncio.gather(*(c.post(path, json=body) for _ in range(2)))
    ) == [200, 201]
    assert (await c.post(path, json={**body, "status": "offer"})).status_code == 409
    assert (
        await c.post(path, json=change("saved", body["request_id"]))
    ).status_code == 409
    assert (
        await c.post(
            path, json=change("applied", body["request_id"], version_id=str(uuid4()))
        )
    ).status_code == 404
    contenders = [change(s, body["request_id"]) for s in ("applied", "withdrawn")]
    responses = await asyncio.gather(*(c.post(path, json=x) for x in contenders))
    assert sorted(x.status_code for x in responses) == [201, 409]
    apps = (await c.get("applications")).json()["items"]
    assert len(apps) == 1 and len(apps[0]["history"]) == 2
    assert apps[0]["history"][1]["status"] == "saved"
    assert (await c.patch(path, json={})).status_code == 405
    key = apps[0]["history"][0]["id"]
    delete = "jobs/" + j["job_id"]
    post, deleted = await asyncio.gather(
        c.post(path, json=change("offer", key)),
        c.delete(delete, headers={"X-Confirm": delete}),
    )
    assert post.status_code in (201, 404) and deleted.status_code == 204
    assert (await c.get("applications")).json()["items"] == []


async def test_restart_export_cleanup(local, tmp_path, monkeypatch):
    c, _ = local
    path, body, r, j = await prepare(c)
    draft = (await c.post(path + "/drafts", json=body)).json()
    key = None
    for status in [
        "saved",
        "applied",
        "interviewing",
        "rejected",
        "offer",
        "withdrawn",
        "interviewing",
    ]:
        b = change(
            status,
            key,
            **({"version_id": r["version_id"]} if status == "applied" else {}),
        )
        assert (
            await c.post("applications/" + j["job_id"] + "/events", json=b)
        ).status_code == 201
        key = b["request_id"]
    app = create_app(Settings(data_dir=tmp_path))
    async with (
        app.router.lifespan_context(app),
        httpx.AsyncClient(
            transport=httpx.ASGITransport(app), base_url=ORIGIN + "/api/v1/"
        ) as fresh,
    ):
        await login(fresh)
        d = (await fresh.get("dashboard")).json()
        assert d["counts"] == dict(
            imported=1,
            jobs=1,
            versions=2,
            matches=1,
            drafts=1,
            saved=0,
            submitted=1,
            applied=0,
            interviewing=1,
            offer=0,
            rejected=0,
            withdrawn=0,
        )
        assert d["recent"]
        a = (await fresh.get("applications?status=interviewing")).json()["items"][0]
        assert a["draft_id"] == draft["id"] and a["match_id"] == path.split("/")[1]
        assert a["version_id"] == r["version_id"] and len(a["history"]) == 7
        data = (await fresh.get("export")).json()
        assert len(data["application"]) == 1 and len(data["status_event"]) == 7
        url = "versions/" + r["version_id"]
        assert (await fresh.delete(url, headers={"X-Confirm": url})).status_code == 204
        a = (await fresh.get("applications")).json()["items"][0]
        assert (
            a["version_id"] is a["draft_id"] is a["match_id"] is None
            and len(a["history"]) == 7
        )
        assert not (await fresh.get("export")).json()["draft"]


async def test_comparison_and_gaps(local):
    c, _ = local
    path, r, j = await seed(c)
    v = r["version_id"]
    query = "?version_id=" + v
    assert (await c.get("versions?limit=1")).json()["next_cursor"] == 1
    entries = [
        dict(title="Example", description=JOB),
        dict(
            title="Cloud",
            company="Orbit",
            location="Home",
            description="Required: Terraform\nPreferred: Docker\nRequired: 8 years of Rust\nEligibility: Security clearance",
        ),
        dict(title="Other", description="Required: Docker"),
        dict(title="Waiting", description="Required: Rust"),
    ]
    results = (await c.post("jobs/import", json=entries)).json()["results"]
    assert results[0]["status"] == "duplicate"
    for i in (1, 2):
        url = "jobs/" + results[i]["job_id"]
        job = (await c.get(url)).json()
        if i == 1:
            job = (
                await c.post(
                    url + "/revisions",
                    json=dict(
                        base_revision_id=job["revision_id"],
                        changes={e["id"]: e["kind"] for e in job["requirements"]},
                    ),
                )
            ).json()
        await c.post("matches", json=dict(version_id=v, revision_id=job["revision_id"]))
    assert (await c.get("dashboard")).json()["counts"]["imported"] == 4

    async def rows(filters=""):
        return (await c.get("opportunities" + query + filters)).json()["items"]

    assert len(await rows("&scope=all")) == 3
    assert len(await rows("&scope=partial")) == 1
    assert len(await rows("&scope=unmatched")) == 1
    assert len(await rows("&scope=all&limit=1&cursor=1")) == 1
    assert (
        len(
            await rows(
                "&scope=all&company=orb&location=home&title=cloud&missing=terraform&eligibility=unknown"
            )
        )
        == 1
    )
    assert not await rows("&scope=all&min_score=100&min_coverage=100&since=2099-01-01")
    gaps = (await c.get("gaps" + query + "&scope=all")).json()
    assert gaps["analyzed"] == 2
    assert [(g["kind"], g["skill"], g["count"]) for g in gaps["items"]] == [
        ("required", "terraform", 2),
        ("preferred", "docker", 1),
    ]
    assert (await c.get("gaps" + query + "&scope=all&company=Orbit")).json()[
        "analyzed"
    ] == 1
    await c.post(
        "applications/" + results[1]["job_id"] + "/events", json=change("withdrawn")
    )
    assert (await c.get("gaps" + query + "&scope=all")).json()["analyzed"] == 1
    old = (
        await c.post(
            "matches",
            json=dict(
                version_id=v, revision_id=j["revision_id"], reference_date="2001-01"
            ),
        )
    ).json()
    assert (await rows("&scope=historical"))[0]["match_id"] == old["id"]
    assert (await c.get("gaps" + query + "&scope=historical")).json()["analyzed"] == 0
    await c.post(
        "jobs/" + j["job_id"] + "/revisions",
        json=dict(
            base_revision_id=j["revision_id"],
            changes={j["requirements"][0]["id"]: "preferred"},
        ),
    )
    assert len(await rows("&scope=historical")) == 2
    assert (await c.get("gaps" + query + "&scope=all")).json()["analyzed"] == 0


async def test_revised_import_and_history_pages(local):
    c, _ = local
    first = dict(external_id="test", title="Trainee", description="Required: Linux")
    for row in (first, dict(first, description="Required: Docker")):
        result = (await c.post("jobs/import", json=[row])).json()["results"][0]
    assert result["status"] == "revised"
    key = result["job_id"]
    counts = (await c.get("dashboard")).json()["counts"]
    assert counts["imported"] == 2 and counts["jobs"] == 1
    previous = None
    for i in range(21):
        body = change("saved" if i % 2 == 0 else "withdrawn", previous)
        assert (
            await c.post(f"applications/{key}/events", json=body)
        ).status_code == 201
        previous = body["request_id"]
    page = (await c.get("applications")).json()["items"][0]
    assert len(page["history"]) == page["history_cursor"] == 20
    tail = (await c.get(f"applications?job_id={key}&history_cursor=20")).json()[
        "items"
    ][0]
    assert tail["history_cursor"] is None and len(tail["history"]) == 1
    assert (await c.get("dashboard")).json()["recent"][0]["label"] == "Trainee"


async def test_old_version_unknowns_and_literal_filters(local):
    c, _ = local
    _, r, j = await seed(c)
    pair = dict(version_id=r["history"][-1]["id"], revision_id=j["revision_id"])
    await c.post("matches", json=pair)
    version = "?version_id=" + pair["version_id"]
    assert not (await c.get("opportunities" + version)).json()["items"]
    assert (
        len(
            (await c.get("opportunities" + version + "&scope=historical")).json()[
                "items"
            ]
        )
        == 1
    )
    assert (await c.get("gaps" + version)).json() == dict(analyzed=0, items=[])
    current = "?version_id=" + r["version_id"]
    assert not (await c.get("opportunities" + current + "&title=%25")).json()["items"]
    for invalid in [
        "&min_score=-1",
        "&min_coverage=101",
        "&sort=bad",
        "&since=invalid",
        "&scope=junk",
        "&title=" + "a" * 151,
    ]:
        assert (await c.get("opportunities" + current + invalid)).status_code == 422
    assert (
        await c.post(
            "applications/" + j["job_id"] + "/events",
            json=change("offer", version_id=r["version_id"]),
        )
    ).status_code == 422
