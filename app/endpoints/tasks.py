"""Task CRUD endpoints."""

from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select

from app.auth import User as AuthUser
from app.auth import get_current_user
from app.database import async_session
from app.models import Task, Team
from app.schemas import TaskCreate, TaskRead, TaskUpdate

router = APIRouter()


@router.get("/tasks", response_model=list[TaskRead])
async def list_tasks(
    current_user: AuthUser = Depends(get_current_user),
    status_filter: str | None = Query(default=None, alias="status"),
) -> list[TaskRead]:
    """Authenticated: list tasks in user's team."""
    async with async_session() as session:
        query = select(Task).where(Task.team_id == current_user.team_id)
        if status_filter:
            query = query.where(Task.status == status_filter)
        query = query.order_by(Task.id)
        result = await session.execute(query)
        tasks = result.scalars().all()
    return [
        TaskRead(
            id=t.id,
            title=t.title,
            description=t.description,
            status=t.status,
            priority=t.priority,
            team_id=t.team_id,
            assignee_id=t.assignee_id,
            created_by=t.created_by,
            created_at=t.created_at,
            updated_at=t.updated_at,
        )
        for t in tasks
    ]


@router.post("/tasks", response_model=TaskRead, status_code=status.HTTP_201_CREATED)
async def create_task(
    payload: TaskCreate,
    current_user: AuthUser = Depends(get_current_user),
) -> TaskRead:
    """Authenticated: create a task in user's team."""
    async with async_session() as session:
        team_check = await session.execute(select(Team).where(Team.id == current_user.team_id))
        team = team_check.scalar_one_or_none()
        if team is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Team not found",
            )

        task = Task(
            title=payload.title,
            description=payload.description,
            status=payload.status,
            priority=payload.priority,
            team_id=current_user.team_id,
            created_by=current_user.id,
        )
        session.add(task)
        await session.commit()
        await session.refresh(task)
    return TaskRead(
        id=task.id,
        title=task.title,
        description=task.description,
        status=task.status,
        priority=task.priority,
        team_id=task.team_id,
        assignee_id=task.assignee_id,
        created_by=task.created_by,
        created_at=task.created_at,
        updated_at=task.updated_at,
    )


@router.get("/tasks/{task_id}", response_model=TaskRead)
async def get_task(
    task_id: int,
    current_user: AuthUser = Depends(get_current_user),
) -> TaskRead:
    """Get a task by ID (must belong to user's team)."""
    async with async_session() as session:
        task = await session.get(Task, task_id)
        if task is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Task not found",
            )
        if task.team_id != current_user.team_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Task does not belong to your team",
            )
    return TaskRead(
        id=task.id,
        title=task.title,
        description=task.description,
        status=task.status,
        priority=task.priority,
        team_id=task.team_id,
        assignee_id=task.assignee_id,
        created_by=task.created_by,
        created_at=task.created_at,
        updated_at=task.updated_at,
    )


@router.put("/tasks/{task_id}", response_model=TaskRead)
async def update_task(
    task_id: int,
    payload: TaskUpdate,
    current_user: AuthUser = Depends(get_current_user),
) -> TaskRead:
    """Update a task (must belong to user's team)."""
    async with async_session() as session:
        task = await session.get(Task, task_id)
        if task is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Task not found",
            )
        if task.team_id != current_user.team_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Task does not belong to your team",
            )
        update_data = payload.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(task, field, value)
        task.updated_at = datetime.now(UTC)
        await session.commit()
        await session.refresh(task)
    return TaskRead(
        id=task.id,
        title=task.title,
        description=task.description,
        status=task.status,
        priority=task.priority,
        team_id=task.team_id,
        assignee_id=task.assignee_id,
        created_by=task.created_by,
        created_at=task.created_at,
        updated_at=task.updated_at,
    )


@router.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(
    task_id: int,
    current_user: AuthUser = Depends(get_current_user),
) -> None:
    """Delete a task (must belong to user's team)."""
    async with async_session() as session:
        task = await session.get(Task, task_id)
        if task is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Task not found",
            )
        if task.team_id != current_user.team_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Task does not belong to your team",
            )
        await session.delete(task)
        await session.commit()
