import pytest
from alembic import command
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from rolematch.config import Settings
from rolematch.db import database, migrate, migration_config
from rolematch.schema import resume, version
from rolematch.services import ready


def test_roundtrip(tmp_path):
    cfg = Settings(data_dir=tmp_path)
    migrate(cfg)
    migrate(cfg)
    engine = database(cfg)
    try:
        assert ready(engine)
        with engine.begin() as c:
            assert c.exec_driver_sql("PRAGMA journal_mode").scalar() == "wal"
            assert c.exec_driver_sql("PRAGMA busy_timeout").scalar() == 5000
            key = c.execute(
                resume.insert().values(label="Example")
            ).inserted_primary_key[0]
            row = version.insert().values(
                resume_id=key, sequence=1, content_hash="abc", parser_version="1"
            )
            c.execute(row)
        with pytest.raises(IntegrityError), engine.begin() as c:
            c.execute(row)
        with engine.begin() as c:
            c.execute(resume.delete())
            assert c.execute(select(version)).first() is None
        with pytest.raises(IntegrityError), engine.begin() as c:
            c.execute(row)
    finally:
        engine.dispose()
    config = migration_config()
    config.attributes["settings"] = cfg
    command.downgrade(config, "base")
    migrate(cfg)
    command.check(config)


def test_job_boundaries(tmp_path):
    from rolematch.schema import application, job, match_run, requirement, revision

    cfg = Settings(data_dir=tmp_path)
    migrate(cfg)
    engine = database(cfg)
    try:
        with engine.begin() as c:

            def add(table, **values):
                return c.execute(table.insert().values(**values)).inserted_primary_key[
                    0
                ]

            parent = add(resume, label="Synthetic")
            v = add(
                version,
                resume_id=parent,
                sequence=1,
                content_hash="x",
                parser_version="1",
            )
            j = add(job, external_key="test-1")
            rev = add(
                revision, job_id=j, title="SRE", description="Example", digest="abc"
            )
            add(application, job_id=j, resume_version_id=v)
            add(
                match_run,
                resume_version_id=v,
                job_revision_id=rev,
                config_hash="c",
                score=None,
            )
        for invalid in [
            revision.insert().values(
                job_id=j, title="Other", description="Example", digest="abc"
            ),
            requirement.insert().values(
                job_revision_id=rev, kind="invalid", concept="SQL", source_span="1"
            ),
            application.insert().values(job_id=j),
            match_run.insert().values(
                resume_version_id=v, job_revision_id=rev, config_hash="d", score=101
            ),
        ]:
            with pytest.raises(IntegrityError), engine.begin() as c:
                c.execute(invalid)
        with engine.begin() as c:
            c.execute(version.delete())
            assert (
                c.execute(select(application.c.resume_version_id)).scalar_one() is None
            )
            assert c.execute(select(match_run)).first() is None
    finally:
        engine.dispose()
