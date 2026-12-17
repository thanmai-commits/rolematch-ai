from alembic.runtime.migration import MigrationContext
from alembic.script import ScriptDirectory
from sqlalchemy import inspect
from sqlalchemy.exc import SQLAlchemyError

from .db import migration_config
from .schema import metadata


def ready(engine):
    try:
        with engine.connect() as conn:
            current = MigrationContext.configure(conn).get_current_revision()
            return current == ScriptDirectory.from_config(
                migration_config()
            ).get_current_head() and metadata.tables.keys() <= set(
                inspect(conn).get_table_names()
            )
    except SQLAlchemyError:
        return False
