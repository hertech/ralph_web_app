"""Tests for the User and Team models with database persistence."""

from datetime import datetime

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


# ── Team model tests ───────────────────────────────────────────

class TestTeamModelStructure:
    """Test Team model has correct column definitions."""

    def test_team_has_id_column(self):
        assert hasattr(Team, "id")

    def test_team_has_name_column(self):
        assert hasattr(Team, "name")

    def test_team_has_created_at_column(self):
        assert hasattr(Team, "created_at")

    def test_team_has_users_relationship(self):
        assert hasattr(Team, "users")

    def test_team_has_tasks_relationship(self):
        assert hasattr(Team, "tasks")


class TestTeamCreation:
    """Test that Team objects can be created and persisted."""

    @pytest.mark.asyncio
    async def test_create_team_in_database(self, db_session):
        """A team can be created and persists to the database."""
        team = Team(name="New Team")
        db_session.add(team)
        await db_session.commit()
        await db_session.refresh(team)

        assert team.id is not None
        assert team.name == "New Team"
        assert team.created_at is not None
        assert isinstance(team.created_at, datetime)

    @pytest.mark.asyncio
    async def test_team_created_at_is_automatic(self, db_session):
        """The created_at timestamp is automatically set on creation."""
        team = Team(name="Time Team")
        db_session.add(team)
        await db_session.commit()
        await db_session.refresh(team)

        assert team.created_at is not None


class TestTeamForeignKeys:
    """Test Team model foreign key relationships with Users and Tasks."""

    @pytest.mark.asyncio
    async def test_team_users_relationship(self, db_session):
        """A team can have multiple users and the relationship resolves."""
        team = Team(name="Relationship Team")
        db_session.add(team)
        await db_session.commit()
        await db_session.refresh(team)

        user1 = User(
            email="u1@example.com",
            hashed_password=hash_password("pass1234"),
            is_admin=False,
            team_id=team.id,
        )
        user2 = User(
            email="u2@example.com",
            hashed_password=hash_password("pass5678"),
            is_admin=False,
            team_id=team.id,
        )
        db_session.add_all([user1, user2])
        await db_session.commit()

        # Count users via a query (avoiding lazy-load outside connection context)
        result = await db_session.execute(select(User).where(User.team_id == team.id))
        users = result.scalars().all()
        assert len(users) == 2
        emails = sorted(u.email for u in users)
        assert emails == ["u1@example.com", "u2@example.com"]

    @pytest.mark.asyncio
    async def test_user_back_populates_team(self, db_session):
        """User.team resolves to the correct team."""
        team = Team(name="BackPop Team")
        db_session.add(team)
        await db_session.commit()
        await db_session.refresh(team)

        user = User(
            email="back@example.com",
            hashed_password=hash_password("pass9999"),
            is_admin=False,
            team_id=team.id,
        )
        db_session.add(user)
        await db_session.commit()
        await db_session.refresh(user)

        assert user.team is not None
        assert user.team.id == team.id

    @pytest.mark.asyncio
    async def test_team_tasks_relationship(self, db_session):
        """A team can have tasks and the relationship resolves."""
        team = Team(name="Task Team")
        db_session.add(team)
        await db_session.commit()
        await db_session.refresh(team)

        user = User(
            email="creator@example.com",
            hashed_password=hash_password("pass1111"),
            is_admin=False,
            team_id=team.id,
        )
        db_session.add(user)
        await db_session.commit()
        await db_session.refresh(user)

        from app.models import Task

        task1 = Task(
            title="First Task",
            description="Description 1",
            status="todo",
            priority="high",
            team_id=team.id,
            created_by=user.id,
            assignee_id=user.id,
        )
        task2 = Task(
            title="Second Task",
            team_id=team.id,
            created_by=user.id,
        )
        db_session.add_all([task1, task2])
        await db_session.commit()

        # Count tasks via a query (avoiding lazy-load outside connection context)
        result = await db_session.execute(select(Task).where(Task.team_id == team.id))
        tasks = result.scalars().all()
        assert len(tasks) == 2
        titles = sorted(t.title for t in tasks)
        assert titles == ["First Task", "Second Task"]

    @pytest.mark.asyncio
    async def test_cascade_delete_team_removes_users(self, db_session):
        """Deleting a team cascades to remove associated users."""
        from app.models import Task

        team = Team(name="Cascade Team")
        db_session.add(team)
        await db_session.commit()
        await db_session.refresh(team)

        user = User(
            email="cascade@example.com",
            hashed_password=hash_password("pass2222"),
            is_admin=False,
            team_id=team.id,
        )
        db_session.add(user)
        await db_session.commit()
        await db_session.refresh(user)

        task = Task(
            title="Cascade Task",
            team_id=team.id,
            created_by=user.id,
            assignee_id=user.id,
        )
        db_session.add(task)
        await db_session.commit()

        # Delete the team
        await db_session.delete(team)
        await db_session.commit()

        # Verify team is gone
        remaining_team = await db_session.get(Team, team.id)
        assert remaining_team is None

        # Verify users are gone (cascade)
        remaining_user = await db_session.get(User, user.id)
        assert remaining_user is None

        # Verify tasks are gone (cascade)
        remaining_task = await db_session.get(Task, task.id)
        assert remaining_task is None
