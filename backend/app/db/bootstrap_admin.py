import argparse
import getpass
import os
import sys
from typing import Optional

from app.db.session import SessionLocal
from app.models.portfolio import AdminUser
from app.core.security import hash_password
from app.db.safety import (
    validate_production_database_safety,
    validate_development_database_safety,
    DatabaseSafetyError,
)


def prompt_password() -> str:
    """
    Prompts interactively for the admin password with confirmation using getpass.
    Ensures passwords are never exposed through command-line arguments, process listings,
    or shell history.
    """
    try:
        pw1 = getpass.getpass("Enter Admin Password: ")
        if not pw1 or not pw1.strip():
            print("[Bootstrap] ERROR: Password cannot be empty.")
            sys.exit(1)
        if len(pw1) < 8:
            print("[Bootstrap] ERROR: Password must be at least 8 characters long.")
            sys.exit(1)
        pw2 = getpass.getpass("Confirm Admin Password: ")
        if pw1 != pw2:
            print("[Bootstrap] ERROR: Passwords do not match.")
            sys.exit(1)
        return pw1
    except (EOFError, KeyboardInterrupt):
        print("\n[Bootstrap] ERROR: Password input cancelled or non-interactive stdin.")
        sys.exit(1)


def bootstrap_admin(
    username: str,
    password: str,
    force_reset: bool = False,
    env_mode: Optional[str] = None,
) -> None:
    """
    Creates or updates an administrator account with an Argon2id password hash.
    Enforces target database safety checks before establishing a session.
    """
    # 1. Target database safety verification
    effective_env = (env_mode or os.environ.get("ENVIRONMENT", "development")).strip().lower()
    try:
        if effective_env in ("production", "prod"):
            target_url = os.environ.get("DATABASE_URL")
            validate_production_database_safety(target_url, is_process_env=True)
        else:
            from app.core.config import settings
            dev_url = (
                os.environ.get("DATABASE_URL")
                or settings.DATABASE_URL
                or "postgresql://postgres:password@localhost:5432/portfolio"
            )
            validate_development_database_safety(dev_url)
    except DatabaseSafetyError as exc:
        print(f"[Bootstrap] SAFETY ERROR: {exc}")
        sys.exit(1)

    # 2. Database session execution
    db = SessionLocal()
    try:
        user_count = db.query(AdminUser).count()
        existing = db.query(AdminUser).filter(AdminUser.username == username).first()

        if existing:
            if not force_reset:
                print(f"[Bootstrap] Admin '{username}' already exists. Use --force-reset to update password.")
                sys.exit(1)
            existing.password_hash = hash_password(password)
            existing.is_active = True
            db.commit()
            print(f"[Bootstrap] SUCCESS: Admin '{username}' password successfully updated.")
            return

        if user_count > 0 and not force_reset:
            print("[Bootstrap] Admin accounts already exist. Use --force-reset to add an additional account.")
            sys.exit(1)

        new_user = AdminUser(
            username=username,
            password_hash=hash_password(password),
            is_active=True,
        )
        db.add(new_user)
        db.commit()
        print(f"[Bootstrap] SUCCESS: Admin user '{username}' created with Argon2id hash.")
    finally:
        db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Bootstrap or reset portfolio admin account with secure interactive password input."
    )
    parser.add_argument("--username", required=True, help="Admin username")
    parser.add_argument("--force-reset", action="store_true", help="Force reset existing account password")
    parser.add_argument(
        "--env",
        choices=["development", "production"],
        default=None,
        help="Target environment mode for safety validation (defaults to ENVIRONMENT env var or development)",
    )

    args = parser.parse_args()
    raw_password = prompt_password()
    bootstrap_admin(args.username, raw_password, args.force_reset, args.env)
