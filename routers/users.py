from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from db import get_session
from models.user import User
from schema.user import UserUpdate
from schema.admin import AdminChangeRole
from utils.deps import require_roles
from utils.security import hash_password
from utils.activity_logger import log_activity


router = APIRouter(prefix="/users", tags=["Users"])

admin_only = require_roles("admin")


@router.get("/list_users")
def list_users(
    session: Session = Depends(get_session),
    current_user: User = Depends(admin_only),
):
    users = session.query(User).all()

    log_activity(
        session=session,
        action="viewed user list",
        actor_id=current_user.id,
        entity_type="user",
        entity_id=0,  # system-level action
    )

    return users


@router.patch("/update_user/{user_id}")
def update_user(
    user_id: int,
    data: UserUpdate,
    session: Session = Depends(get_session),
    current_user: User = Depends(admin_only),
):
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(404, "User not found")

    payload = data.model_dump(exclude_unset=True)

    if "password" in payload:
        user.hashed_password = hash_password(payload.pop("password"))

    for field in ["email", "is_active"]:
        if field in payload:
            setattr(user, field, payload[field])

    session.commit()

    log_activity(
        session=session,
        action="updated user",
        actor_id=current_user.id,
        entity_type="user",
        entity_id=user.id,
    )

    return {"message": "User updated successfully"}


@router.patch("/change_role/{user_id}")
def change_role(
    user_id: int,
    data: AdminChangeRole,
    session: Session = Depends(get_session),
    current_user: User = Depends(admin_only),
):
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(404, "User not found")

    user.role = data.role
    session.commit()

    log_activity(
        session=session,
        action="changed user role",
        actor_id=current_user.id,
        entity_type="user",
        entity_id=user.id,
    )

    return {"role": user.role}


@router.delete("/delete_user/{user_id}", status_code=204)
def delete_user(
    user_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(admin_only),
):
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(404, "User not found")

    session.delete(user)
    session.commit()

    log_activity(
        session=session,
        action="deleted user",
        actor_id=current_user.id,
        entity_type="user",
        entity_id=user_id,
    )

    return {"message": "User deleted successfully"}
