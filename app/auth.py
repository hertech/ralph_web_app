"""Authentication utilities (password hashing and JWT)."""

from datetime import UTC, datetime, timedelta

import bcrypt
from jose import jwt
from sqlalchemy import select

from app.database import async_session
from app.models import User

# Configuration
SECRET_KEY = "change-me-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


def hash_password(password: str) -> str:
    """Hash a plain-text password using bcrypt.

    bcrypt has a 72-byte limit; truncate the password if longer.
    """
    password_bytes = password.encode("utf-8")[:72]
    return bcrypt.hashpw(password_bytes, bcrypt.gensalt()).decode("utf-8")


def verify_password(plain: str, hashed: str) -> bool:
    """Verify a plain-text password against a hash."""
    return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))


def create_access_token(user_id: int, team_id: int) -> str:
    """Create a JWT access token containing user and team claims."""
    expire = datetime.now(UTC) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {"sub": str(user_id), "tid": str(team_id), "exp": expire}
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


async def get_user_by_email(email: str) -> User | None:
    """Retrieve a User by email address."""
    async with async_session() as session:
        result = await session.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()


async def authenticate_user(email: str, password: str) -> User | None:
    """Authenticate a user with email and password. Returns User or None."""
    user = await get_user_by_email(email)
    if user and verify_password(password, user.hashed_password):
        return user
    return None
