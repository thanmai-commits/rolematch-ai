import sqlite3

import httpx
import pytest
from alembic import command

from rolematch import package
from rolematch.config import Settings
from rolematch.db import migration_config


def test_explicit_setup(tmp_path):
    cfg = Settings(data_dir=tmp_path)
    with pytest.raises(RuntimeError):
        package.prepare(cfg, "serve")
    assert not list(tmp_path.iterdir())
    package.prepare(cfg, "init")
    package.prepare(cfg, "init")
    with package.exclusive(tmp_path), pytest.raises(BlockingIOError):
        with package.exclusive(tmp_path):
            pytest.fail("second owner")
    out = tmp_path / "copy"
    package.backup(cfg, out)
    with sqlite3.connect(out) as c:
        assert c.execute("PRAGMA integrity_check").fetchone() == ("ok",)
        assert c.execute("SELECT * FROM alembic_version").fetchone() == (
            "fa964b0605cb",
        )


def test_previous_requires_upgrade(tmp_path):
    cfg = Settings(data_dir=tmp_path)
    config = migration_config()
    config.attributes["settings"] = cfg
    command.upgrade(config, "17173c4e34f6")
    for action in ("serve", "init"):
        with pytest.raises(RuntimeError):
            package.prepare(cfg, action)
    package.prepare(cfg, "upgrade")
    package.prepare(cfg, "serve")


def test_nonempty_and_insecure(tmp_path):
    cfg = Settings(data_dir=tmp_path)
    (tmp_path / "orphan").touch()
    with pytest.raises(RuntimeError):
        package.prepare(cfg, "init")
    tmp_path.chmod(0o755)
    with pytest.raises(PermissionError):
        package.prepare(cfg, "init")


def test_migration_interrupted(tmp_path, monkeypatch):
    cfg = Settings(data_dir=tmp_path)

    def fail(_):
        (tmp_path / "rolematch.sqlite3").touch()
        raise OSError("synthetic interruption")

    monkeypatch.setattr(package, "migrate", fail)
    with pytest.raises(OSError):
        package.prepare(cfg, "init")
    for action in ["init", "serve"]:
        with pytest.raises(RuntimeError):
            package.prepare(cfg, action)


@pytest.mark.anyio
async def test_packaged_routes(tmp_path):
    root = tmp_path / "ui"
    root.mkdir()
    (root / "assets").mkdir()
    (root / "index.html").write_text("private UI")
    cfg = Settings(data_dir=tmp_path / "db")
    cfg.data_dir.mkdir(mode=0o700)
    package.prepare(cfg, "init")
    app = package.application(cfg, root)
    url = "http://127.0.0.1:8000"
    async with (
        app.router.lifespan_context(app),
        httpx.AsyncClient(transport=httpx.ASGITransport(app), base_url=url) as c,
    ):
        page = await c.get("/")
        assert (
            page.text == "private UI"
            and "frame-ancestors 'none'" in page.headers["content-security-policy"]
        )
        assert (
            await c.get("/", headers={"Host": "foreign.invalid"})
        ).status_code == 403
        assert (await c.get("/api/v1/dashboard")).status_code == 403
        assert (await c.get("/rolematch.sqlite3")).status_code == 404
        assert (await c.get("/assets/missing.js")).status_code == 404
        assert (await c.get("/api/v1/ready")).status_code == 200
