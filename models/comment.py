from sqlmodel import SQLModel, Field, Relationship
from typing import Optional
from datetime import datetime


class Comment(SQLModel, table=True):
    __tablename__ = "comments"

    id: Optional[int] = Field(default=None, primary_key=True)
    content: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

    task_id: int = Field(foreign_key="task.id", nullable=False)
    author_id: int = Field(foreign_key="user.id", nullable=False)

    task: "Task" = Relationship(back_populates="comments")
    author: "User" = Relationship(back_populates="comments")
