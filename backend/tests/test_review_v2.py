from uuid import uuid4

import pytest

from rolematch import matches, scoring


def check(
    text,
    requirement,
    section="skills",
    kind="required",
    state="reviewed",
    month="2024-12",
):
    evidence = dict(
        id="a",
        text=text,
        section=section,
        review_state=state,
        locator="line 2",
        start=0,
        end=len(text),
    )
    req = dict(id="b", kind=kind, concept=requirement, source_span="0:1")
    return scoring.assess("", [evidence], [req], {}, reference=month)


def test_review_and_grouping():
    assert (
        check("AWS", "AWS", state="unreviewed")["assessments"][0]["state"]
        != "supported"
    )
    assert check("AWS", "AWS or Azure and Python")["score"] is None
    assert check("AWS", "(AWS or Azure) and Python")["score"] == 50
    assert check("Linux", "(Linux and AWS) or Python")["score"] is None
    assert check("Linux", "Linux or UnknownService")["score"] is None


@pytest.mark.parametrize(
    "text",
    [
        "Bachelor degree in progress",
        "Bachelor expected 2029",
        "Incomplete bachelor",
        "Bachelor candidate",
        "No bachelor",
        "Bachelor coursework",
        "Bachelor degree",
        "Bachelor degree not completed",
    ],
)
def test_incomplete(text):
    assert check(text, "Bachelor degree", "education")["score"] == 0


def test_completion():
    assert (
        check("Earned Bachelor degree", "Bachelor degree", "education")["score"] == 100
    )


@pytest.mark.parametrize(
    "text",
    [
        "CKA expired",
        "Studying for CKA",
        "CKA exam scheduled",
        "I haven't earned CKA",
        "CKA?",
        "CKA training",
    ],
)
def test_cert(text):
    assert check(text, "CKA", "certifications")["score"] == 0


def test_negation():
    assert check("I haven't used Linux", "Linux")["score"] == 0
    assert check("Linux", "Linux certification")["score"] != 100
    assert check("CKA", "CKA", "certifications")["score"] == 100


def test_preferred_and_cache():
    args = ("2024-01 to present AWS", "1 year of AWS", "experience")
    assert check(*args)["components"]["experience"] == 1
    optional = check(*args, kind="preferred", month="2024-06")
    assert (
        optional["components"]["experience"] is None
        and optional["components"]["preferred"] == 0.5
    )
    p = matches.Pair(version_id=uuid4(), revision_id=uuid4(), reference_date="2024-01")
    assert matches.identity(p) != matches.identity(
        p.model_copy(update={"reference_date": "2024-02"})
    )
    assert scoring.REFERENCE == "2026-12"


def test_ambiguous_clause_cannot_mask_simple_requirement():
    evidence = dict(
        id="a",
        text="Linux",
        section="skills",
        review_state="reviewed",
        locator="line 1",
        start=0,
        end=5,
    )
    requirements = [
        dict(id=str(i), kind="required", concept=t, source_span="0:1")
        for i, t in enumerate(["Linux certification", "Linux"])
    ]
    result = scoring.assess("", [evidence], requirements, {}, reference="2024-01")
    assert [a["state"] for a in result["assessments"]] == ["ambiguous", "supported"]


def test_compound_experience():
    assert (
        check(
            "2019-01 to present AWS Python",
            "2 years of AWS and 5 years of Python",
            "experience",
        )["score"]
        is None
    )
    assert (
        check("2020-01 to present Linux", "2 years of Linux or AWS", "experience")[
            "score"
        ]
        is None
    )
    assert check("AWS", "AWS and UnlistedTool")["score"] is None
