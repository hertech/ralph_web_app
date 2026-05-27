"""Integration tests for the POST /auth/login endpoint."""

import asyncio
from contextlib import contextmanager

import pytest


@contextmanager
def _create_tables_sync():
    """Create DB tables using sync context via event loop."""
    from app.database import Base
    from app.database import engine as async_engine

    async def _inner():
        async with async_engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        loop.run_until_complete(_inner())
        yield
    finally:
        # Teardown: drop all tables
        async def _drop():
            async with async_engine.begin() as conn:
                await conn.run_sync(Base.metadata.drop_all)

        loop.run_until_complete(_drop())
        loop.close()


class TestAuthLoginEndpoint:
    """Test the POST /auth/login endpoint via HTTP."""

    @pytest.fixture
    def client(self):
        """Build a TestClient with tables created."""
        with _create_tables_sync():
            from fastapi.testclient import TestClient

            from app.main import app

            yield TestClient(app)

    @pytest.fixture
    async def valid_user(self):
        """Create a valid user for login tests."""
        from app.auth import hash_password
        from app.database import async_session
        from app.models import Team, User

        pair_id = f"{id(self)}"
        team = Team(name=f"Auth Endpoint Test Team {pair_id}")
        async with async_session() as session:
            session.add(team)
            await session.commit()
            await session.refresh(team)

        user = User(
            email=f"endpoint_{pair_id}@example.com",
            hashed_password=hash_password("correctpassword123"),
            is_admin=False,
            team_id=team.id,
        )
        async with async_session() as session:
            session.add(user)
            await session.commit()
            await session.refresh(user)

        return user, pair_id

    def test_login_success_returns_token(self, client, valid_user):
        """A valid user login should return a token response."""
        user, pair_id = valid_user
        response = client.post(
            "/auth/login",
            json={"email": f"endpoint_{pair_id}@example.com", "password": "correctpassword123"},
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert isinstance(data["access_token"], str)
        assert len(data["access_token"]) > 0

    def test_login_invalid_password(self, client, valid_user):
        """An invalid password should return 401."""
        user, pair_id = valid_user
        response = client.post(
            "/auth/login",
            json={"email": f"endpoint_{pair_id}@example.com", "password": "wrongpassword"},
        )
        assert response.status_code == 401

    def test_login_nonexistent_user(self, client):
        """A nonexistent user should return 401."""
        response = client.post(
            "/auth/login",
            json={"email": "nobody@example.com", "password": "anypassword"},
        )
        assert response.status_code == 401

    def test_login_empty_body_returns_validation_error(self, client):
        """An empty body should trigger a 422 validation error."""
        response = client.post("/auth/login", json={})
        assert response.status_code == 422

    def test_login_invalid_email_format(self, client):
        """An invalid email should return 422."""
        response = client.post(
            "/auth/login",
            json={"email": "not-an-email", "password": "password"},
        )
        assert response.status_code == 422

    def test_login_token_is_valid_jwt(self, client, valid_user):
        """The returned token should be a decodable JWT."""
        user, pair_id = valid_user
        response = client.post(
            "/auth/login",
            json={"email": f"endpoint_{pair_id}@example.com", "password": "correctpassword123"},
        )
        token = response.json()["access_token"]
        parts = token.split(".")
        assert len(parts) == 3

    def test_login_wrong_email_format(self, client):
        """Missing fields should return 422."""
        response = client.post(
            "/auth/login",
            json={"email": "endpoint_missing@example.com"},
        )
        assert response.status_code == 422
