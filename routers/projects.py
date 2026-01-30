from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from fastapi.responses import Response
from sqlalchemy.orm import Session

from db import get_session
from models.project import Project
from models.project_member import ProjectMember
from models.user import User
from models.user import Role
from utils.deps import get_current_user
from utils.notifications import notify_users_parallel
from schema.project import ProjectCreate, ProjectUpdate, ProjectRead
from utils.deps import require_roles
from utils.activity_logger import log_activity


router = APIRouter(prefix="/projects", tags=["Projects"])


@router.post("/create_project", status_code=201, response_model=ProjectRead)
def create_project(
    data: ProjectCreate,
    session: Session = Depends(get_session),
    user: User = Depends(require_roles("admin", "manager")),
):
    project = Project(
        name=data.name,
        description=data.description,
        created_by=user.id,
    )
    session.add(project)
    session.commit()
    session.refresh(project)

    session.add(ProjectMember(user_id=user.id, project_id=project.id))
    session.commit()

    log_activity(
        session=session,
        action="created project",
        actor_id=user.id,
        entity_type="project",
        entity_id=project.id,
    )

    return project


@router.post("/add_user_to_project/{project_id}")
def add_user_to_project(
    project_id: int,
    user_id: int,
    background_tasks: BackgroundTasks,
    session: Session = Depends(get_session),
    current_user: User = Depends(require_roles("admin", "manager")),
):
    project = session.get(Project, project_id)
    if not project:
        raise HTTPException(404, "Project not found")

    user = session.get(User, user_id)
    if not user:
        raise HTTPException(404, "User not found")

    existing = session.query(ProjectMember).filter_by(
        project_id=project_id,
        user_id=user_id,
    ).first()

    if existing:
        raise HTTPException(400, "User already a project member")

    membership = ProjectMember(
        project_id=project_id,
        user_id=user_id,
    )
    session.add(membership)
    session.commit()

    message = f"added you to project '{project.name}'"

    background_tasks.add_task(
        notify_users_parallel,
        project.members,
        message
    )

    log_activity(
        session=session,
        action="added user to project",
        actor_id=current_user.id,
        entity_type="project",
        entity_id=project.id,
    )

    return {
        "message": "User added to project",
        "project_id": project_id,
        "user_id": user_id,
    }


@router.get("/project_list", response_model=list[ProjectRead])
def list_project(
    session: Session =Depends(get_session),
    user: User = Depends(require_roles("admin", "manager", "member", "viewer"))
):
    if user.role in [Role.ADMIN, Role.MANAGER, Role.VIEWER]:
        return session.query(Project).all()
    
    log_activity(
        session=session,
        action="viewed projects",
        actor_id=user.id,
        entity_type="project",
        entity_id= 0,
    )

    return (
        session.query(Project)
        .join(ProjectMember)
        .filter(ProjectMember.user_id == user.id)
        .all()
    )
    
    
# @router.patch("/{project_id}")
# def update_project(
#     project_id: int,
#     data: ProjectUpdate,
#     session: Session = Depends(get_session),
#     _=Depends(require_roles("admin", "manager")),
# ):
#     project = session.get(Project, project_id)
#     if not project:
#         raise HTTPException(404)

#     for k, v in data.model_dump(exclude_unset=True).items():
#         setattr(project, k, v)

#     session.commit()
#     return {"message": "Project updated"}


@router.put("/update_project/{project_id}")
async def update_project(
    project_id: int,
    payload: ProjectUpdate,
    background_tasks: BackgroundTasks,
    session: Session = Depends(get_session),
    current_user = Depends(get_current_user),
):
    
    if current_user.role not in [Role.ADMIN, Role.MANAGER]:
        raise HTTPException(status_code=403, detail="Not allowed")

    project = session.get(Project, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    project.name = payload.name
    project.description = payload.description

    session.commit()
    session.refresh(project)

    message = f"Project '{project.name}' was updated"

    background_tasks.add_task(
        notify_users_parallel,
        project.members,
        message
    )

    log_activity(
        session=session,
        action="updated project",
        actor_id=current_user.id,
        entity_type="project",
        entity_id=project.id,
    )

    return {
        "message": "Project updated successfully",
        "project_id": project.id
    }


@router.delete("/delete_project/{project_id}")
def delete_project(
    project_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(require_roles("admin"))
,
):
    project = session.get(Project, project_id)
    if not project:
        raise HTTPException(404)

    session.query(ProjectMember).filter(ProjectMember.project_id == project_id).delete(synchronize_session=False)
    
    session.delete(project)
    session.commit()

    log_activity(
        session=session,
        action="deleted project",
        actor_id=current_user.id,
        entity_type="project",
        entity_id=project.id,
    )

    return {"message": "Project deleted"}
