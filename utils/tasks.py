from fastapi import HTTPException
from sqlmodel import Session, select

from models.task import Task
from schema.task import TaskUpdate, TaskStatusUpdate


def update_task_service(
    *,
    session: Session,
    task_id: int,
    data: TaskUpdate,
):
    stmt = select(Task).where(
        Task.id == task_id,
        Task.version == data.version
    )

    task = session.exec(stmt).one_or_none()

    if not task:
        raise HTTPException(
            status_code=409,
            detail="Task was modified by another user"
        )

    for k, v in data.model_dump(exclude_unset=True, exclude={"version"}).items():
        setattr(task, k, v)

    task.version += 1
    session.add(task)
    session.commit()
    session.refresh(task)

    return task


def update_task_status_service(
    *,
    session: Session,
    task_id: int,
    data: TaskStatusUpdate,
):
    stmt = select(Task).where(
        Task.id == task_id,
        Task.version == data.version
    )

    task = session.exec(stmt).one_or_none()

    if not task:
        raise HTTPException(
            status_code=409,
            detail="Task was modified by another user"
        )

    task.status = data.status
    task.version += 1

    session.add(task)
    session.commit()
    session.refresh(task)

    return task
