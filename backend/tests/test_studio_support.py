"""Studio must explain the specific criterion each source supports."""

from uuid import uuid4

import pytest

from rolematch.contracts import Span
from rolematch.generation import blocks_for
from rolematch.matches import Assessment
from rolematch.scoring import assess


@pytest.mark.parametrize(
    ("requirement", "expected"),
    [
        ("Required: Linux and Terraform", "linux"),
        ("Required: (AWS or Azure) and Terraform", "aws or azure"),
    ],
)
def test_partial_requirement_support(requirement, expected):
    span = Span(
        id=uuid4(),
        text="Linux, AWS",
        section="experience",
        locator="line 2",
        start=11,
        end=21,
        review_state="reviewed",
    )
    req = dict(
        id=uuid4(),
        concept=requirement,
        source_span=f"0:{len(requirement)}",
        kind="required",
        reviewed=True,
    )
    result = assess("", [span.model_dump()], [req], {}, reference="2026-12")
    assessments = [Assessment(**row) for row in result["assessments"]]
    assert [(a.group, a.state) for a in assessments] == [
        (expected, "supported"),
        ("terraform", "missing"),
    ]
    (block,) = blocks_for([span], assessments)
    assert block.supports == [f"Required: {expected}"]
    assert block.priority == 0
