"""Pydantic schemas for request and response validation."""

from datetime import datetime

from pydantic import BaseModel, EmailStr, Field

# ── Team ──────────────────────────────────────────────────────────

class TeamCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)


class TeamRead(BaseModel):
    id: int
    name: str
    created_at: datetime


# ── User ──────────────────────────────────────────────────────────

class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8)
    team_id: int
    is_admin: bool = False


class UserUpdate(BaseModel):
    email: EmailStr | None = None
    team_id: int | None = None


class UserRead(BaseModel):
    id: int
    email: str
    is_admin: bool
    team_id: int
    created_at: datetime


# ── Task ──────────────────────────────────────────────────────────

class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: str = ""
    status: str = "todo"
    priority: str = "medium"


class TaskUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    status: str | None = None
    priority: str | None = None
    assignee_id: int | None = None


class TaskRead(BaseModel):
    id: int
    title: str
    description: str
    status: str
    priority: str
    team_id: int
    assignee_id: int | None
    created_by: int
    created_at: datetime
    updated_at: datetime


# ── Auth ──────────────────────────────────────────────────────────

class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class MeResponse(BaseModel):
    id: int
    email: str
    is_admin: bool
    team_id: int
