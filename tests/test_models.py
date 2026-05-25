"""Tests for the User model with database persistence."""

import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.auth import get_user_by_email, hash_password, verify_password
from app.database import Base, engine
from app.models import Team, User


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


@pytest.fixture(scope="function")
async def sample_team(db_session):
    """Create a sample team for tests."""
    team = Team(name="Test Team")
    db_session.add(team)
    await db_session.commit()
    await db_session.refresh(team)
    return team


@pytest.fixture(scope="function")
async def sample_user(db_session, sample_team):
    """Create a sample user for tests."""
    user = User(
        email="test@example.com",
        hashed_password=hash_password("securepass123"),
        is_admin=False,
        team_id=sample_team.id,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


class TestUserModelStructure:
    """Test User model has correct column definitions."""

    def test_user_has_id_column(self):
        assert hasattr(User, "id")

    def test_user_has_email_column(self):
        assert hasattr(User, "email")

    def test_user_has_hashed_password_column(self):
        assert hasattr(User, "hashed_password")

    def test_user_has_is_admin_column(self):
        assert hasattr(User, "is_admin")

    def test_user_has_team_id_column(self):
        assert hasattr(User, "team_id")

    def test_user_has_created_at_column(self):
        assert hasattr(User, "created_at")

    def test_user_email_is_unique(self):
        email_column = User.__table__.c.email
        assert email_column.unique is True

    def test_user_has_relationships(self):
        assert hasattr(User, "team")
        assert hasattr(User, "tasks")


class TestUserCreation:
    """Test that User objects can be created and persisted."""

    @pytest.mark.asyncio
    async def test_create_user_in_database(self, db_session, sample_team):
        """A user can be created and persists to the database."""
        user = User(
            email="new@example.com",
            hashed_password=hash_password("password123"),
            is_admin=False,
            team_id=sample_team.id,
        )
        db_session.add(user)
        await db_session.commit()
        await db_session.refresh(user)

        assert user.id is not None
        assert user.email == "new@example.com"
        assert user.team_id == sample_team.id
        assert user.is_admin is False

    @pytest.mark.asyncio
    async def test_user_created_at_is_set(self, db_session, sample_team):
        """The created_at timestamp is automatically set on creation."""
        from datetime import datetime

        user = User(
            email="time@example.com",
            hashed_password=hash_password("timepass123"),
            is_admin=False,
            team_id=sample_team.id,
        )
        db_session.add(user)
        await db_session.commit()
        await db_session.refresh(user)

        assert user.created_at is not None
        assert isinstance(user.created_at, datetime)


class TestUserRetrieval:
    """Test that users can be retrieved from the database."""

    @pytest.mark.asyncio
    async def test_get_user_by_id(self, db_session, sample_user):
        """A user can be retrieved by primary key."""
        result = await db_session.execute(select(User).where(User.id == sample_user.id))
        found = result.scalar_one_or_none()
        assert found is not None
        assert found.id == sample_user.id
        assert found.email == sample_user.email

    @pytest.mark.asyncio
    async def test_get_user_by_email(self, sample_user):
        """The auth module can retrieve a user by email."""
        found = await get_user_by_email(sample_user.email)
        assert found is not None
        assert found.email == sample_user.email

    @pytest.mark.asyncio
    async def test_get_user_returns_none_for_missing(self):
        """get_user_by_email returns None for nonexistent email."""
        found = await get_user_by_email("nobody@example.com")
        assert found is None


class TestUserRelationships:
    """Test User model relationships."""

    @pytest.mark.asyncio
    async def test_user_team_relationship(self, db_session, sample_user, sample_team):
        """User.team relationship resolves to correct team."""
        loaded = await db_session.get(User, sample_user.id)
        assert loaded.team is not None
        assert loaded.team.id == sample_team.id


class TestPasswordHashing:
    """Test the password hashing utilities."""

    def test_hash_password_returns_string(self):
        hashed = hash_password("testpass123")
        assert isinstance(hashed, str)
        assert len(hashed) > 0

    @pytest.mark.asyncio
    async def test_verify_password_correct(self, sample_user):
        """verify_password returns True for the correct password."""
        assert verify_password("securepass123", sample_user.hashed_password) is True

    @pytest.mark.asyncio
    async def test_verify_password_incorrect(self, sample_user):
        """verify_password returns False for the wrong password."""
        assert verify_password("wrongpassword", sample_user.hashed_password) is False

    def test_different_passwords_produce_different_hashes(self):
        """Two hashes of the same password should be different (bcrypt salts)."""
        h1 = hash_password("samepass")
        h2 = hash_password("samepass")
        assert h1 != h2

    def test_hash_does_not_crash_on_long_password(self):
        """Hashing a long password should complete without errors."""
        long_pass = "a" * 1000
        hashed = hash_password(long_pass)
        assert len(hashed) > 0
