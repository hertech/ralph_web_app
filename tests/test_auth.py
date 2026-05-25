"""Tests for authentication utilities (bcrypt password hashing and JWT tokens)."""

from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.auth import (
    ACCESS_TOKEN_EXPIRE_MINUTES,
    ALGORITHM,
    SECRET_KEY,
    authenticate_user,
    create_access_token,
    get_user_by_email,
    hash_password,
    verify_password,
)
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
async def sample_user(db_session):
    """Create a sample user for tests."""
    team = Team(name="Auth Test Team")
    db_session.add(team)
    await db_session.commit()
    await db_session.refresh(team)

    user = User(
        email="auth@example.com",
        hashed_password=hash_password("correctpassword"),
        is_admin=False,
        team_id=team.id,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


class TestHashPassword:
    """Test bcrypt password hashing."""

    def test_hash_returns_string(self):
        hashed = hash_password("testpass123")
        assert isinstance(hashed, str)

    def test_hash_is_non_empty(self):
        hashed = hash_password("testpass123")
        assert len(hashed) > 0

    def test_hash_contains_bcrypt_marker(self):
        hashed = hash_password("testpass123")
        assert hashed.startswith("$2b$")

    def test_different_passwords_different_hashes(self):
        h1 = hash_password("password1")
        h2 = hash_password("password2")
        assert h1 != h2

    def test_same_password_different_hashes(self):
        """bcrypt salts should produce different hashes for the same password."""
        h1 = hash_password("samepass")
        h2 = hash_password("samepass")
        assert h1 != h2

    def test_short_password_hashes(self):
        hashed = hash_password("a")
        assert isinstance(hashed, str)
        assert len(hashed) > 0

    def test_very_long_password(self):
        """bcrypt's 72-byte limit: longer passwords should not crash."""
        long_pass = "x" * 200
        hashed = hash_password(long_pass)
        assert isinstance(hashed, str)
        assert len(hashed) > 0

    def test_unicode_password(self):
        """Unicode passwords should hash without error."""
        hashed = hash_password("password_àéïöü")
        assert isinstance(hashed, str)
        assert len(hashed) > 0

    def test_special_characters_in_password(self):
        hashed = hash_password("p@$$w0rd!#$%")
        assert isinstance(hashed, str)
        assert len(hashed) > 0

    def test_password_with_whitespace(self):
        hashed = hash_password("  pass with spaces  ")
        assert isinstance(hashed, str)
        assert len(hashed) > 0


class TestVerifyPassword:
    """Test password verification."""

    def test_correct_password_verify(self):
        hashed = hash_password("correctpass")
        assert verify_password("correctpass", hashed) is True

    def test_incorrect_password_verify(self):
        hashed = hash_password("correctpass")
        assert verify_password("wrongpass", hashed) is False

    def test_empty_password_fails(self):
        hashed = hash_password("correctpass")
        assert verify_password("", hashed) is False

    def test_unicode_password_verify(self):
        hashed = hash_password("pass_àéïöü")
        assert verify_password("pass_àéïöü", hashed) is True

    def test_special_chars_password_verify(self):
        hashed = hash_password("p@$$w0rd!")
        assert verify_password("p@$$w0rd!", hashed) is True

    def test_partial_password_fails(self):
        hashed = hash_password("correctpass")
        assert verify_password("cor", hashed) is False

    def test_case_sensitive(self):
        hashed = hash_password("CaseSensitive")
        assert verify_password("Casesensitive", hashed) is False


class TestCreateAccessToken:
    """Test JWT access token creation."""

    def test_returns_string(self):
        token = create_access_token(1, 1)
        assert isinstance(token, str)
        assert len(token) > 0

    def test_token_has_three_parts(self):
        token = create_access_token(1, 1)
        parts = token.split(".")
        assert len(parts) == 3

    def test_token_contains_sub_claim(self):
        """Token payload should contain the user 'sub' claim."""
        token = create_access_token(42, 10)
        import jwt as pyjwt
        payload = pyjwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        assert payload["sub"] == "42"

    def test_token_contains_tid_claim(self):
        """Token payload should contain the team 'tid' claim."""
        token = create_access_token(42, 10)
        import jwt as pyjwt
        payload = pyjwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        assert payload["tid"] == "10"

    def test_token_has_expiry(self):
        token = create_access_token(1, 1)
        import jwt as pyjwt
        payload = pyjwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        assert "exp" in payload
        assert payload["exp"] is not None

    def test_token_expiry_within_expected_range(self):
        """Token should expire approximately ACCESS_TOKEN_EXPIRE_MINUTES from now."""
        token = create_access_token(1, 1)
        now = datetime.now(UTC)

        import jwt as pyjwt
        payload = pyjwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        exp = datetime.fromtimestamp(payload["exp"], tz=UTC)

        expected_delta = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        assert exp >= now + expected_delta - timedelta(seconds=5)
        assert exp <= now + expected_delta + timedelta(seconds=5)

    def test_different_users_different_tokens(self):
        token1 = create_access_token(1, 1)
        token2 = create_access_token(2, 1)
        assert token1 != token2

    def test_same_user_different_teams(self):
        token1 = create_access_token(1, 1)
        token2 = create_access_token(1, 2)
        assert token1 != token2


class TestGetUserByEmail:
    """Test user retrieval by email."""

    @pytest.mark.asyncio
    async def test_get_existing_user(self, sample_user):
        user = await get_user_by_email("auth@example.com")
        assert user is not None
        assert user.email == "auth@example.com"

    @pytest.mark.asyncio
    async def test_get_nonexistent_user(self):
        user = await get_user_by_email("nobody@example.com")
        assert user is None

    @pytest.mark.asyncio
    async def test_get_user_returns_correct_id(self, sample_user):
        user = await get_user_by_email("auth@example.com")
        assert user.id == sample_user.id

    @pytest.mark.asyncio
    async def test_get_user_holds_password_hash(self, sample_user):
        user = await get_user_by_email("auth@example.com")
        assert user.hashed_password == sample_user.hashed_password

    @pytest.mark.asyncio
    async def test_get_user_holds_team_id(self, sample_user):
        user = await get_user_by_email("auth@example.com")
        assert user.team_id == sample_user.team_id


class TestAuthenticateUser:
    """Test the authenticate_user function."""

    @pytest.mark.asyncio
    async def test_authenticate_correct_credentials(self, sample_user):
        user = await authenticate_user("auth@example.com", "correctpassword")
        assert user is not None
        assert user.email == "auth@example.com"

    @pytest.mark.asyncio
    async def test_authenticate_wrong_password(self, sample_user):
        user = await authenticate_user("auth@example.com", "wrongpassword")
        assert user is None

    @pytest.mark.asyncio
    async def test_authenticate_nonexistent_user(self):
        user = await authenticate_user("nonexistent@example.com", "anypassword")
        assert user is None

    @pytest.mark.asyncio
    async def test_authenticate_empty_password(self, sample_user):
        user = await authenticate_user("auth@example.com", "")
        assert user is None

    @pytest.mark.asyncio
    async def test_authenticate_case_sensitive_email(self, sample_user):
        user = await authenticate_user("Auth@example.com", "correctpassword")
        assert user is None


class TestAuthRoundTrip:
    """End-to-end test of the full authentication cycle."""

    @pytest.mark.asyncio
    async def test_create_user_and_authenticate(self, db_session):
        """Full flow: create user -> authenticate -> receive token."""
        team = Team(name="RoundTrip Team")
        db_session.add(team)
        await db_session.commit()
        await db_session.refresh(team)

        plain_pw = "mysecretpassword"
        user = User(
            email="roundtrip@example.com",
            hashed_password=hash_password(plain_pw),
            is_admin=False,
            team_id=team.id,
        )
        db_session.add(user)
        await db_session.commit()
        await db_session.refresh(user)

        auth_user = await authenticate_user("roundtrip@example.com", plain_pw)
        assert auth_user is not None

        token = create_access_token(auth_user.id, auth_user.team_id)
        assert isinstance(token, str)
        assert len(token) > 0

        import jwt as pyjwt
        payload = pyjwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        assert payload["sub"] == str(auth_user.id)
        assert payload["tid"] == str(auth_user.team_id)


class TestSecretKeyConfiguration:
    """Test that SECRET_KEY and ALGORITHM are properly configured."""

    def test_secret_key_is_set(self):
        assert SECRET_KEY is not None
        assert len(SECRET_KEY) > 0

    def test_algorithm_is_hs256(self):
        assert ALGORITHM == "HS256"

    def test_access_token_expire_minutes_is_set(self):
        assert ACCESS_TOKEN_EXPIRE_MINUTES > 0
        assert isinstance(ACCESS_TOKEN_EXPIRE_MINUTES, int)
