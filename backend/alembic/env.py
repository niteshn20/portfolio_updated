import os
import sys
from logging.config import fileConfig
from pathlib import Path

from sqlalchemy import engine_from_config, pool
from alembic import context

# Ensure backend directory is in sys.path
backend_dir = Path(__file__).resolve().parent.parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

from app.db.session import Base
from app.db.safety import (
    resolve_migration_url,
    sanitize_db_url,
    sanitize_error_message,
    DatabaseSafetyError,
)
import app.models  # Import all models to register metadata

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def get_migration_url() -> str:
    """
    Resolves the database URL for Alembic migrations with explicit, fail-closed safety checks.
    Delegates to app.db.safety.resolve_migration_url.
    """
    x_args = context.get_x_argument(as_dictionary=True)
    return resolve_migration_url(x_args=x_args)


def run_migrations_offline() -> None:
    url = get_migration_url()
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    migration_url = get_migration_url()
    configuration = config.get_section(config.config_ini_section) or {}
    configuration["sqlalchemy.url"] = migration_url

    connectable = engine_from_config(
        configuration,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    try:
        with connectable.connect() as connection:
            context.configure(
                connection=connection,
                target_metadata=target_metadata,
            )

            with context.begin_transaction():
                context.run_migrations()
    except Exception as exc:
        if isinstance(exc, DatabaseSafetyError):
            raise
        x_args = context.get_x_argument(as_dictionary=True) or {}
        env_mode = str(x_args.get("env", "")).strip().lower()
        is_prod = env_mode in ("production", "prod") or os.environ.get("ENVIRONMENT", "").strip().lower() == "production"

        if is_prod:
            # SEC-01: Production mode strictly suppresses raw str(exc), SQL text, and driver tracebacks
            safe_msg = sanitize_error_message(str(exc), migration_url, is_production=True)
            raise RuntimeError(safe_msg) from None
        else:
            # Development/test mode: Preserve useful diagnostics while sanitizing credentials
            safe_url = sanitize_db_url(migration_url)
            safe_msg = sanitize_error_message(str(exc), migration_url, is_production=False)
            raise RuntimeError(f"Alembic migration failed when connecting to {safe_url}: {safe_msg}") from None


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
