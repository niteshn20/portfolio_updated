"""
Test Database Isolation & Safety Guard Module.

Enforces strict fail-closed safeguards to ensure that test execution:
1. Never runs in a production environment.
2. Never connects to a cloud production database.
3. Never connects to the main application / production database.
4. Only connects to an explicitly configured, isolated test database (e.g. portfolio_test).
"""

import os
from typing import Optional
from urllib.parse import urlparse

FORBIDDEN_CLOUD_HOSTS = (
    "render.com",
    "onrender.com",
    "amazonaws.com",
    "supabase.co",
    "supabase.in",
    "neon.tech",
    "rds.amazonaws.com",
    "cloudsql",
    "cockroachlabs.cloud",
    "azure.com",
    "clever-cloud.com",
    "elephantsql.com",
    "aivencloud.com",
    "koyeb.app",
    "railway.app",
    "fly.dev",
)


class TestDatabaseSafetyError(RuntimeError):
    """Raised when safety checks detect an unsafe or non-isolated database configuration for tests."""
    __test__ = False
    pass


def validate_test_database_safety(
    test_url: Optional[str],
    app_url: Optional[str] = None,
    is_production: bool = False,
) -> None:
    """
    Mandatory fail-closed safety guard for test database isolation.
    Rejects any configuration where tests could interact with production or non-test databases.

    Raises:
        TestDatabaseSafetyError: If any safety condition is violated.
    """
    # 1. Reject production environment
    env_str = os.environ.get("ENVIRONMENT", "").strip().lower()
    if is_production or env_str == "production":
        raise TestDatabaseSafetyError(
            "FATAL SAFETY VIOLATION: Test execution rejected because ENVIRONMENT is set to 'production'. "
            "Tests must NEVER run in a production environment."
        )

    # 2. Reject empty or unconfigured test URL
    if not test_url or not str(test_url).strip():
        raise TestDatabaseSafetyError(
            "FATAL SAFETY VIOLATION: No dedicated test database URL configured. "
            "Tests will not run against the default/application database. "
            "Please configure TEST_DATABASE_URL (e.g. 'postgresql+psycopg://postgres:password@localhost:5432/portfolio_test')."
        )

    cleaned_test_url = str(test_url).strip()

    # Normalize for urlparse if using psycopg driver prefix
    parseable_test = cleaned_test_url
    if parseable_test.startswith("postgresql+psycopg://"):
        parseable_test = parseable_test.replace("postgresql+psycopg://", "postgresql://", 1)

    try:
        parsed_test = urlparse(parseable_test)
    except Exception as exc:
        raise TestDatabaseSafetyError(f"FATAL SAFETY VIOLATION: Invalid TEST_DATABASE_URL format: {exc}")

    # 3. Reject cloud production database hosts
    host = (parsed_test.hostname or "").lower()
    for cloud_pattern in FORBIDDEN_CLOUD_HOSTS:
        if cloud_pattern in host:
            raise TestDatabaseSafetyError(
                f"FATAL SAFETY VIOLATION: Test database host '{host}' matches known cloud production provider '{cloud_pattern}'. "
                "Tests must NEVER run against a remote cloud database."
            )

    # 4. Reject missing database path
    db_name = parsed_test.path.lstrip("/").strip().lower()
    if not db_name:
        raise TestDatabaseSafetyError(
            "FATAL SAFETY VIOLATION: TEST_DATABASE_URL path does not specify a database name."
        )

    # 5. Reject if identical to application primary DATABASE_URL
    if app_url and str(app_url).strip():
        cleaned_app_url = str(app_url).strip()
        if cleaned_test_url == cleaned_app_url:
            raise TestDatabaseSafetyError(
                "FATAL SAFETY VIOLATION: TEST_DATABASE_URL is identical to DATABASE_URL. "
                "Tests must target an isolated database separate from development and production."
            )

        parseable_app = cleaned_app_url
        if parseable_app.startswith("postgresql+psycopg://"):
            parseable_app = parseable_app.replace("postgresql+psycopg://", "postgresql://", 1)

        try:
            parsed_app = urlparse(parseable_app)
            app_db_name = parsed_app.path.lstrip("/").strip().lower()
            if db_name == app_db_name:
                raise TestDatabaseSafetyError(
                    f"FATAL SAFETY VIOLATION: Test database name '{db_name}' matches application database name. "
                    "Tests must target an isolated database."
                )
        except TestDatabaseSafetyError:
            raise
        except Exception:
            pass

    # 6. Reject normal production or system database names
    if db_name in ("portfolio", "postgres", "production", "prod", "main"):
        raise TestDatabaseSafetyError(
            f"FATAL SAFETY VIOLATION: Database name '{db_name}' is a production or default system database name. "
            "Tests must target a database explicitly created for testing."
        )

    # 7. Require explicit test naming convention
    is_test_named = (
        db_name.endswith(("_test", "-test", "_testing", "-testing"))
        or db_name.startswith(("test_", "test-"))
        or "_test_" in db_name
    )
    if not is_test_named:
        raise TestDatabaseSafetyError(
            f"FATAL SAFETY VIOLATION: Test database name '{db_name}' does not follow test naming conventions. "
            "The database name must clearly denote a test database (e.g. 'portfolio_test')."
        )
