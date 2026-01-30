from fastapi import HTTPException
from sqlmodel import Session, select

from models import ProjectMember, Task, User


def ensure_project_access(
    *,
    session: Session,
    project_id: int,
    current_user: User,
    write: bool = False
):
    if current_user.role == "admin":
        return

    membership = session.exec(
        select(ProjectMember).where(
            ProjectMember.project_id == project_id,
            ProjectMember.user_id == current_user.id
        )
    ).first()

    if not membership:
        raise HTTPException(
            status_code=403,
            detail="Not a member of this project"
        )

    if write and current_user.role in ["viewer", "member"]:
        raise HTTPException(
            status_code=403,
            detail="Read-only access"
        )


def ensure_task_access(
    *,
    session: Session,
    task_id: int,
    current_user: User,
    write: bool = False
):
    task = session.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    # Admin bypass
    if current_user.role == "admin":
        return task

    ensure_project_access(
        session=session,
        project_id=task.project_id,
        current_user=current_user,
        write=write
    )

    if write and current_user.role == "member":
        if task.assigned_to != current_user.id:
            raise HTTPException(
                status_code=403,
                detail="You can only modify your own tasks"
            )

    return task

  
