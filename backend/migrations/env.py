from alembic import context

from rolematch.config import Settings
from rolematch.db import database
from rolematch.schema import metadata

engine = database(context.config.attributes.get("settings") or Settings.load())
try:
    with engine.connect() as connection:
        context.configure(
            connection=connection, target_metadata=metadata, render_as_batch=True
        )
        with context.begin_transaction():
            context.run_migrations()
finally:
    engine.dispose()
