import json
import logging
from uuid import uuid4

from fastapi.responses import JSONResponse

ORIGINS = ["http://127.0.0.1:5173", "http://127.0.0.1:8000"]
log = logging.getLogger("uvicorn.error.rolematch")


def error(request, status):
    messages = {
        403: "Forbidden",
        404: "Not found",
        405: "Method not allowed",
        422: "Invalid request",
        503: "Database unavailable or migration required",
    }
    return JSONResponse(
        {
            "code": f"http_{status}",
            "message": messages.get(status, "Request failed"),
            "request_id": request.state.request_id,
        },
        status_code=status,
    )


async def guard(request, call_next):
    request.state.request_id = uuid4().hex
    origins = request.headers.getlist("origin")
    hosts = request.headers.getlist("host")
    if (
        len(hosts) != 1
        or hosts[0] not in {"127.0.0.1", "127.0.0.1:8000", "127.0.0.1:5173"}
        or (origins and (len(origins) != 1 or origins[0] not in ORIGINS))
    ):
        response = error(request, 403)
    else:
        try:
            response = await call_next(request)
        except Exception:  # noqa: BLE001 - final HTTP boundary must suppress sensitive details
            response = error(request, 500)
    response.headers["X-Request-ID"] = request.state.request_id
    log.info(
        json.dumps(
            {"request_id": request.state.request_id, "status": response.status_code}
        )
    )
    return response
