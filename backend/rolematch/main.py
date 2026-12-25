import asyncio
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.exc import OperationalError
from starlette.exceptions import HTTPException

from . import (
    documents,
    drafts,
    ingestion,
    matches,
    sessions,
    tracker,
    vectors,
    workspace,
)
from .api import router
from .config import Settings
from .db import database
from .providers import Limits, Providers
from .security import ORIGINS, error, guard


def create_app(settings: Settings | None = None):
    @asynccontextmanager
    async def lifespan(app):
        app.state.imports = asyncio.Semaphore(2)
        app.state.parsers = asyncio.Semaphore(2)
        app.state.sessions = {}
        limits = Limits.model_validate_json(os.getenv("ROLEMATCH_LIMITS", "{}"))
        app.state.providers = Providers(limits, os.getenv("ROLEMATCH_OLLAMA") == "1")
        app.state.engine = database(settings or Settings.load())
        app.state.matcher = matches.Matcher(app.state.engine)
        try:
            yield
        finally:
            await app.state.matcher.close()
            app.state.engine.dispose()

    app = FastAPI(
        title="RoleMatch AI",
        version="0.1.0",
        lifespan=lifespan,
        docs_url=None,
        redoc_url=None,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=ORIGINS,
        allow_methods=["GET", "POST", "PATCH", "DELETE"],
        allow_headers=["X-Session", "X-RoleMatch", "X-Confirm"],
        allow_credentials=True,
    )
    app.middleware("http")(guard)

    @app.exception_handler(HTTPException)
    async def http_error(request, exc):
        return error(request, exc.status_code)

    @app.exception_handler(RequestValidationError)
    async def validation_error(request, exc):
        return error(request, 422)

    @app.exception_handler(OperationalError)
    async def storage_failure(request, exc):
        return error(
            request,
            503,
            "Storage unavailable. Check the local database and refresh before retrying.",
        )

    @app.exception_handler(TimeoutError)
    async def timeout(request, exc):
        return error(request, 504)

    @app.exception_handler(documents.Rejected)
    async def reject(request, exc):
        if exc.status == 423:
            return error(request, 422, "No readable text. Use a text PDF or UTF-8 TXT.")
        return error(request, exc.status)

    @app.exception_handler(vectors.InvalidVector)
    async def invalid_vector(request, exc):
        return error(
            request,
            503,
            "Invalid local vector. Check the model and cache before retrying.",
        )

    @app.exception_handler(vectors.Unavailable)
    async def unavailable(request, exc):
        return error(
            request,
            503,
            "Local encoder unavailable. Run the model setup command and retry.",
        )

    app.include_router(tracker.router)
    app.include_router(workspace.router)
    app.include_router(drafts.router)
    app.include_router(matches.router)
    app.include_router(ingestion.router)
    app.include_router(router)
    app.include_router(sessions.router)
    return app
