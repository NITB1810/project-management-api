from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List
from utils.roles import Role


class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    email: str = Field(index=True, unique=True)
    hashed_password: str
    role: Role
    is_active: bool = True

    project_memberships: List["ProjectMember"] = Relationship(
        back_populates="user"
    )

    assigned_tasks: List["Task"] = Relationship(
        back_populates="assignee"
    )

    comments: list["Comment"] = Relationship(back_populates="author")

