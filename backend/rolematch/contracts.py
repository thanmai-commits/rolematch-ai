from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, TypeAdapter, field_validator

Section = Literal[
    "skills", "education", "experience", "projects", "certifications", "unknown"
]
Kind = Literal["required", "preferred", "eligibility", "unknown"]


class Review(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ResumeReview(Review):
    base_version_id: UUID
    changes: dict[UUID, Section] = Field(min_length=1, max_length=2000)


class JobReview(Review):
    base_revision_id: UUID
    changes: dict[UUID, Kind] = Field(min_length=1, max_length=2000)


class Listing(Review):
    title: str = Field(min_length=1, max_length=300)
    description: str = Field(min_length=1, max_length=50000)
    company: str | None = Field(None, max_length=300)
    location: str | None = Field(None, max_length=300)
    source_url: str | None = Field(None, max_length=2048)
    external_id: str | None = Field(None, max_length=300)

    @field_validator("*", mode="before")
    @classmethod
    def clean(cls, value):
        if isinstance(value, str):
            if any(ord(c) < 32 and c not in "\t\n\r" for c in value):
                raise ValueError
            if not value.strip():
                return None
        return value

    @field_validator("source_url")
    @classmethod
    def display_url(cls, value):
        if value:
            if any(
                c.isspace() or c == "\\" for c in value
            ) or not value.lower().startswith(("http://", "https://")):
                raise ValueError
            url = TypeAdapter(HttpUrl).validate_python(value)
            if url.username or url.password:
                raise ValueError
        return value


class Summary(BaseModel):
    id: UUID
    label: str
    current_id: UUID
    sequence: int
    company: str | None = None


class Page(BaseModel):
    items: list[Summary]
    next_cursor: int | None


class Record(BaseModel):
    id: UUID
    sequence: int
    created_at: datetime


class Span(BaseModel):
    id: UUID
    text: str
    section: Section
    locator: str
    start: int
    end: int
    review_state: str


class Fact(BaseModel):
    evidence_id: UUID
    kind: Section
    value: str | None
    review_state: str
    start_date: str | None = None
    end_date: str | None = None


class ResumeDetail(BaseModel):
    facts: list[Fact]
    resume_id: UUID
    version_id: UUID
    sequence: int
    label: str
    kind: str
    byte_count: int
    content_hash: str
    parser_version: str
    extracted_text: str
    evidence: list[Span]
    history: list[Record]


class Requirement(BaseModel):
    reviewed: bool = False
    id: UUID
    kind: Kind
    concept: str
    source_span: str


class JobDetail(Listing):
    job_id: UUID
    revision_id: UUID
    sequence: int
    requirements: list[Requirement]
    history: list[Record]


class Outcome(BaseModel):
    index: int
    status: Literal["created", "duplicate", "revised", "conflict", "invalid"]
    job_id: UUID | None = None
    revision_id: UUID | None = None
    error: str | None = None


class Batch(BaseModel):
    results: list[Outcome]
