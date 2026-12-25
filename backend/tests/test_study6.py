"""Protocol checks independent of native libraries and benchmark timing."""

import pytest

from study6.evaluate import grade
from study6.load import metrics
from study6.probes import capacity


def test_order_and_abstention():
    rows = [
        dict(j=i, grade=3 if i == 5 else 0, method=0 if i < 5 else None)
        for i in reversed(range(6))
    ]
    assert grade(rows, "method")["top"] == [0, 1, 2, 3, 4]
    assert grade(rows, "method")["recall"] == 0
    assert grade(rows, "excluded")["precision"] == 0
    assert grade(rows[:1], "method")["ndcg"] == 1


def test_tail_reporting():
    assert metrics([0.001] * 8) == dict(p50_ms=1, p95_ms=1, n=8)
    assert metrics([n / 1000 for n in range(1, 101)])["p99_ms"] == 99


@pytest.mark.anyio
async def test_capacity_queries(tmp_path, monkeypatch):
    monkeypatch.delenv("ROLEMATCH_LIMITS", raising=False)
    monkeypatch.delenv("ROLEMATCH_OLLAMA", raising=False)
    import study6.probes as probes

    original = probes.measure

    async def once(fn):
        return await original(fn, 1, 0)

    monkeypatch.setattr(probes, "measure", once)
    result = await capacity(tmp_path, 10)
    assert result["timeline"]["n"] == result["gaps"]["n"] == 1
    assert result["db_bytes"] > 0


def test_literal_slash_and_alternatives():
    from collections import Counter

    from study6.evaluate import evidence_metrics

    counts = Counter()
    evidence_metrics(
        [
            dict(
                kind="required",
                group="ci/cd",
                state="supported",
                citations=[{"evidence_id": "0"}],
            ),
            dict(kind="required", group="aws or azure", state="missing"),
        ],
        {"acceptable": [["ci/cd"]]},
        {"required": ["ci/cd", "azure/aws"], "preferred": []},
        counts,
    )
    assert (
        counts["correct"]
        == counts["cited"]
        == counts["missing_found"]
        == counts["missing_gold"]
        == 1
    )
