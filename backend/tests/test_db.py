import pytest
from sqlalchemy import text
from app.db.session import SessionLocal
from app.models.portfolio import AdminUser, Project, Experience, Skill, Profile
from app.core.security import verify_password
from app.core.config import settings


@pytest.fixture
def db():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


def test_database_connection(db):
    result = db.execute(text("SELECT 1")).scalar()
    assert result == 1


def test_admin_user_argon2_authentication(db):
    admin = db.query(AdminUser).filter(AdminUser.username == settings.ADMIN_USERNAME).first()
    assert admin is not None
    assert admin.is_active is True
    # Verify Argon2id password hash
    assert verify_password(admin.password_hash, settings.ADMIN_PASSWORD) is True
    assert verify_password(admin.password_hash, "wrong_password") is False


def test_database_seeded_content(db):
    projects = db.query(Project).all()
    assert len(projects) >= 6

    experiences = db.query(Experience).all()
    assert len(experiences) >= 3

    skills = db.query(Skill).all()
    assert len(skills) >= 20

    profile = db.query(Profile).first()
    assert profile is not None
    assert profile.name == "Nitesh"
