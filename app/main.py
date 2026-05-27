"""FastAPI application entry point."""

import asyncio

from fastapi import FastAPI

from app.database import Base, engine
from app.endpoints import auth, tasks, teams, users


async def create_tables():
    """Create database tables using an async engine inside an async context."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


# Create tables on startup (SQLite for PoC)
try:
    loop = asyncio.get_running_loop()
    loop.create_task(create_tables())
except RuntimeError:
    asyncio.run(create_tables())

app = FastAPI(
    title="FastAPI Backend PoC",
    description="SaaS platform backend — Proof of Concept",
    version="0.1.0",
)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(teams.router)
app.include_router(tasks.router)
