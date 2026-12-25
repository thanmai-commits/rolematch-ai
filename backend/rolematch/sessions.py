"""One local process. No credentials on disk or in URL parameters."""

from secrets import compare_digest, token_urlsafe
from time import monotonic

from fastapi import APIRouter, Request, Response
from pydantic import BaseModel

router = APIRouter(prefix="/api/v1")
COOKIE = "rm_session"
TTL = 1800


class Session(BaseModel):
    token: str


def valid(request: Request) -> bool:
    record = request.app.state.sessions.get(request.cookies.get(COOKIE))
    supplied = request.headers.getlist("x-session")
    return bool(
        record
        and record[0] > monotonic()
        and len(supplied) == 1
        and supplied[0].isascii()
        and compare_digest(record[1], supplied[0])
    )


@router.post("/session")
async def establish(request: Request, response: Response) -> Session:
    sessions = request.app.state.sessions
    now = monotonic()
    for key in list(sessions):
        if sessions[key][0] <= now:
            del sessions[key]
    key = request.cookies.get(COOKIE)
    if key not in sessions:
        if len(sessions) >= 32:
            del sessions[next(iter(sessions))]
        key = token_urlsafe(32)
        sessions[key] = (now + TTL, token_urlsafe(32), "template")
    expires, token, _ = sessions[key]
    response.set_cookie(
        COOKIE,
        key,
        httponly=True,
        samesite="strict",
        path="/api/v1",
        max_age=max(1, int(expires - now)),
    )
    return Session(token=token)


@router.delete("/session", status_code=204)
async def logout(request: Request, response: Response):
    request.app.state.sessions.pop(request.cookies[COOKIE], None)
    response.delete_cookie(COOKIE, path="/api/v1")
