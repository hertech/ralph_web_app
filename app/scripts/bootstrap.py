"""Admin bootstrap script to create the initial admin user and default team."""

from app.auth import hash_password
from app.database import async_session
from app.models import Team, User

DEFAULT_EMAIL = "admin@example.com"
DEFAULT_PASSWORD = "admin password"
DEFAULT_TEAM_NAME = "Default Team"


async def bootstrap(
    email: str = DEFAULT_EMAIL,
    password: str = DEFAULT_PASSWORD,
    team_name: str = DEFAULT_TEAM_NAME,
) -> dict:
    """Create a default Team and an admin user if they don't exist.

    Returns a dict with ``team`` and ``admin`` sub-dicts containing id, email/name,
    team_id and is_admin.
    """
    async with async_session() as session:
        # --- Create default team if missing ---
        from sqlalchemy import select

        result = await session.execute(select(Team).where(Team.name == team_name))
        existing_team = result.scalar_one_or_none()

        if existing_team is None:
            team = Team(name=team_name)
            session.add(team)
            await session.commit()
            await session.refresh(team)
        else:
            team = existing_team

        # --- Create admin user if missing ---
        from app.auth import get_user_by_email

        existing_user = await get_user_by_email(email)

        if existing_user is None:
            user = User(
                email=email,
                hashed_password=hash_password(password),
                is_admin=True,
                team_id=team.id,
            )
            session.add(user)
            await session.commit()
            await session.refresh(user)
        else:
            user = existing_user

        return {
            "team": {"id": team.id, "name": team.name},
            "admin": {
                "id": user.id,
                "email": user.email,
                "is_admin": user.is_admin,
                "team_id": user.team_id,
            },
        }
