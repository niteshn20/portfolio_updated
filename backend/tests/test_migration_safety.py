"""
Unit and integration safety tests for Alembic migration mode resolution and database guards.
Verifies fail-closed protections across test, development, and production migration paths.
All tests use mocked URLs and contexts; zero real cloud connections are made.
"""

import os
import pytest

from app.db.safety import (
    resolve_migration_url,
    validate_production_database_safety,
    validate_development_database_safety,
    sanitize_db_url,
    sanitize_error_message,
    ProductionDatabaseSafetyError,
    DevelopmentDatabaseSafetyError,
    MigrationSafetyError,
)
from tests.safety import TestDatabaseSafetyError


# ---------------------------------------------------------------------------
# 1. Test Mode Validation (-x db_url=...)
# ---------------------------------------------------------------------------

def test_migration_test_mode_with_valid_loopback_url():
    """Test mode accepts valid loopback test database."""
    url = resolve_migration_url(x_args={"db_url": "postgresql://postgres:pass@localhost:5432/portfolio_test"})
    assert "portfolio_test" in url
    assert url.startswith("postgresql+psycopg://")


def test_migration_test_mode_rejects_development_database():
    """Test mode rejects targeting the local development database."""
    with pytest.raises(TestDatabaseSafetyError, match="matches application database name|production or default system database name"):
        resolve_migration_url(x_args={"db_url": "postgresql://postgres:pass@localhost:5432/portfolio"})


def test_migration_test_mode_rejects_cloud_url():
    """Test mode strictly rejects cloud database hosts."""
    cloud_url = "postgresql://user:secret@dpg-abc12345.oregon-postgres.render.com/portfolio_test"
    with pytest.raises(TestDatabaseSafetyError, match="matches known cloud production provider"):
        resolve_migration_url(x_args={"db_url": cloud_url})


def test_migration_test_mode_rejects_when_production_mode_active(monkeypatch):
    """Test mode refuses execution if ENVIRONMENT is production."""
    monkeypatch.setenv("ENVIRONMENT", "production")
    test_url = "postgresql://postgres:pass@127.0.0.1:5432/portfolio_test"
    with pytest.raises(TestDatabaseSafetyError, match="ENVIRONMENT is set to 'production'"):
        resolve_migration_url(x_args={"db_url": test_url})


# ---------------------------------------------------------------------------
# 2. Production Mode Validation (-x env=production)
# ---------------------------------------------------------------------------

def test_migration_prod_mode_rejects_missing_process_env(monkeypatch):
    """Production mode rejects execution if DATABASE_URL is not set in os.environ."""
    monkeypatch.delenv("DATABASE_URL", raising=False)
    with pytest.raises(ProductionDatabaseSafetyError, match="DATABASE_URL is not set or empty"):
        resolve_migration_url(x_args={"env": "production"})


def test_migration_prod_mode_rejects_empty_process_env(monkeypatch):
    """Production mode rejects execution if DATABASE_URL is an empty string."""
    monkeypatch.setenv("DATABASE_URL", "   ")
    with pytest.raises(ProductionDatabaseSafetyError, match="DATABASE_URL is not set or empty"):
        resolve_migration_url(x_args={"env": "production"})


def test_migration_prod_mode_rejects_local_loopback(monkeypatch):
    """Production mode rejects localhost and 127.0.0.1 targets."""
    loopbacks = [
        "postgresql://user:pass@localhost:5432/portfolio_prod?sslmode=require",
        "postgresql://user:pass@127.0.0.1:5432/portfolio_prod?sslmode=require",
        "postgresql://user:pass@[::1]:5432/portfolio_prod?sslmode=require",
    ]
    for url in loopbacks:
        monkeypatch.setenv("DATABASE_URL", url)
        with pytest.raises(ProductionDatabaseSafetyError, match="local loopback address"):
            resolve_migration_url(x_args={"env": "production"})


def test_migration_prod_mode_rejects_portfolio_dev_database(monkeypatch):
    """Production mode rejects the development database name 'portfolio'."""
    url = "postgresql://user:pass@dpg-abc12345.oregon-postgres.render.com:5432/portfolio?sslmode=require"
    monkeypatch.setenv("DATABASE_URL", url)
    with pytest.raises(ProductionDatabaseSafetyError, match="reserved for local development"):
        resolve_migration_url(x_args={"env": "production"})


def test_migration_prod_mode_rejects_portfolio_test_database(monkeypatch):
    """Production mode rejects any database containing 'test'."""
    url = "postgresql://user:pass@dpg-abc12345.oregon-postgres.render.com:5432/portfolio_test?sslmode=require"
    monkeypatch.setenv("DATABASE_URL", url)
    with pytest.raises(ProductionDatabaseSafetyError, match="contains 'test'"):
        resolve_migration_url(x_args={"env": "production"})


def test_migration_prod_mode_rejects_unapproved_host(monkeypatch):
    """Production mode rejects arbitrary or unapproved cloud hosts."""
    url = "postgresql://user:pass@unapproved-host.amazonaws.com:5432/portfolio_prod?sslmode=require"
    monkeypatch.setenv("DATABASE_URL", url)
    with pytest.raises(ProductionDatabaseSafetyError, match="does not belong to an approved production host"):
        resolve_migration_url(x_args={"env": "production"})


def test_migration_prod_mode_accepts_approved_external_host_with_ssl(monkeypatch):
    """Production mode accepts approved external host with sslmode=require."""
    url = "postgresql://user:pass@dpg-abc12345.oregon-postgres.render.com:5432/portfolio_prod?sslmode=require"
    monkeypatch.setenv("DATABASE_URL", url)
    resolved = resolve_migration_url(x_args={"env": "production"})
    assert resolved.startswith("postgresql+psycopg://")
    assert "dpg-abc12345.oregon-postgres.render.com" in resolved
    assert "sslmode=require" in resolved


def test_migration_prod_mode_rejects_external_host_missing_ssl(monkeypatch):
    """Production mode rejects external host if sslmode=require is missing."""
    url = "postgresql://user:pass@dpg-abc12345.oregon-postgres.render.com:5432/portfolio_prod"
    monkeypatch.setenv("DATABASE_URL", url)
    with pytest.raises(ProductionDatabaseSafetyError, match="requires sslmode=require"):
        resolve_migration_url(x_args={"env": "production"})


def test_migration_prod_mode_accepts_approved_internal_host(monkeypatch):
    """Production mode accepts Render internal private host without mandatory sslmode."""
    url = "postgresql://user:pass@dpg-abc12345.internal:5432/portfolio_prod"
    monkeypatch.setenv("DATABASE_URL", url)
    resolved = resolve_migration_url(x_args={"env": "production"})
    assert resolved.startswith("postgresql+psycopg://")
    assert "dpg-abc12345.internal" in resolved


# ---------------------------------------------------------------------------
# 3. Development Mode & Argument Conflicts
# ---------------------------------------------------------------------------

def test_migration_dev_mode_accepts_local_database(monkeypatch):
    """Development mode accepts local development database."""
    monkeypatch.setenv("DATABASE_URL", "postgresql://postgres:pass@localhost:5432/portfolio")
    resolved = resolve_migration_url(x_args={"env": "development"})
    assert "portfolio" in resolved
    assert "localhost" in resolved


def test_migration_dev_mode_rejects_cloud_host(monkeypatch):
    """Development mode rejects cloud database targets."""
    monkeypatch.setenv("DATABASE_URL", "postgresql://user:pass@dpg-abc12345.internal:5432/portfolio_prod")
    with pytest.raises(DevelopmentDatabaseSafetyError, match="not a local loopback address"):
        resolve_migration_url(x_args={"env": "development"})


def test_migration_dev_mode_rejects_test_database(monkeypatch):
    """Development mode rejects the test database."""
    monkeypatch.setenv("DATABASE_URL", "postgresql://postgres:pass@localhost:5432/portfolio_test")
    with pytest.raises(DevelopmentDatabaseSafetyError, match="is a test database"):
        resolve_migration_url(x_args={"env": "development"})


def test_migration_rejects_missing_mode():
    """Fails closed if no migration mode or target is supplied."""
    with pytest.raises(MigrationSafetyError, match="Explicit migration mode required"):
        resolve_migration_url(x_args={})


def test_migration_rejects_unknown_mode():
    """Fails closed if an unknown migration mode is provided."""
    with pytest.raises(MigrationSafetyError, match="Unknown migration mode 'staging'"):
        resolve_migration_url(x_args={"env": "staging"})


def test_migration_rejects_conflicting_arguments():
    """Fails closed if -x db_url and -x env are provided together."""
    with pytest.raises(MigrationSafetyError, match="Conflicting migration arguments"):
        resolve_migration_url(x_args={"db_url": "postgresql://localhost/portfolio_test", "env": "production"})


# ---------------------------------------------------------------------------
# 4. Credential Sanitization
# ---------------------------------------------------------------------------

def test_sanitize_db_url_masks_password():
    """Verifies that passwords are completely masked in sanitized URLs."""
    raw = "postgresql+psycopg://portfolio_user:SuperSecretPassword123@dpg-abc.render.com:5432/portfolio_prod?sslmode=require"
    sanitized = sanitize_db_url(raw)
    assert "SuperSecretPassword123" not in sanitized
    assert "portfolio_user:***@dpg-abc.render.com" in sanitized


def test_sanitize_error_message_masks_password():
    """Verifies that raw passwords appearing in error strings are masked."""
    raw_url = "postgresql://admin:TopSecretPass@dpg-abc.render.com:5432/prod"
    raw_msg = "connection to server at dpg-abc.render.com, port 5432 failed: password authentication failed for user 'admin' with password TopSecretPass"
    sanitized = sanitize_error_message(raw_msg, raw_url)
    assert "TopSecretPass" not in sanitized
    assert "***" in sanitized


# ---------------------------------------------------------------------------
# 5. Production Hostname Acceptance & Rejection Matrices (Phase 2A.5 Hardening)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("valid_external_host", [
    "dpg-c371234567-a.oregon-postgres.render.com",
    "dpg-abc12345.frankfurt-postgres.render.com",
    "dpg-c1234567-a.render.com",
    "dpg-xyz98765.render.com",
    "dpg-db123-prod.singapore-postgres.render.com",
])
def test_migration_prod_mode_accepts_verified_external_render_hosts(monkeypatch, valid_external_host):
    """Production mode accepts verified external Render PostgreSQL hosts when sslmode=require is present."""
    url = f"postgresql://user:pass@{valid_external_host}:5432/portfolio_prod?sslmode=require"
    monkeypatch.setenv("DATABASE_URL", url)
    resolved = resolve_migration_url(x_args={"env": "production"})
    assert valid_external_host in resolved
    assert "sslmode=require" in resolved
    assert resolved.startswith("postgresql+psycopg://")


@pytest.mark.parametrize("valid_internal_host", [
    "dpg-c1234567-a.internal",
    "dpg-c1234567-a.render.internal",
    "dpg-c1234567-a",
    "dpg-xyz98765",
])
def test_migration_prod_mode_accepts_verified_internal_render_hosts(monkeypatch, valid_internal_host):
    """Production mode accepts verified internal Render PostgreSQL hosts without requiring sslmode."""
    url = f"postgresql://user:pass@{valid_internal_host}:5432/portfolio_prod"
    monkeypatch.setenv("DATABASE_URL", url)
    resolved = resolve_migration_url(x_args={"env": "production"})
    assert valid_internal_host in resolved
    assert resolved.startswith("postgresql+psycopg://")


@pytest.mark.parametrize("invalid_host, expected_match", [
    ("some-random.internal", "does not belong to an approved production host|verified Render PostgreSQL endpoint"),
    ("corporate.internal", "does not belong to an approved production host|verified Render PostgreSQL endpoint"),
    ("example.onrender.com", "Render Web Service domain, not a PostgreSQL endpoint"),
    ("dpg-abc12345.onrender.com", "Render Web Service domain, not a PostgreSQL endpoint"),
    ("fake-render.com", "does not belong to an approved production host|verified Render PostgreSQL endpoint"),
    ("render.com", "does not belong to an approved production host|verified Render PostgreSQL endpoint"),
    ("invalid-id.oregon-postgres.render.com", "does not belong to an approved production host|verified Render PostgreSQL endpoint"),
    ("missing-dpg.render.com", "does not belong to an approved production host|verified Render PostgreSQL endpoint"),
    ("dpg-abc.rds.amazonaws.com", "does not belong to an approved production host|verified Render PostgreSQL endpoint"),
    ("unapproved-host.amazonaws.com", "does not belong to an approved production host|verified Render PostgreSQL endpoint"),
])
def test_migration_prod_mode_rejects_unverified_hostnames(monkeypatch, invalid_host, expected_match):
    """Production mode strictly rejects arbitrary .internal hosts, web services, lookalikes, and invalid dpg IDs."""
    url = f"postgresql://user:pass@{invalid_host}:5432/portfolio_prod?sslmode=require"
    monkeypatch.setenv("DATABASE_URL", url)
    with pytest.raises(ProductionDatabaseSafetyError, match=expected_match):
        resolve_migration_url(x_args={"env": "production"})


# ---------------------------------------------------------------------------
# 6. Comprehensive Credential Sanitization Tests (Phase 2A.5 Hardening)
# ---------------------------------------------------------------------------

def test_sanitize_db_url_with_percent_encoded_credentials():
    """Verifies that URLs with percent-encoded special characters (%40, %3A, %2F, %25, %23) are sanitized."""
    raw = "postgresql+psycopg://app_user:p%40ss%3Aword%2Fslash%23123%25@dpg-c123-a.render.com:5432/prod?sslmode=require"
    sanitized = sanitize_db_url(raw)
    assert "p%40ss" not in sanitized
    assert "p@ss" not in sanitized
    assert "%23123" not in sanitized
    assert "app_user:***@dpg-c123-a.render.com:5432/prod?sslmode=require" in sanitized


def test_sanitize_db_url_handles_short_passwords():
    """Verifies that 1-character and 2-character passwords in URLs are completely masked."""
    # 1-character password
    raw1 = "postgresql://admin:x@dpg-c123.render.com:5432/prod"
    sanitized1 = sanitize_db_url(raw1)
    assert ":***@" in sanitized1
    assert ":x@" not in sanitized1

    # 2-character password
    raw2 = "postgresql://admin:42@dpg-c123.render.com:5432/prod"
    sanitized2 = sanitize_db_url(raw2)
    assert ":***@" in sanitized2
    assert ":42@" not in sanitized2


def test_sanitize_db_url_handles_no_password_and_no_userinfo():
    """Verifies URLs without passwords or userinfo are preserved without corruption or leakage."""
    # Username only, no password
    raw_user_only = "postgresql://admin@dpg-c123.render.com:5432/prod"
    assert sanitize_db_url(raw_user_only) == "postgresql://admin@dpg-c123.render.com:5432/prod"

    # Host only, no userinfo
    raw_no_user = "postgresql://dpg-c123.render.com:5432/prod"
    assert sanitize_db_url(raw_no_user) == "postgresql://dpg-c123.render.com:5432/prod"

    # Empty and invalid URLs
    assert sanitize_db_url("") == "<empty-url>"
    assert sanitize_db_url(None) == "<empty-url>"
    assert sanitize_db_url("not-a-valid-url") == "<invalid-url>"


def test_sanitize_error_message_handles_both_encoded_and_decoded():
    """Verifies that error messages mask both percent-encoded and unquoted passwords and embedded URLs."""
    raw_url = "postgresql+psycopg://app_user:p%40ss%3Aword%23123@dpg-c123-a.render.com:5432/prod"

    # Traceback 1: Contains raw connection URL with encoded password
    tb1 = "sqlalchemy.exc.OperationalError: connection to postgresql+psycopg://app_user:p%40ss%3Aword%23123@dpg-c123-a.render.com:5432/prod failed"
    sanitized1 = sanitize_error_message(tb1, raw_url)
    assert "p%40ss%3Aword%23123" not in sanitized1
    assert "p@ss:word#123" not in sanitized1
    assert "app_user:***@dpg-c123-a.render.com:5432/prod" in sanitized1

    # Traceback 2: Contains decoded password in postgres driver message
    tb2 = "psycopg.OperationalError: password authentication failed for user app_user with password p@ss:word#123"
    sanitized2 = sanitize_error_message(tb2, raw_url)
    assert "p@ss:word#123" not in sanitized2
    assert "password ***" in sanitized2


def test_sanitize_error_message_handles_short_passwords_without_corrupting_text():
    """Verifies that 1-char and 2-char passwords do not corrupt surrounding English words."""
    raw_url = "postgresql://admin:a@dpg-c123.render.com:5432/prod"
    msg = "connection to database failed: password authentication failed for user admin with password a (server at port 5432)"
    sanitized = sanitize_error_message(msg, raw_url)

    # Password 'a' in context must be masked
    assert "with password ***" in sanitized
    # Words containing 'a' like 'database', 'failed', 'authentication' must NOT be corrupted
    assert "database" in sanitized
    assert "failed" in sanitized
    assert "authentication" in sanitized


def test_sanitize_error_message_handles_multiple_embedded_and_quoted_urls():
    """Verifies that multiple embedded URLs and quoted connection strings are all masked."""
    msg = (
        "sqlalchemy.exc.DBAPIError: (psycopg.OperationalError) "
        "connection to 'postgresql://user1:SecretPass1@dpg-c1.render.com:5432/db1' failed, "
        "retrying with \"postgresql+psycopg://user2:SecretPass2@dpg-c2.render.com:5432/db2\""
    )
    sanitized = sanitize_error_message(msg)
    assert "SecretPass1" not in sanitized
    assert "SecretPass2" not in sanitized
    assert "user1:***@dpg-c1.render.com:5432/db1" in sanitized
    assert "user2:***@dpg-c2.render.com:5432/db2" in sanitized


def test_sanitize_error_message_failsafe_on_unexpected_input():
    """Verifies that error sanitization fails safely without raising exceptions or leaking secrets."""
    # None or empty
    assert sanitize_error_message("") == ""
    assert sanitize_error_message(None) == ""

    # Arbitrary object or broken structure
    broken_url = "postgresql://:invalid@"
    sanitized = sanitize_error_message("arbitrary text", broken_url)
    assert isinstance(sanitized, str)


# ---------------------------------------------------------------------------
# 7. Remediation Tests (Phase 2A.6-R: SEC-01, SEC-02, SEC-04)
# ---------------------------------------------------------------------------

def test_sanitize_error_message_production_mode_suppresses_raw_sql_and_schema():
    """SEC-01: Verifies production error handling suppresses raw SQL, table/column details, and driver messages."""
    raw_exc = (
        '(psycopg.errors.UndefinedTable) relation "secret_financial_data" does not exist\n'
        '[SQL: SELECT account_balance, ssn FROM secret_financial_data WHERE user_id = 42]\n'
        '(Background on this error at: https://sqlalche.me/e/20/f405)'
    )
    raw_url = "postgresql+psycopg://app_user:SuperSecretPass123@dpg-c123.render.com:5432/portfolio_prod?sslmode=require"
    sanitized = sanitize_error_message(raw_exc, raw_url, is_production=True)

    # Predefined generic message must be used
    assert sanitized == "Production database migration failed. Check secure server-side diagnostics."

    # Raw SQL, schema, driver diagnostics, and credentials must NEVER appear
    assert "SELECT" not in sanitized
    assert "account_balance" not in sanitized
    assert "ssn" not in sanitized
    assert "secret_financial_data" not in sanitized
    assert "WHERE" not in sanitized
    assert "psycopg" not in sanitized
    assert "SuperSecretPass123" not in sanitized
    assert "app_user" not in sanitized


def test_sanitize_error_message_production_mode_with_valid_sqlstate():
    """SEC-01: Verifies production error handling surfaces only validated SQLSTATE code when present."""
    raw_exc = (
        '(psycopg.errors.InsufficientPrivilege) permission denied for table inquiries\n'
        '[SQLSTATE 42501] [SQL: SELECT * FROM inquiries]'
    )
    sanitized = sanitize_error_message(raw_exc, is_production=True)
    assert sanitized == "Production database migration failed [SQLSTATE: 42501]. Check secure server-side diagnostics."
    assert "inquiries" not in sanitized
    assert "SELECT" not in sanitized


def test_sqlstate_extraction_rejects_sql_keywords():
    """SEC-01: Verifies SQLSTATE extraction ignores ordinary SQL keywords (WHERE, SELECT, TABLE, ORDER, GROUP)."""
    from app.db.safety import extract_sqlstate

    # Valid SQLSTATE codes
    assert extract_sqlstate("database error [SQLSTATE 28P01]") == "28P01"
    assert extract_sqlstate("syntax error [SQLSTATE: 42601]") == "42601"
    assert extract_sqlstate("connection failed pgcode='08001'") == "08001"

    # Ordinary SQL keywords must NEVER be extracted as SQLSTATE
    sql_query = "SELECT col FROM tab WHERE val = 1 ORDER BY id GROUP BY cat"
    assert extract_sqlstate(sql_query) is None
    assert extract_sqlstate("SQLSTATE WHERE") is None
    assert extract_sqlstate("SQLSTATE SELECT") is None
    assert extract_sqlstate("SQLSTATE TABLE") is None
    assert extract_sqlstate("SQLSTATE ORDER") is None
    assert extract_sqlstate("SQLSTATE GROUP") is None


def test_development_error_message_preserves_useful_diagnostics():
    """SEC-01: Verifies development mode preserves useful diagnostics while sanitizing credentials."""
    raw_exc = (
        'psycopg.OperationalError: password authentication failed for user "app_dev" with password "SecretDevPass" '
        '[SQLSTATE 28P01] while connecting to postgresql://app_dev:SecretDevPass@localhost:5432/portfolio'
    )
    sanitized = sanitize_error_message(raw_exc, "postgresql://app_dev:SecretDevPass@localhost:5432/portfolio", is_production=False)

    # Password must be masked
    assert "SecretDevPass" not in sanitized
    # Diagnostics must be preserved for debugging
    assert "password authentication failed" in sanitized
    assert "app_dev:***@localhost:5432/portfolio" in sanitized
    assert "[SQLSTATE 28P01]" in sanitized


@pytest.mark.parametrize("dev_or_system_db", [
    "portfolio",
    "portfolio_dev",
    "portfolio-dev",
    "portfolio_test",
    "portfolio-test",
    "postgres",
    "template0",
    "template1",
    "local_dev",
    "staging_test",
])
def test_production_database_name_validation_rejects_dev_and_system_names(monkeypatch, dev_or_system_db):
    """SEC-02: Verifies production database validator strictly rejects portfolio_dev, test, and system database names."""
    url = f"postgresql://user:pass@dpg-c123.render.com:5432/{dev_or_system_db}?sslmode=require"
    monkeypatch.setenv("DATABASE_URL", url)
    with pytest.raises(ProductionDatabaseSafetyError, match="reserved for local development|contains 'test'|reserved development or system database|contains development/test indicators"):
        resolve_migration_url(x_args={"env": "production"})


@pytest.mark.parametrize("valid_prod_db", [
    "portfolio_prod",
    "portfolio-prod",
    "portfolio_production",
    "nitesh_portfolio_prod",
])
def test_production_database_name_validation_accepts_valid_production_names(monkeypatch, valid_prod_db):
    """SEC-02: Verifies production database validator accepts legitimate production database names."""
    url = f"postgresql://user:pass@dpg-c123.render.com:5432/{valid_prod_db}?sslmode=require"
    monkeypatch.setenv("DATABASE_URL", url)
    resolved = resolve_migration_url(x_args={"env": "production"})
    assert valid_prod_db in resolved


def test_sanitize_db_url_masks_sensitive_query_parameters():
    """SEC-04: Verifies sanitize_db_url masks sensitive query parameters while preserving non-sensitive settings."""
    url = (
        "postgresql://user:secret@dpg-c123.render.com:5432/portfolio_prod"
        "?token=my_secret_token"
        "&api_key=sk-12345"
        "&password=query_pass"
        "&secret=secret_val"
        "&access_token=acc_tok"
        "&refresh_token=ref_tok"
        "&sslmode=require"
        "&application_name=portfolio"
        "&connect_timeout=10"
    )
    sanitized = sanitize_db_url(url)

    # Userinfo password must be masked
    assert "user:***@dpg-c123.render.com" in sanitized
    assert "secret@" not in sanitized

    # Sensitive query parameters must be masked
    assert "my_secret_token" not in sanitized
    assert "sk-12345" not in sanitized
    assert "query_pass" not in sanitized
    assert "secret_val" not in sanitized
    assert "acc_tok" not in sanitized
    assert "ref_tok" not in sanitized
    assert "token=***" in sanitized
    assert "api_key=***" in sanitized
    assert "password=***" in sanitized
    assert "secret=***" in sanitized
    assert "access_token=***" in sanitized
    assert "refresh_token=***" in sanitized

    # Non-sensitive query parameters must be preserved
    assert "sslmode=require" in sanitized
    assert "application_name=portfolio" in sanitized
    assert "connect_timeout=10" in sanitized
