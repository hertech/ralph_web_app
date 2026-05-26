"""Tests for the admin bootstrap script."""

import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.auth import verify_password
from app.database import Base, engine
from app.models import User


@pytest.fixture(scope="function")
async def db_session():
    """Session scoped to test function using the app engine."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    async_session_local = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
    session = async_session_local()
    yield session
    await session.rollback()
    async with engine.begin() as conn:
        for table in reversed(Base.metadata.sorted_tables):
            await conn.execute(table.delete())
        await conn.commit()
    await session.close()


class TestBootstrapScript:
    """Test the bootstrap admin creation logic."""

    @pytest.mark.asyncio
    async def test_bootstrap_creates_default_team(self, db_session):
        """Bootstrap should create a default team named 'Default Team'."""
        from app.scripts.bootstrap import bootstrap

        result = await bootstrap()
        assert isinstance(result, dict)
        assert "team" in result
        assert result["team"]["name"] == "Default Team"
        assert result["team"]["id"] is not None

    @pytest.mark.asyncio
    async def test_bootstrap_creates_admin_user(self, db_session):
        """Bootstrap should create an admin user with is_admin=True."""
        from app.scripts.bootstrap import bootstrap

        result = await bootstrap()
        assert "admin" in result
        assert result["admin"]["is_admin"] is True
        assert result["admin"]["email"] is not None
        assert result["admin"]["id"] is not None

    @pytest.mark.asyncio
    async def test_bootstrap_admin_can_authenticate(self, db_session):
        """The created admin user should be able to authenticate."""
        from app.scripts.bootstrap import bootstrap

        plain_password = "bootstrap_test_password_123"

        # Call bootstrap with a known password; email may collide so use unique email
        import uuid

        unique_email = f"{uuid.uuid4().hex[:8]}@test.com"
        await bootstrap(email=unique_email, password=plain_password)

        # Find admin in DB by email
        db_result = await db_session.execute(
            select(User).where(User.email == unique_email)
        )
        admin = db_result.scalar_one_or_none()
        assert admin is not None
        assert admin.is_admin is True
        assert admin.email == unique_email
        # Verify password works
        assert verify_password(plain_password, admin.hashed_password) is True

    @pytest.mark.asyncio
    async def test_bootstrap_admin_assigned_to_default_team(self, db_session):
        """The admin user should be associated with the default team."""
        import app.scripts.bootstrap as bootstrap_mod
        from app.scripts.bootstrap import bootstrap

        original_password = bootstrap_mod.DEFAULT_PASSWORD
        bootstrap_mod.DEFAULT_PASSWORD = "testpass123"

        try:
            result = await bootstrap()
            assert result["admin"]["team_id"] == result["team"]["id"]
        finally:
            bootstrap_mod.DEFAULT_PASSWORD = original_password


class TestBootstrapFunctionReturns:
    """Test that bootstrap returns a dict with expected keys."""

    @pytest.mark.asyncio
    async def test_returns_dict(self, db_session):
        """bootstrap() should return a dictionary."""
        from app.scripts.bootstrap import bootstrap

        result = await bootstrap()
        assert isinstance(result, dict)
        assert "team" in result
        assert "admin" in result

    @pytest.mark.asyncio
    async def test_team_is_dict_with_required_keys(self, db_session):
        """The 'team' key should contain a dict with id and name."""
        from app.scripts.bootstrap import bootstrap

        result = await bootstrap()
        assert isinstance(result["team"], dict)
        assert "id" in result["team"]
        assert "name" in result["team"]

    @pytest.mark.asyncio
    async def test_admin_is_dict_with_required_keys(self, db_session):
        """The 'admin' key should contain a dict with id, email, is_admin."""
        from app.scripts.bootstrap import bootstrap

        result = await bootstrap()
        assert isinstance(result["admin"], dict)
        assert "id" in result["admin"]
        assert "email" in result["admin"]
        assert "is_admin" in result["admin"]


class TestBootstrapIdempotency:
    """Test that running bootstrap multiple times is safe."""

    @pytest.mark.asyncio
    async def test_running_bootstrap_twice_does_not_crash(self, db_session):
        """Running bootstrap twice should not raise an error."""
        from app.scripts.bootstrap import bootstrap

        await bootstrap()
        await bootstrap()  # Should not raise
