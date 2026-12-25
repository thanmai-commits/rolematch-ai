"""Opt-in acceptance across two independent Python processes with no outbound sockets."""

import asyncio
import json
import os
import socket
from multiprocessing import get_context
from pathlib import Path
from uuid import uuid4

import httpx
import pytest
from test_generation_v1 import ORIGIN, login, prepare

import showcase
from rolematch.config import Settings
from rolematch.db import migrate
from rolematch.main import create_app
from snapshot_check import compare

pytestmark = pytest.mark.skipif(
    os.getenv("ROLEMATCH_REAL_MODEL") != "1", reason="opt-in installed encoder"
)


def deny(*args):
    raise AssertionError("Unexpected connection during offline acceptance")


def test_showcase_parity(monkeypatch):
    monkeypatch.setattr(socket.socket, "connect", deny)
    path = Path(__file__).resolve().parents[2] / "frontend/src/showcase.json"
    actual, expected = showcase.build(), json.loads(path.read_text())
    compare(actual, expected)


async def populate(c):
    path, body, r, j = await prepare(c)
    key = r["version_id"]
    for name, skill in [("Student platform", "Docker"), ("Cloud lab", "AWS")]:
        imported = (
            await c.post(
                "jobs/import",
                json=[
                    dict(
                        title=name,
                        description=f"Required: {skill}\nPreferred: Terraform\nYou will monitor servers.",
                    )
                ],
            )
        ).json()
        url = "jobs/" + imported["results"][0]["job_id"]
        current = (await c.get(url)).json()
        reviewed = (
            await c.post(
                url + "/revisions",
                json={
                    "base_revision_id": current["revision_id"],
                    "changes": {a["id"]: a["kind"] for a in current["requirements"]},
                },
            )
        ).json()
        assert (
            await c.post(
                "matches",
                json=dict(version_id=key, revision_id=reviewed["revision_id"]),
            )
        ).status_code == 201
    ranked = (await c.get("opportunities?version_id=" + key)).json()["items"]
    assert (
        len(ranked) == 3
        and ranked[0]["score"] >= ranked[1]["score"] >= ranked[2]["score"]
    )
    previous = None
    for status in ("saved", "applied", "interviewing"):
        request_id = str(uuid4())
        payload = dict(request_id=request_id, status=status, previous_event_id=previous)
        if status == "applied":
            preview = (await c.post(path + "/preview", json=body)).json()
            assert preview["operations"]
            draft = (await c.post(path + "/drafts", json=body)).json()
            assert draft["operations"] == preview["operations"]
            payload["version_id"] = key
        assert (
            await c.post("applications/" + j["job_id"] + "/events", json=payload)
        ).status_code == 201
        previous = request_id
    assert (await c.get("gaps?version_id=" + key)).json()["analyzed"] == 3


async def verify(c):
    a = (await c.get("applications")).json()["items"][0]
    assert [e["status"] for e in a["history"]] == ["interviewing", "applied", "saved"]
    assert (await c.get("drafts/" + a["draft_id"])).json()["status"] == "grounded"
    data = (await c.get("export")).json()
    assert (
        len(data["status_event"]) == len(data["match_report"]) == len(data["job"]) == 3
    )
    assert len(data["draft"]) == 1 and "embedding" not in data
    for path in ("versions/" + a["version_id"], "jobs/" + a["job_id"]):
        assert (await c.delete(path, headers={"X-Confirm": path})).status_code == 204
        remaining = (await c.get("export")).json()
        assert not remaining["draft"] and not remaining["match_run"]
        if path.startswith("versions"):
            assert remaining["application"][0]["resume_version_id"] is None
            assert len(remaining["status_event"]) == 3
        else:
            assert not remaining["application"] and not remaining["status_event"]
            assert len(remaining["job"]) == 2


async def journey(folder, first):
    cfg = Settings(data_dir=folder)
    if first:
        migrate(cfg)
    app = create_app(cfg)
    async with (
        app.router.lifespan_context(app),
        httpx.AsyncClient(
            transport=httpx.ASGITransport(app), base_url=ORIGIN + "/api/v1/"
        ) as c,
    ):
        await login(c)
        await (populate(c) if first else verify(c))


def start(folder, first):
    socket.socket.connect = deny
    asyncio.run(journey(folder, first))


def test_process_restart(tmp_path, monkeypatch):
    for key in ("ROLEMATCH_LIMITS", "ROLEMATCH_OLLAMA"):
        monkeypatch.delenv(key, raising=False)
    for first in [True, False]:
        process = get_context("spawn").Process(target=start, args=(tmp_path, first))
        process.start()
        process.join(90)
        if process.is_alive():
            process.terminate()
            process.join()
            pytest.fail("Acceptance process timed out")
        assert process.exitcode == 0
