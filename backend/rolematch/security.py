import asyncio
import json
import logging
from uuid import uuid4

from fastapi.responses import JSONResponse

from .json_input import parse
from .sessions import valid

ORIGINS = ["http://127.0.0.1:5173", "http://127.0.0.1:8000"]
log = logging.getLogger("uvicorn.error.rolematch")


def permitted(request, origins):
    path = request.scope["path"]
    if path in {
        "/api/v1/health",
        "/api/v1/ready",
        "/openapi.json",
    } or not path.startswith("/api/"):
        return True
    if request.method == "OPTIONS":
        return bool(origins)
    if request.method != "GET" and not origins:
        return False
    if path == "/api/v1/session" and request.method == "POST":
        return request.headers.getlist("x-rolematch") == ["local"]
    return valid(request)


def error(request, status, message=None):
    messages = {
        400: "Malformed request",
        403: "Forbidden",
        409: "Stale revision or identity conflict",
        413: "Size or resource limit exceeded",
        415: "Unsupported file or media type",
        429: "Local processing busy. Retry shortly.",
        504: "Processing deadline reached. Retry shortly.",
        404: "Not found",
        405: "Method not allowed",
        422: "Invalid request",
        502: "Provider response rejected. Try the offline template.",
        503: "Database unavailable or migration required",
    }
    if request.scope["path"].endswith(("/drafts", "/preview", "/consent", "/settings")):
        messages.update(
            {
                503: "Provider unavailable. Check your configuration or use the offline template.",
                429: "Generation busy or budget exhausted. Check limits before retrying.",
                504: "Provider deadline reached. Use the offline template or retry later.",
                409: "Review both sources and run a current match before drafting.",
            }
        )
    return JSONResponse(
        {
            "code": f"http_{status}",
            "message": message or messages.get(status, "Request failed"),
            "request_id": request.state.request_id,
        },
        status_code=status,
    )


def bounded_review(request, cap):
    length = request.headers.get("content-length", "")
    return (
        len(request.headers.getlist("content-length")) == 1
        and "transfer-encoding" not in request.headers
        and length.isascii()
        and length.isdigit()
        and len(length) <= 6
        and int(length) <= cap
    )


async def guard(request, call_next):
    request.state.request_id = uuid4().hex
    origins = request.headers.getlist("origin")
    hosts = request.headers.getlist("host")
    if (
        not permitted(request, origins)
        or len(hosts) != 1
        or hosts[0] not in {"127.0.0.1", "127.0.0.1:8000", "127.0.0.1:5173"}
        or (origins and (len(origins) != 1 or origins[0] not in ORIGINS))
    ):
        response = error(request, 403)
    else:
        try:
            response = await dispatch(request, call_next)
        except TimeoutError:
            response = error(request, 504)
        except Exception:  # noqa: BLE001 - final HTTP boundary must suppress sensitive details
            response = error(request, 500)
    if getattr(request.state, "checkpoint_pending", False):
        response.headers["X-Checkpoint"] = "pending"
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Request-ID"] = request.state.request_id
    log.info(
        json.dumps(
            {
                "request_id": request.state.request_id,
                "status": response.status_code,
                "category": {
                    500: "unexpected_error",
                    504: "deadline",
                    502: "provider_response",
                    503: "unavailable",
                    429: "capacity",
                }.get(response.status_code, "request"),
            }
        )
    )
    return response


async def dispatch(request, call_next):
    # Upload handlers enforce separate streaming caps for document and listing imports.
    path = request.scope["path"]
    if request.method in {"POST", "PATCH"}:
        limit = None
        if path.endswith(("/review", "/revisions", "/matches")):
            limit = 2048 if path.endswith("/matches") else 262144
        elif path.endswith(
            ("/drafts", "/preview", "/consent", "/settings", "/events")
        ) or path.startswith("/api/v1/drafts/"):
            limit = 32768
        if limit:
            if not bounded_review(request, limit):
                return error(request, 413)
            if (
                len(request.headers.getlist("content-type")) != 1
                or request.headers["content-type"].split(";")[0].strip().lower()
                != "application/json"
            ):
                return error(request, 415)
            async with asyncio.timeout(15):
                raw = await request.body()
            if len(raw) != int(request.headers["content-length"]):
                return error(request, 413)
            try:
                parse(raw.decode("utf-8"))
            except ValueError, RecursionError:
                return error(request, 400)
    return await call_next(request)
