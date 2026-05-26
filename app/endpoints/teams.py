"""Admin team management endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select

from app.auth import User as AuthUser
from app.auth import get_current_admin_user
from app.database import async_session
from app.models import Team, User
from app.schemas import TeamCreate, TeamRead, UserRead

router = APIRouter()


@router.get("/teams", response_model=list[TeamRead])
async def list_teams(admin: AuthUser = Depends(get_current_admin_user)) -> list[TeamRead]:
    """Admin-only: list all teams."""
    async with async_session() as session:
        result = await session.execute(select(Team).order_by(Team.id))
        teams = result.scalars().all()
    return [
        TeamRead(
            id=t.id,
            name=t.name,
            created_at=t.created_at,
        )
        for t in teams
    ]


@router.post("/teams", response_model=TeamRead, status_code=status.HTTP_201_CREATED)
async def create_team(
    payload: TeamCreate,
    admin: AuthUser = Depends(get_current_admin_user),
) -> TeamRead:
    """Admin-only: create a new team."""
    async with async_session() as session:
        team = Team(name=payload.name)
        session.add(team)
        await session.commit()
        await session.refresh(team)
    return TeamRead(
        id=team.id,
        name=team.name,
        created_at=team.created_at,
    )


@router.get("/teams/{team_id}/users", response_model=list[UserRead])
async def list_team_users(
    team_id: int,
    admin: AuthUser = Depends(get_current_admin_user),
) -> list[UserRead]:
    """Admin-only: list users in a team."""
    async with async_session() as session:
        team_check = await session.execute(select(Team).where(Team.id == team_id))
        team = team_check.scalar_one_or_none()
        if team is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Team with id {team_id} not found",
            )

        result = await session.execute(
            select(User).where(User.team_id == team_id).order_by(User.id)
        )
        users = result.scalars().all()
    return [
        UserRead(
            id=u.id,
            email=u.email,
            is_admin=u.is_admin,
            team_id=u.team_id,
            created_at=u.created_at,
        )
        for u in users
    ]
