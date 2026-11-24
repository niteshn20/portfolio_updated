"""
Unit tests for the Test Database Isolation & Safety Guard module.
Confirms fail-closed behavior against production URLs, cloud databases,
identical URLs, and unsafe naming.
"""

import pytest
from tests.safety import validate_test_database_safety, TestDatabaseSafetyError


def test_safety_rejects_production_environment(monkeypatch):
    """Refuses test execution if ENVIRONMENT is production."""
    with pytest.raises(TestDatabaseSafetyError, match="ENVIRONMENT is set to 'production'"):
        validate_test_database_safety(
            test_url="postgresql+psycopg://postgres:password@localhost:5432/portfolio_test",
            app_url="postgresql+psycopg://postgres:password@localhost:5432/portfolio",
            is_production=True,
        )

    monkeypatch.setenv("ENVIRONMENT", "production")
    with pytest.raises(TestDatabaseSafetyError, match="ENVIRONMENT is set to 'production'"):
        validate_test_database_safety(
            test_url="postgresql+psycopg://postgres:password@localhost:5432/portfolio_test",
            app_url="postgresql+psycopg://postgres:password@localhost:5432/portfolio",
            is_production=False,
        )


def test_safety_rejects_missing_or_empty_url():
    """Refuses test execution if TEST_DATABASE_URL is not configured."""
    with pytest.raises(TestDatabaseSafetyError, match="No dedicated test database URL configured"):
        validate_test_database_safety(test_url=None)

    with pytest.raises(TestDatabaseSafetyError, match="No dedicated test database URL configured"):
        validate_test_database_safety(test_url="   ")


def test_safety_rejects_cloud_database_hosts():
    """Refuses test execution if TEST_DATABASE_URL points to any known cloud provider."""
    cloud_urls = [
        "postgresql://user:pass@dpg-abc1234567.oregon-postgres.render.com/portfolio_test",
        "postgresql://user:pass@aws-0-us-east-1.pooler.supabase.com/portfolio_test",
        "postgresql://user:pass@ep-cool-fog-12345.us-east-2.aws.neon.tech/portfolio_test",
        "postgresql://user:pass@mydb.c1234567.us-east-1.rds.amazonaws.com/portfolio_test",
    ]
    for url in cloud_urls:
        with pytest.raises(TestDatabaseSafetyError, match="matches known cloud production provider"):
            validate_test_database_safety(test_url=url, app_url="postgresql://localhost:5432/portfolio")


def test_safety_rejects_identical_to_app_database():
    """Refuses test execution if TEST_DATABASE_URL is identical to DATABASE_URL."""
    same_url = "postgresql+psycopg://postgres:password@localhost:5432/portfolio_test"
    with pytest.raises(TestDatabaseSafetyError, match="identical to DATABASE_URL"):
        validate_test_database_safety(test_url=same_url, app_url=same_url)


def test_safety_rejects_production_database_name():
    """Refuses test execution if database name is the production or system database."""
    with pytest.raises(TestDatabaseSafetyError, match="production or default system database name"):
        validate_test_database_safety(
            test_url="postgresql://postgres:password@localhost:5432/portfolio",
            app_url="postgresql://postgres:password@localhost:5432/other_dev",
        )

    with pytest.raises(TestDatabaseSafetyError, match="production or default system database name"):
        validate_test_database_safety(
            test_url="postgresql://postgres:password@localhost:5432/postgres",
            app_url=None,
        )

    with pytest.raises(TestDatabaseSafetyError, match="matches application database name"):
        validate_test_database_safety(
            test_url="postgresql://test_user:password@localhost:5432/custom_app_db_test",
            app_url="postgresql://app_user:password@localhost:5432/custom_app_db_test",
        )


def test_safety_rejects_non_test_naming_convention():
    """Refuses test execution if database name does not follow test naming conventions."""
    unsafe_names = [
        "postgresql://postgres:password@localhost:5432/my_data",
        "postgresql://postgres:password@localhost:5432/company_db",
        "postgresql://postgres:password@localhost:5432/prod_copy",
    ]
    for url in unsafe_names:
        with pytest.raises(TestDatabaseSafetyError, match="does not follow test naming conventions"):
            validate_test_database_safety(test_url=url, app_url="postgresql://localhost:5432/portfolio")


def test_safety_accepts_valid_isolated_test_database():
    """Confirms that a valid, isolated local test database is safely accepted."""
    valid_urls = [
        "postgresql+psycopg://postgres:password@localhost:5432/portfolio_test",
        "postgresql://postgres:password@127.0.0.1:5432/portfolio_test",
        "postgresql+psycopg://postgres:password@localhost:5432/test_portfolio",
        "postgresql+psycopg://postgres:password@localhost:5432/portfolio_testing",
    ]
    for url in valid_urls:
        # Should not raise any exception
        validate_test_database_safety(
            test_url=url,
            app_url="postgresql+psycopg://postgres:password@localhost:5432/portfolio",
            is_production=False,
        )
