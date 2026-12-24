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


def test_session_engine_pool_and_timeout_settings():
    from app.db.session import engine

    assert engine.pool._pre_ping is True
    assert engine.pool._recycle == 300
    assert engine.dialect.name == "postgresql"
    assert engine.dialect.driver == "psycopg"

    closure_vals = [c.cell_contents for c in (engine.pool._creator.__closure__ or ())]
    cparams = next((v for v in closure_vals if hasattr(v, "get") and "connect_timeout" in v), None)
    assert cparams is not None
    assert cparams["connect_timeout"] == 5


def test_database_url_normalization_and_production_fallback_rejection():
    from app.core.config import Settings
    from app.db.session import get_engine_url, normalize_database_url

    # Legacy postgres:// normalized cleanly without corrupting credentials, IPv6, pooler, or SSL params
    raw_pooler = "postgres://postgres.abcdefghijklmnopqrst:p%40ss@aws-0-ap-southeast-2.pooler.supabase.com:5432/postgres?sslmode=require&application_name=portfolio"
    assert normalize_database_url(raw_pooler) == (
        "postgresql+psycopg://postgres.abcdefghijklmnopqrst:p%40ss@aws-0-ap-southeast-2.pooler.supabase.com:5432/postgres?sslmode=require&application_name=portfolio"
    )
    raw_ipv6 = "postgres://user:pass@[::1]:5432/db?sslmode=disable"
    assert normalize_database_url(raw_ipv6) == "postgresql+psycopg://user:pass@[::1]:5432/db?sslmode=disable"

    # Development allows local fallback
    dev_settings = Settings(ENVIRONMENT="development", DATABASE_URL=None)
    assert get_engine_url(dev_settings) == "postgresql+psycopg://postgres:password@localhost:5432/portfolio"

    # Production rejects missing DATABASE_URL (no localhost fallback)
    prod_missing = Settings(ENVIRONMENT="production", DATABASE_URL=None)
    with pytest.raises(ValueError, match="DATABASE_URL is not configured in production"):
        get_engine_url(prod_missing)


@pytest.mark.anyio
async def test_startup_lifespan_rejects_unsafe_or_missing_production_database(monkeypatch):
    import secrets
    from app.core.config import Settings
    from app.db.safety import ProductionDatabaseSafetyError
    from app.main import create_app

    valid_secret = secrets.token_hex(32)
    storage_kwargs = dict(
        STORAGE_PROVIDER="supabase",
        STORAGE_ENDPOINT_URL="https://abcdefghijklmnopqrst.supabase.co/storage/v1/s3",
        STORAGE_ACCESS_KEY_ID="key",
        STORAGE_SECRET_ACCESS_KEY="secret",
        STORAGE_BUCKET_NAME="portfolio-media",
    )

    # 1. Missing DATABASE_URL fails closed in lifespan
    app_missing_db = create_app(
        Settings(ENVIRONMENT="production", SESSION_SECRET=valid_secret, DATABASE_URL=None, **storage_kwargs)
    )
    with pytest.raises(ProductionDatabaseSafetyError, match="DATABASE_URL is not set or empty"):
        async with app_missing_db.router.lifespan_context(app_missing_db):
            pass

    # 2. Localhost fallback fails closed in lifespan
    app_local_db = create_app(
        Settings(
            ENVIRONMENT="production",
            SESSION_SECRET=valid_secret,
            DATABASE_URL="postgresql://postgres:password@localhost:5432/portfolio",
            **storage_kwargs,
        )
    )
    with pytest.raises(ProductionDatabaseSafetyError, match="local loopback"):
        async with app_local_db.router.lifespan_context(app_local_db):
            pass

    # 3. Valid Render or Supabase config succeeds in lifespan without making live DB connections
    monkeypatch.setenv("SUPABASE_PROJECT_REF", "abcdefghijklmnopqrst")
    app_valid = create_app(
        Settings(
            ENVIRONMENT="production",
            SESSION_SECRET=valid_secret,
            DATABASE_URL="postgres://postgres.abcdefghijklmnopqrst:pw@aws-0-ap-southeast-2.pooler.supabase.com:5432/postgres?sslmode=require",
            **storage_kwargs,
        )
    )
    async with app_valid.router.lifespan_context(app_valid):
        pass
