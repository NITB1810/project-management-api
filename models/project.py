from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List


class Project(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    description: Optional[str] = None
    

    members: List["ProjectMember"] = Relationship(
        back_populates="project"
    )

    tasks: List["Task"] = Relationship(
        back_populates="project"
    )


