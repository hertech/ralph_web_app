"""Task CRUD endpoints."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/tasks")
async def list_tasks():
    """Authenticated: list tasks in user's team."""
    ...


@router.post("/tasks")
async def create_task():
    """Authenticated: create a task in user's team."""
    ...


@router.get("/tasks/{task_id}")
async def get_task(task_id: int):
    """Get a task by ID."""
    ...


@router.put("/tasks/{task_id}")
async def update_task(task_id: int):
    """Update a task."""
    ...


@router.delete("/tasks/{task_id}")
async def delete_task(task_id: int):
    """Delete a task."""
    ...
