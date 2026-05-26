"""Admin user management endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select

from app.auth import User as AuthUser
from app.auth import get_current_admin_user, hash_password
from app.database import async_session
from app.models import User
from app.schemas import UserCreate, UserRead

router = APIRouter()


@router.get("/users", response_model=list[UserRead])
async def list_users(admin: AuthUser = Depends(get_current_admin_user)) -> list[UserRead]:
    """Admin-only: list all users."""
    async with async_session() as session:
        result = await session.execute(select(User))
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


@router.post("/users", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def create_user(
    payload: UserCreate,
    admin: AuthUser = Depends(get_current_admin_user),
) -> UserRead:
    """Admin-only: create a new user."""
    # Verify the team exists
    async with async_session() as session:
        from app.models import Team

        team_check = await session.execute(select(Team).where(Team.id == payload.team_id))
        team = team_check.scalar_one_or_none()
        if team is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Team with id {payload.team_id} not found",
            )

        # Check email uniqueness
        email_check = await session.execute(select(User).where(User.email == payload.email))
        if email_check.scalar_one_or_none() is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email already registered",
            )

        user = User(
            email=payload.email,
            hashed_password=hash_password(payload.password),
            is_admin=payload.is_admin,
            team_id=payload.team_id,
        )
        session.add(user)
        await session.commit()
        await session.refresh(user)

    return UserRead(
        id=user.id,
        email=user.email,
        is_admin=user.is_admin,
        team_id=user.team_id,
        created_at=user.created_at,
    )


@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: int,
    admin: AuthUser = Depends(get_current_admin_user),
) -> None:
    """Admin-only: delete a user."""
    async with async_session() as session:
        user = await session.get(User, user_id)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )
        await session.delete(user)
        await session.commit()

