import argparse
import sys
from app.db.session import SessionLocal
from app.models.portfolio import AdminUser
from app.core.security import hash_password


def bootstrap_admin(username: str, password: str, force_reset: bool = False):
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
    parser = argparse.ArgumentParser(description="Bootstrap or reset portfolio admin account.")
    parser.add_argument("--username", required=True, help="Admin username")
    parser.add_argument("--password", required=True, help="Admin password (min 8 characters)")
    parser.add_argument("--force-reset", action="store_true", help="Force reset existing account password")

    args = parser.parse_args()
    if len(args.password) < 8:
        print("[Bootstrap] ERROR: Password must be at least 8 characters long.")
        sys.exit(1)

    bootstrap_admin(args.username, args.password, args.force_reset)
