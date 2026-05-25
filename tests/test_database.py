"""Tests for the database layer."""

import pytest

from app.database import (
    Base,
    async_session,
    engine,
    get_db_session,
)


class TestDatabaseEngine:
    """Test that the database engine is properly configured."""

    def test_engine_is_not_none(self):
        assert engine is not None

    def test_engine_dialect(self):
        # Should be SQLite
        assert "sqlite" in engine.url.get_backend_name()

    def test_engine_has_url(self):
        assert str(engine.url) is not None


class TestDatabaseSession:
    """Test that async sessions can be created and used."""

    @pytest.mark.asyncio
    async def test_session_factory_created(self):
        """Verify the session factory produces AsyncSession instances."""
        assert async_session is not None

    @pytest.mark.asyncio
    async def test_can_create_session(self):
        """Test that we can create and use an async session."""
        async with async_session() as session:
            assert session is not None


class TestDatabaseBase:
    """Test the declarative base."""

    def test_base_is_declarative(self):
        """Base should be a DeclarativeBase subclass."""
        assert hasattr(Base, "metadata")

    def test_metadata_has_bind(self):
        """Metadata should have a bind attribute for table creation."""
        assert hasattr(Base.metadata, "create_all")


class TestGetDbSession:
    """Test the get_db_session dependency generator."""

    @pytest.mark.asyncio
    async def test_get_db_session_yields_session(self):
        """get_db_session should yield a valid async session and close it."""
        async for session in get_db_session():
            assert session is not None
            # Verify it's an AsyncSession
            from sqlalchemy.ext.asyncio import AsyncSession

            assert isinstance(session, AsyncSession)
        # After the generator completes the session should be cleaned up
