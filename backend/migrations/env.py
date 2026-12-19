from logging.config import fileConfig

from alembic import context

from app.database import engine
from app.models import Base

fileConfig(context.config.config_file_name, disable_existing_loggers=False)
if engine.url.database in {"booknest", "booknest_8a_test"}:
    raise RuntimeError("Use a separate 8B database")
options = dict(target_metadata=Base.metadata, compare_server_default=True)
if context.is_offline_mode():
    context.configure(url=engine.url, literal_binds=True, **options)
    with context.begin_transaction():
        context.run_migrations()
else:
    with engine.connect() as connection:
        context.configure(connection=connection, **options)
        with context.begin_transaction():
            context.run_migrations()
