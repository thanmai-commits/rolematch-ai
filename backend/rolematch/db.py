from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import URL, create_engine, event

from .config import Settings


def database(cfg: Settings):
    directory = cfg.data_dir
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    if directory.stat().st_mode & 0o077:
        raise PermissionError("Require a private data directory (0700)")
    file = directory / "rolematch.sqlite3"
    if file.is_symlink():
        raise PermissionError("Database symlinks are forbidden")
    file.touch(mode=0o600, exist_ok=True)
    engine = create_engine(
        URL.create("sqlite", database=str(file)),
        hide_parameters=True,
        connect_args={"timeout": 5},
    )

    @event.listens_for(engine, "connect")
    def configure(conn, _):
        conn.execute("PRAGMA foreign_keys=ON")
        conn.execute("PRAGMA journal_mode=WAL")
        conn.autocommit = False

    return engine


def migration_config():
    return Config(str(Path(__file__).resolve().parents[1] / "alembic.ini"))


def migrate(cfg: Settings):
    config = migration_config()
    config.attributes["settings"] = cfg
    command.upgrade(config, "head")
