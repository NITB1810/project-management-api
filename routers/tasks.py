from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from db import get_session
from models.task import Task
from models.project_member import ProjectMember
from models.user import User, Role
from schema.task import TaskCreate, TaskUpdate, TaskStatusUpdate
from utils.deps import require_roles
from utils.tasks import update_task_service,update_task_status_service
from utils.activity_logger import log_activity

router = APIRouter(prefix="/tasks", tags=["Tasks"])

@router.get("/list_all_tasks")
def list_tasks(
    session: Session = Depends(get_session),
    user: User = Depends(require_roles("admin", "manager", "member", "viewer")),
):
    if user.role in [Role.ADMIN, Role.MANAGER, Role.VIEWER]:
        return session.exec(select(Task)).all()
    else:
        return session.exec(
            select(Task).where(Task.assigned_to == user.id)
        ).all()
    
@router.get("/list_all_tasks")
def list_all_tasks(
    session: Session = Depends(get_session),
    user: User = Depends(require_roles("admin", "manager")),
): 
    if user .role in [Role.ADMIN, Role.MANAGER]:
        return session.exec(select(Task)).all()
    else:
        return session.exec(
            select(Task).where(Task.assigned_to == user.id)
        ).all()
    


@router.post("/create_task")
def create_task(
    project_id: int,
    data: TaskCreate,
    session: Session = Depends(get_session),
    user: User = Depends(require_roles("admin", "manager")),
):
    if user.role != Role.ADMIN:
        member = session.exec(
            select(ProjectMember).where(
                ProjectMember.project_id == project_id,
                ProjectMember.user_id == user.id,
            )
        ).one_or_none()

        if not member:
            raise HTTPException(403, "Not a project member")

    task = Task(
        title=data.title,
        description=data.description,
        status=data.status,
        assignee_id=data.assignee_id,
        project_id=project_id,
    )

    session.add(task)
    session.commit()
    session.refresh(task)

    log_activity(
        session=session,
        action="created task",
        actor_id=user.id,
        entity_type="task",
        entity_id=task.id,
    )

    return task


@router.patch("/update_task/{task_id}")
def update_task(
    task_id: int,
    data: TaskUpdate,  
    session: Session = Depends(get_session),
    user: User = Depends(require_roles("admin", "manager", "member")),
):
    task = session.get(Task, task_id)
    if not task:
        raise HTTPException(404)

    if user.role == Role.MEMBER and task.assigned_to != user.id:
        raise HTTPException(403, "Not allowed")
    
    log_activity(
        session=session,
        action="updated task",
        actor_id=user.id,
        entity_type="task",
        entity_id=task.id,
    )

    return update_task_service(
        session=session,
        task_id=task_id,
        data=data,
    )

@router.patch("/update_task_status/{task_id}")
def update_task_status(
    task_id: int,
    data: TaskStatusUpdate,  
    session: Session = Depends(get_session),
    user: User = Depends(require_roles("admin", "manager", "member")),
):
    task = session.get(Task, task_id)
    if not task:
        raise HTTPException(404)

    if user.role == Role.MEMBER and task.assigned_to != user.id:
        raise HTTPException(403, "Not allowed")

    log_activity(
        session=session,
        action="updated task status",
        actor_id=user.id,
        entity_type="task",
        entity_id=task.id,
    )


    return update_task_status_service(
        session=session,
        task_id=task_id,
        data=data,
    )


@router.delete("/delete_task/{task_id}", status_code=204)
def delete_task(
    task_id: int,
    session: Session = Depends(get_session),
    user: User = Depends(require_roles("admin", "manager", "member")),
):
    task = session.get(Task, task_id)
    if not task:
        raise HTTPException(404)

    if user.role == Role.MEMBER and task.assigned_to != user.id:
        raise HTTPException(403, "Not allowed")

    session.delete(task)
    session.commit()

    log_activity(
        session=session,
        action="deleted task",
        actor_id=user.id,
        entity_type="task",
        entity_id=task.id,
    )

    return {"message": "Task deleted"}
