from typing import Optional
from enum import Enum

from sqlmodel import SQLModel, Field, Relationship



class TaskStatus(str, Enum):
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"


class Task(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    description: Optional[str] = None
    status: TaskStatus = TaskStatus.TODO

    project_id: int = Field(foreign_key="project.id")
    assignee_id: Optional[int] = Field(default=None, foreign_key="user.id")

    project: "Project" = Relationship(back_populates="tasks")
    assignee: Optional["User"] = Relationship(back_populates="assigned_tasks")

    comments: list["Comment"] = Relationship(back_populates="task")

    # version: int = Field(default=1, nullable=False)
