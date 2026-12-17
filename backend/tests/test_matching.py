import pytest

from rolematch.scoring import groups, interval_months, skills, weighted


def test_skills():
    assert skills("ＪａｖａＳｃｒｉｐｔ") == {"javascript"}
    assert skills("No Java experience. Automated AWS infrastructure.") == {"aws"}
    assert not skills("Objective: learn Kubernetes")
    assert not skills("go to a meeting")
    assert skills("Worked with Go and K8s") == {"go", "kubernetes"}
    assert groups("AWS or Azure and Python and python") == [
        ("aws", "azure"),
        ("python",),
    ]
    assert not skills("JavaBeans, NoSQL")


def test_duration():
    assert interval_months(["2020-01 to 2021-12", "2021-04 to 2022-12"]) == 36
    assert interval_months(["undated"]) is None


def test_weights():
    assert weighted({}) == (None, 0)
    assert weighted({"required": 0, "preferred": 1}) == pytest.approx((1000 / 45, 0.45))


def test_vectors():
    import numpy as np

    from rolematch.vectors import checked, nearest

    for bad in ([0] * 384, [float("nan")] * 384, [1] * 384, [1]):
        with pytest.raises(ValueError):
            checked(bad)
    x = np.eye(1, 384, dtype=np.float32)[0]
    assert nearest(x, [x, x, x, x]) == [(0, 1), (1, 1), (2, 1)]


def test_missing_and_eligibility():
    from rolematch.scoring import assess

    evidence = [
        dict(
            id="a",
            text="Built Kubernetes on AWS. I require sponsorship.",
            section="experience",
            review_state="reviewed",
            locator="line 1",
            start=0,
            end=52,
        )
    ]
    reqs = [
        dict(id=str(i), kind=k, concept=t, source_span="0:1")
        for i, (k, t) in enumerate(
            [
                ("required", "CKA"),
                ("required", "5 years of AWS"),
                ("eligibility", "No sponsorship available"),
            ]
        )
    ]
    result = assess("", evidence, reqs, {})
    assert result["score"] == 0 and result["coverage"] == 0.55
    assert result["eligibility"] == "conflict"
    assert result["assessments"][1]["state"] == "unknown"
    assert assess("", [], [], {})["score"] is None


def test_reviewed_months_and_status():
    from rolematch.scoring import assess

    records = [
        dict(
            id=str(n),
            section="experience",
            locator="line 1",
            start=0,
            end=32,
            text=f"AWS: {d}",
            review_state="reviewed",
        )
        for n, d in enumerate(["2020-01 to 2021-12", "2021-01 to 2022-12"])
    ]
    req = [
        dict(id="1", kind="required", concept="5 years with AWS", source_span="0:16")
    ]
    result = assess("", records, req, {})
    assert result["components"]["experience"] == 0.6
    assert result["assessments"][0]["state"] == "shortfall"
    for e in records:
        e["review_state"] = "unreviewed"
    assert assess("", records, req, {})["assessments"][0]["state"] == "unknown"


def test_semantics_cannot_confirm_certificates():
    from rolematch.scoring import assess

    req = [dict(id="r", kind="required", concept="CKA", source_span="0:3")]
    r = assess(
        "",
        [
            dict(
                section="experience",
                text="Learning CKA for Kubernetes",
                review_state="reviewed",
            )
        ],
        req,
        {"r": [dict(similarity=0.99)]},
    )
    assert r["score"] == 0 and r["assessments"][0]["state"] == "missing"


def test_config_invalidation(monkeypatch):
    from uuid import uuid4

    from rolematch import matches, scoring, vectors

    pair = matches.Pair(version_id=uuid4(), revision_id=uuid4())
    hashes = {matches.identity(pair)}
    monkeypatch.setattr(vectors, "POLICY", "changed")
    hashes.add(matches.identity(pair))
    monkeypatch.setattr(matches, "REVISION", "changed")
    hashes.add(matches.identity(pair))
    monkeypatch.setitem(scoring.ALIASES, "version", 50)
    hashes.add(matches.identity(pair))
    monkeypatch.setitem(scoring.WEIGHTS, "role", 12)
    hashes.add(matches.identity(pair))
    assert len(hashes) == 5


@pytest.mark.anyio
async def test_timeout_busy_and_cancel(monkeypatch):
    import asyncio
    import threading

    from fastapi import HTTPException

    from rolematch.matches import Matcher

    start = threading.Event()
    finish = threading.Event()

    def compute(pair):
        start.set()
        finish.wait(2)
        return "result", True

    m = Matcher(None)
    monkeypatch.setattr(m, "compute", compute)
    with pytest.raises(TimeoutError):
        await m.run("a", timeout=0.01)
    with pytest.raises(HTTPException) as ex:
        await m.run("b")
    assert ex.value.status_code == 429
    waiter = asyncio.create_task(m.run("a"))
    await asyncio.sleep(0.01)
    waiter.cancel()
    with pytest.raises(asyncio.CancelledError):
        await waiter
    assert not m.active.done()
    finish.set()
    await m.close()
    assert start.is_set() and m.active.done()


def test_frozen_inputs():
    import json

    from evaluation.run import ROOT, baseline, corpus

    data = corpus()
    assert len(data["jobs"]) == 30 and len(data["profiles"]) == 12
    assert all(len(q["grades"]) == 12 for q in data["jobs"])
    assert baseline() == json.loads((ROOT / "keyword-v1.json").read_text())


def test_uncertain_time_and_training():
    from rolematch.scoring import assess

    row = dict(
        id="x",
        section="experience",
        review_state="reviewed",
        text="2020-01 to 2025-12 Built services in Python.",
        locator="p1",
        start=0,
        end=43,
    )
    req = dict(id="r", kind="required", source_span="0:19")
    assert (
        assess("", [row], [dict(req, concept="5 years with UnlistedTool")], {})["score"]
        == 0
    )
    assert not skills("Training goal: study AWS")
    assert not groups("must go to the office")
    assert not skills("Go to meetings every day")


def test_reviewed_eligibility_only():
    from rolematch.scoring import assess

    req = dict(
        id="1",
        kind="eligibility",
        concept="No visa sponsorship available",
        source_span="0:29",
    )
    e = dict(
        id="2",
        section="unknown",
        text="I require visa sponsorship.",
        locator="p1",
        start=1,
        end=28,
        review_state="unreviewed",
    )
    assert assess("", [e], [req], {})["eligibility"] == "unknown"
    assert (
        assess("", [dict(e, review_state="reviewed")], [req], {})["eligibility"]
        == "conflict"
    )


def test_empty_and_repeated_chunks():
    from rolematch.vectors import chunks

    def tok(text, **kw):
        return {"input_ids": [1, 2]}

    assert chunks([], tok) == []
    row = dict(
        id="1",
        text="• Fix incidents. • Fix incidents.",
        locator="p1",
        start=0,
        section="projects",
    )
    a, b = chunks([row], tok)
    assert a.index != b.index and a.start != b.start
