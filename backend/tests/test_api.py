from pathlib import Path

import pytest
from httpx import ASGITransport, AsyncClient
from pydantic import ValidationError

from rolematch.config import Settings
from rolematch.db import migrate
from rolematch.main import create_app


def test_config():
    for path in ("relative", str(Path.cwd())):
        with pytest.raises(ValidationError):
            Settings(data_dir=path)


@pytest.mark.anyio
async def test_api(tmp_path, caplog):
    cfg = Settings(data_dir=tmp_path)
    app = create_app(cfg)
    async with (
        app.router.lifespan_context(app),
        AsyncClient(
            transport=ASGITransport(app), base_url="http://127.0.0.1"
        ) as client,
    ):
        assert (await client.get("/api/v1/health")).json()["status"] == "ok"
        assert (await client.get("/api/v1/ready")).status_code == 503
        migrate(cfg)
        assert (await client.get("/api/v1/ready")).status_code == 200
        assert (await client.get("/openapi.json")).json()["info"]["version"] == "0.1.0"
        assert (await client.get("/unknown")).json()["code"] == "http_404"
        caplog.set_level("INFO", logger="uvicorn.error.rolematch")
        for origin, status in [
            ("http://127.0.0.1:5173", 200),
            ("https://bad.example", 403),
        ]:
            r = await client.get("/api/v1/health", headers={"origin": origin})
            assert r.status_code == status
            assert r.headers.get("access-control-allow-origin") == (
                origin if status == 200 else None
            )
        r = await client.get(
            "/api/v1/health?token=PRIVATE",
            headers={"Authorization": "PRIVATE", "X-Request-ID": "PRIVATE"},
        )
        assert (
            r.status_code == 422 and r.json()["request_id"] == r.headers["x-request-id"]
        )
        assert "PRIVATE" not in caplog.text + r.text
        assert (
            await client.get("/api/v1/health", headers={"host": "evil.test"})
        ).status_code == 403


@pytest.mark.anyio
async def test_unexpected_error(tmp_path, caplog):
    app = create_app(Settings(data_dir=tmp_path))

    @app.get("/failure")
    def simulate():
        raise RuntimeError("PRIVATE")

    caplog.set_level("INFO", logger="uvicorn.error.rolematch")
    async with (
        app.router.lifespan_context(app),
        AsyncClient(
            transport=ASGITransport(app), base_url="http://127.0.0.1"
        ) as client,
    ):
        r = await client.get("/failure")
        assert r.status_code == 500
        assert r.json()["request_id"] in caplog.text
        assert "PRIVATE" not in caplog.text + r.text
        assert "unexpected_error" in caplog.text
