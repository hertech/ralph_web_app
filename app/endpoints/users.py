"""Admin user management endpoints."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/users")
async def list_users():
    """Admin-only: list all users."""
    ...


@router.post("/users")
async def create_user():
    """Admin-only: create a new user."""
    ...


@router.delete("/users/{user_id}")
async def delete_user(user_id: int):
    """Admin-only: delete a user."""
    ...
