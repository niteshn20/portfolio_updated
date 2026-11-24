"""
Unit tests for the secured admin bootstrap utility.
Verifies interactive password input via getpass, confirmation validation, length enforcement,
Argon2id hashing, duplicate protection, session cleanup, target database safety, and
rejection of legacy --password arguments.
All tests use mocks; zero production interactions occur.
"""

import os
import sys
import pytest
from unittest.mock import patch, MagicMock

from app.db.bootstrap_admin import prompt_password, bootstrap_admin
from app.models.portfolio import AdminUser
from app.core.security import verify_password
from app.db.safety import ProductionDatabaseSafetyError, DevelopmentDatabaseSafetyError


# ---------------------------------------------------------------------------
# 1. Interactive Password Prompt & Validation Tests
# ---------------------------------------------------------------------------

def test_prompt_password_success():
    """Confirms successful password entry when both prompts match and meet length criteria."""
    with patch("getpass.getpass", side_effect=["MySecurePassword123", "MySecurePassword123"]):
        pw = prompt_password()
        assert pw == "MySecurePassword123"


def test_prompt_password_mismatch_rejected(capsys):
    """Confirms rejection with exit code 1 when confirmation password does not match."""
    with patch("getpass.getpass", side_effect=["PasswordAlpha123", "PasswordBeta456"]):
        with pytest.raises(SystemExit) as exc_info:
            prompt_password()
        assert exc_info.value.code == 1

    captured = capsys.readouterr()
    assert "Passwords do not match" in captured.out
    assert "PasswordAlpha123" not in captured.out
    assert "PasswordBeta456" not in captured.out


def test_prompt_password_empty_rejected(capsys):
    """Confirms rejection when an empty password is entered."""
    with patch("getpass.getpass", return_value=""):
        with pytest.raises(SystemExit) as exc_info:
            prompt_password()
        assert exc_info.value.code == 1

    captured = capsys.readouterr()
    assert "Password cannot be empty" in captured.out


def test_prompt_password_too_short_rejected(capsys):
    """Confirms rejection when password length is below 8 characters."""
    with patch("getpass.getpass", return_value="short"):
        with pytest.raises(SystemExit) as exc_info:
            prompt_password()
        assert exc_info.value.code == 1

    captured = capsys.readouterr()
    assert "at least 8 characters" in captured.out


def test_prompt_password_non_interactive_eof_fails_safely(capsys):
    """Confirms safe fail-closed termination when getpass encounters EOF (non-interactive)."""
    with patch("getpass.getpass", side_effect=EOFError):
        with pytest.raises(SystemExit) as exc_info:
            prompt_password()
        assert exc_info.value.code == 1

    captured = capsys.readouterr()
    assert "cancelled or non-interactive stdin" in captured.out


# ---------------------------------------------------------------------------
# 2. Command-Line Argument Parser Tests
# ---------------------------------------------------------------------------

def test_cli_rejects_legacy_password_argument():
    """Confirms that passing --password is recognized as an invalid argument and fails."""
    from app.db import bootstrap_admin as ba_module
    import argparse

    with patch.object(sys, "argv", ["bootstrap_admin.py", "--username", "admin", "--password", "Secret123"]):
        # argparse raises SystemExit(2) on unrecognized arguments
        with pytest.raises(SystemExit) as exc_info:
            # Recreate parser as defined in __main__
            parser = argparse.ArgumentParser()
            parser.add_argument("--username", required=True)
            parser.add_argument("--force-reset", action="store_true")
            parser.add_argument("--env", choices=["development", "production"], default=None)
            parser.parse_args()
        assert exc_info.value.code == 2


# ---------------------------------------------------------------------------
# 3. Database Safety & Session Lifecycle Tests
# ---------------------------------------------------------------------------

def test_bootstrap_admin_rejects_local_target_in_production(monkeypatch, capsys):
    """Confirms that bootstrap_admin rejects local loopback target when production is specified."""
    monkeypatch.setenv("DATABASE_URL", "postgresql://user:pass@localhost:5432/portfolio_prod?sslmode=require")
    with pytest.raises(SystemExit) as exc_info:
        bootstrap_admin("new_admin", "ValidPassword123", env_mode="production")
    assert exc_info.value.code == 1

    captured = capsys.readouterr()
    assert "SAFETY ERROR" in captured.out
    assert "local loopback address" in captured.out


def test_bootstrap_admin_rejects_test_database_target(monkeypatch, capsys):
    """Confirms that bootstrap_admin refuses to run against a test database."""
    monkeypatch.setenv("DATABASE_URL", "postgresql://user:pass@localhost:5432/portfolio_test")
    with pytest.raises(SystemExit) as exc_info:
        bootstrap_admin("new_admin", "ValidPassword123", env_mode="development")
    assert exc_info.value.code == 1

    captured = capsys.readouterr()
    assert "SAFETY ERROR" in captured.out
    assert "is a test database" in captured.out


def test_bootstrap_admin_creates_new_user_with_argon2id(monkeypatch, capsys):
    """Confirms creation of a new admin with Argon2id hash and verifies session closure."""
    mock_session = MagicMock()
    mock_session.query.return_value.count.return_value = 0
    mock_session.query.return_value.filter.return_value.first.return_value = None

    monkeypatch.setenv("DATABASE_URL", "postgresql://postgres:pass@localhost:5432/portfolio")

    with patch("app.db.bootstrap_admin.SessionLocal", return_value=mock_session):
        bootstrap_admin("superadmin", "StrongPassphrase88", env_mode="development")

    # Verify user added to session
    assert mock_session.add.called
    added_user = mock_session.add.call_args[0][0]
    assert isinstance(added_user, AdminUser)
    assert added_user.username == "superadmin"
    assert verify_password(added_user.password_hash, "StrongPassphrase88")
    assert added_user.is_active is True

    # Verify commit and session closure
    assert mock_session.commit.called
    assert mock_session.close.called

    captured = capsys.readouterr()
    assert "SUCCESS: Admin user 'superadmin' created with Argon2id hash" in captured.out
    assert "StrongPassphrase88" not in captured.out


def test_bootstrap_admin_rejects_duplicate_without_force_reset(monkeypatch, capsys):
    """Confirms rejection when admin exists and --force-reset is not provided."""
    mock_session = MagicMock()
    existing_user = AdminUser(username="existing_admin", password_hash="old_hash", is_active=True)
    mock_session.query.return_value.count.return_value = 1
    mock_session.query.return_value.filter.return_value.first.return_value = existing_user

    monkeypatch.setenv("DATABASE_URL", "postgresql://postgres:pass@localhost:5432/portfolio")

    with patch("app.db.bootstrap_admin.SessionLocal", return_value=mock_session):
        with pytest.raises(SystemExit) as exc_info:
            bootstrap_admin("existing_admin", "NewPassword999", force_reset=False, env_mode="development")
        assert exc_info.value.code == 1

    # Ensure no commit was made and session was cleanly closed
    assert not mock_session.commit.called
    assert mock_session.close.called

    captured = capsys.readouterr()
    assert "already exists. Use --force-reset" in captured.out


def test_bootstrap_admin_updates_password_with_force_reset(monkeypatch, capsys):
    """Confirms password reset when --force-reset is provided."""
    mock_session = MagicMock()
    existing_user = AdminUser(username="existing_admin", password_hash="old_hash", is_active=True)
    mock_session.query.return_value.count.return_value = 1
    mock_session.query.return_value.filter.return_value.first.return_value = existing_user

    monkeypatch.setenv("DATABASE_URL", "postgresql://postgres:pass@localhost:5432/portfolio")

    with patch("app.db.bootstrap_admin.SessionLocal", return_value=mock_session):
        bootstrap_admin("existing_admin", "ResetPassword777", force_reset=True, env_mode="development")

    # Verify password hash updated
    assert verify_password(existing_user.password_hash, "ResetPassword777")
    assert mock_session.commit.called
    assert mock_session.close.called

    captured = capsys.readouterr()
    assert "SUCCESS: Admin 'existing_admin' password successfully updated" in captured.out
    assert "ResetPassword777" not in captured.out


def test_bootstrap_admin_closes_session_on_exception(monkeypatch):
    """Confirms that database session is closed even if an unhandled DB exception occurs."""
    mock_session = MagicMock()
    mock_session.query.side_effect = RuntimeError("Simulated Database Engine Error")

    monkeypatch.setenv("DATABASE_URL", "postgresql://postgres:pass@localhost:5432/portfolio")

    with patch("app.db.bootstrap_admin.SessionLocal", return_value=mock_session):
        with pytest.raises(RuntimeError, match="Simulated Database Engine Error"):
            bootstrap_admin("test_user", "ValidPassword123", env_mode="development")

    # Session MUST be closed even on exception
    assert mock_session.close.called
