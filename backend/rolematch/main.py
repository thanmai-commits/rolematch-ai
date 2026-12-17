from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from starlette.exceptions import HTTPException

from .api import router
from .config import Settings
from .db import database
from .security import ORIGINS, error, guard


def create_app(settings: Settings | None = None):
    @asynccontextmanager
    async def lifespan(app):
        app.state.engine = database(settings or Settings.load())
        try:
            yield
        finally:
            app.state.engine.dispose()

    app = FastAPI(
        title="RoleMatch AI",
        version="0.1.0",
        lifespan=lifespan,
        docs_url=None,
        redoc_url=None,
    )
    app.add_middleware(CORSMiddleware, allow_origins=ORIGINS, allow_methods=["GET"])
    app.middleware("http")(guard)

    @app.exception_handler(HTTPException)
    async def http_error(request, exc):
        return error(request, exc.status_code)

    @app.exception_handler(RequestValidationError)
    async def validation_error(request, exc):
        return error(request, 422)

    app.include_router(router)
    return app
