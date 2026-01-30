from sqlmodel import SQLModel, Field, Relationship
from typing import Optional


class ProjectMember(SQLModel, table=True):
    __tablename__ = "project_members"

    id: Optional[int] =Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    project_id: int = Field(foreign_key="project.id")

    user: "User" = Relationship(back_populates="project_memberships")
    project: "Project" = Relationship(back_populates="members")
