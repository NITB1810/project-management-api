from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import select

from db import get_session
from models.comment import Comment
from models.task import Task
from models.project_member import ProjectMember
from models.user import User
from schema.comment import CommentCreate, CommentRead
from utils.deps import require_roles
from utils.roles import Role
from utils.activity_logger import log_activity

router = APIRouter(prefix="/comments", tags=["Comments"])

@router.post(
    "/add_comment_to_task/{task_id}",
    response_model=CommentRead,
    status_code=201
)
def create_comment(
    task_id: int,
    data: CommentCreate,
    session: Session = Depends(get_session),
    user: User = Depends(require_roles("admin", "manager", "member")),
):
    comment = Comment(
        content=data.content,
        task_id=task_id,
        author_id=user.id,
    )

    session.add(comment)
    session.commit()
    session.refresh(comment)

    log_activity(
        session=session,
        action="added comment to task",
        actor_id=user.id,
        entity_type="task",
        entity_id=task_id,
    )

    return comment


@router.get("/list_comments/{task_id}", response_model=list[CommentRead])
def list_comments(
    task_id: int,
    session: Session = Depends(get_session),
    user: User = Depends(require_roles("admin", "manager", "member", "viewer")),
):
    task = session.get(Task, task_id)
    if not task:
        raise HTTPException(404, "Task not found")

    if user.role != Role.ADMIN:
        member = session.execute(
            select(ProjectMember).where(
                ProjectMember.project_id == task.project_id,
                ProjectMember.user_id == user.id,
            )
        ).scalar_one_or_none()

        if not member:
            raise HTTPException(403, "Not a project member")

    log_activity(
        session=session,
        action="viewed comments for task",
        actor_id=user.id,
        entity_type="task",
        entity_id=task_id,
    )

    return session.query(Comment).filter(Comment.task_id == task_id).all()

@router.delete("/delete_comment/{comment_id}", status_code=200)
def delete_comment(
    comment_id: int,
    session: Session = Depends(get_session),
    user: User = Depends(require_roles("admin", "manager", "member")),
):
    comment = session.get(Comment, comment_id)
    if not comment:
        raise HTTPException(404, "Comment not found")


    if user.role != Role.ADMIN and comment.author_id != user.id:
        raise HTTPException(403, "Not allowed to delete this comment")

    session.delete(comment)
    session.commit()

    log_activity(
        session=session,
        action="deleted comment",
        actor_id=user.id,
        entity_type="comment",
        entity_id=comment_id,
    )

    return {"message": "Comment deleted successfully"}
