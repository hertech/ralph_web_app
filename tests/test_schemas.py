"""Tests for request and response validation schemas."""

from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from app.schemas import (
    LoginRequest,
    MeResponse,
    TaskCreate,
    TaskRead,
    TaskUpdate,
    TeamCreate,
    TeamRead,
    TokenResponse,
    UserCreate,
    UserRead,
    UserUpdate,
)


class TestTeamCreate:
    def test_create_valid_team(self):
        schema = TeamCreate(name="Test Team")
        assert schema.name == "Test Team"

    def test_reject_empty_name(self):
        with pytest.raises(ValidationError):
            TeamCreate(name="")

    def test_reject_name_too_long(self):
        with pytest.raises(ValidationError):
            TeamCreate(name="a" * 101)

    def test_reject_missing_name(self):
        with pytest.raises(ValidationError):
            TeamCreate()


class TestTeamRead:
    def test_read_valid_team(self):
        now = datetime.now(UTC)
        team = TeamRead(id=1, name="Valid Team", created_at=now)
        assert team.id == 1
        assert team.name == "Valid Team"


class TestUserCreate:
    def test_create_valid_user(self):
        schema = UserCreate(email="user@example.com", password="securepass123", team_id=1)
        assert schema.email == "user@example.com"
        assert schema.team_id == 1
        assert schema.is_admin is False

    def test_reject_invalid_email(self):
        with pytest.raises(ValidationError):
            UserCreate(email="not-an-email", password="securepass123", team_id=1)

    def test_reject_password_too_short(self):
        with pytest.raises(ValidationError):
            UserCreate(email="user@example.com", password="short", team_id=1)

    def test_default_is_admin_false(self):
        schema = UserCreate(email="user@example.com", password="securepass123", team_id=1)
        assert schema.is_admin is False

    def test_accept_is_admin_true(self):
        schema = UserCreate(email="user@example.com", password="securepass123", team_id=1, is_admin=True)
        assert schema.is_admin is True


class TestUserUpdate:
    def test_update_valid_email(self):
        schema = UserUpdate(email="new@example.com")
        assert schema.email == "new@example.com"
        assert schema.team_id is None

    def test_update_partial(self):
        schema = UserUpdate(team_id=5)
        assert schema.email is None
        assert schema.team_id == 5

    def test_update_empty(self):
        schema = UserUpdate()
        assert schema.email is None
        assert schema.team_id is None


class TestUserRead:
    def test_read_valid_user(self):
        now = datetime.now(UTC)
        user = UserRead(id=1, email="user@example.com", is_admin=False, team_id=1, created_at=now)
        assert user.id == 1
        assert user.email == "user@example.com"


class TestTaskCreate:
    def test_create_valid_task(self):
        schema = TaskCreate(title="Task Title", description="A task")
        assert schema.title == "Task Title"
        assert schema.description == "A task"
        assert schema.status == "todo"
        assert schema.priority == "medium"

    def test_reject_empty_title(self):
        with pytest.raises(ValidationError):
            TaskCreate(title="")

    def test_reject_null_title(self):
        with pytest.raises(ValidationError):
            TaskCreate(title=None)

    def test_reject_title_too_long(self):
        with pytest.raises(ValidationError):
            TaskCreate(title="a" * 256)

    def test_accept_defaults(self):
        schema = TaskCreate(title="Minimal")
        assert schema.status == "todo"
        assert schema.priority == "medium"
        assert schema.description == ""

    def test_accept_custom_priority(self):
        schema = TaskCreate(title="High Priority", priority="high")
        assert schema.priority == "high"

    def test_accept_custom_status(self):
        schema = TaskCreate(title="In Progress", status="in_progress")
        assert schema.status == "in_progress"


class TestTaskUpdate:
    def test_update_partial_fields(self):
        schema = TaskUpdate(title="Updated Title")
        assert schema.title == "Updated Title"
        assert schema.description is None
        assert schema.status is None
        assert schema.priority is None
        assert schema.assignee_id is None

    def test_update_assignee(self):
        schema = TaskUpdate(assignee_id=42)
        assert schema.assignee_id == 42

    def test_update_empty(self):
        schema = TaskUpdate()
        assert schema.title is None


class TestTaskRead:
    def test_read_valid_task(self):
        now = datetime.now(UTC)
        task = TaskRead(
            id=1, title="Task Title", description="Description",
            status="todo", priority="medium", team_id=1,
            assignee_id=2, created_by=3, created_at=now, updated_at=now,
        )
        assert task.id == 1
        assert task.title == "Task Title"


class TestLoginRequest:
    def test_valid_login(self):
        schema = LoginRequest(email="user@example.com", password="securepass123")
        assert schema.email == "user@example.com"

    def test_reject_invalid_email(self):
        with pytest.raises(ValidationError):
            LoginRequest(email="bad-email", password="securepass123")


class TestTokenResponse:
    def test_valid_token(self):
        token = TokenResponse(access_token="abc123")
        assert token.access_token == "abc123"
        assert token.token_type == "bearer"


class TestMeResponse:
    def test_valid_me(self):
        resp = MeResponse(id=1, email="admin@example.com", is_admin=True, team_id=1)
        assert resp.id == 1
        assert resp.is_admin is True
        assert resp.team_id == 1
