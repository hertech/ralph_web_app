"""FastAPI application entry point."""

from fastapi import FastAPI

from app.database import Base, engine
from app.endpoints import auth, tasks, teams, users

# Create tables on startup (SQLite for PoC)
Base.metadata.create_all(bind=engine.sync_engine)

app = FastAPI(
    title="FastAPI Backend PoC",
    description="SaaS platform backend — Proof of Concept",
    version="0.1.0",
)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(teams.router)
app.include_router(tasks.router)
