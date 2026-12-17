from typing import Annotated, Literal

from fastapi import APIRouter, HTTPException, Query, Request
from pydantic import BaseModel, ConfigDict

from .services import ready


class ErrorResponse(BaseModel):
    code: str
    message: str
    request_id: str


router = APIRouter(
    prefix="/api/v1",
    responses={code: {"model": ErrorResponse} for code in (403, 422, 500)},
)


class EmptyQuery(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Status(BaseModel):
    status: Literal["ok", "ready"]
    version: str


@router.get("/health")
def health(request: Request, query: Annotated[EmptyQuery, Query()]) -> Status:
    return Status(status="ok", version=request.app.version)


@router.get(
    "/ready",
    responses={
        503: {
            "model": ErrorResponse,
            "description": "Database unavailable or migration required",
        }
    },
)
def readiness(request: Request, query: Annotated[EmptyQuery, Query()]) -> Status:
    if not ready(request.app.state.engine):
        raise HTTPException(503)
    return Status(status="ready", version=request.app.version)
