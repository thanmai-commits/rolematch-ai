"""Private image entry point. Initialization and upgrades are separate decisions."""

import fcntl
import os
import shutil
import sqlite3
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path

from .config import ROOT, Settings
from .db import database, migrate
from .services import ready


def private(folder):
    if folder.stat().st_uid != os.getuid() or folder.stat().st_mode & 0o077:
        raise PermissionError("Check private volume owner and permissions")


@contextmanager
def exclusive(folder):
    private(folder)
    fd = os.open(folder, os.O_RDONLY | os.O_DIRECTORY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield
    finally:
        os.close(fd)


def prepare(cfg, action):
    private(cfg.data_dir)
    path = cfg.data_dir / "rolematch.sqlite3"
    if action == "init" and not any(cfg.data_dir.iterdir()):
        migrate(cfg)
    elif path.is_symlink() or not path.is_file() or not path.stat().st_size:
        raise RuntimeError(
            "Missing or incomplete library. Initialize an empty volume or restore a backup."
        )
    elif action == "upgrade":
        migrate(cfg)
    engine = database(cfg)
    try:
        if not ready(engine):
            raise RuntimeError(
                "Incompatible library. Stop, back up and review migrations before upgrade."
            )
        with engine.connect() as conn:
            conn.exec_driver_sql(
                "UPDATE alembic_version SET version_num=version_num WHERE 0"
            )
            conn.rollback()
    finally:
        engine.dispose()


def backup(cfg, destination):
    path = cfg.data_dir / "rolematch.sqlite3"
    if path.is_symlink() or not path.is_file() or not path.stat().st_size:
        raise RuntimeError("No library to back up.")
    with destination.open("xb"):
        pass
    source = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)
    try:
        copy = sqlite3.connect(destination)
        try:
            source.backup(copy)
            if copy.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
                raise RuntimeError("Backup integrity check failed.")
        finally:
            copy.close()
    finally:
        source.close()


def application(cfg, root):
    from fastapi.staticfiles import StaticFiles

    from .main import create_app

    if not (root / "index.html").is_file() or not (root / "assets").is_dir():
        raise RuntimeError("Missing private UI. Rebuild the image.")
    app = create_app(cfg)

    @app.middleware("http")
    async def headers(request, call_next):
        response = await call_next(request)
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; object-src 'none'; base-uri 'none'; "
            "frame-ancestors 'none'; form-action 'none'"
        )
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        return response

    app.mount("/", StaticFiles(directory=root, html=True))
    return app


def main(action):
    os.umask(0o077)
    if action in ("model", "verify"):
        from . import model_setup

        folder = model_setup.directory()
        private(folder.parent)
        if action == "model":
            model_setup.setup()
        else:
            model_setup.verify(folder)
            print("Verified", model_setup.REVISION)
        return
    cfg = Settings.load()
    with exclusive(cfg.data_dir):
        if action == "backup":
            # Keep the consistent copy on the volume, away from size-limited tmpfs.
            with tempfile.TemporaryDirectory(dir=cfg.data_dir) as tmp:
                path = Path(tmp) / "copy"
                backup(cfg, path)
                with path.open("rb") as src:
                    shutil.copyfileobj(src, sys.stdout.buffer)
            return
        if action not in ("serve", "init", "upgrade"):
            raise RuntimeError("Unknown package command")
        prepare(cfg, action)
        if action == "serve":
            import uvicorn

            uvicorn.run(
                application(cfg, ROOT / "web"),
                host="0.0.0.0",
                port=8000,
                proxy_headers=False,
                access_log=False,
                timeout_graceful_shutdown=15,
                workers=1,
            )
        else:
            print("Library ready")


if __name__ == "__main__":
    try:
        main(sys.argv[1])
    except BlockingIOError:
        sys.exit("Library in use. Stop the app before maintenance.")
    except PermissionError:
        sys.exit("Check volume ownership (10001) and mode (0700).")
    except RuntimeError as error:
        sys.exit(str(error))
    except Exception:  # noqa: BLE001 - keep private paths and SQL out of logs
        sys.exit(
            "Package operation failed. Check storage, permissions, schema and model integrity."
        )
