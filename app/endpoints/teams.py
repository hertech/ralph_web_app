"""Admin team management endpoints."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/teams")
async def list_teams():
    """Admin-only: list all teams."""
    ...


@router.post("/teams")
async def create_team():
    """Admin-only: create a new team."""
    ...


@router.get("/teams/{team_id}/users")
async def list_team_users(team_id: int):
    """Admin-only: list users in a team."""
    ...
