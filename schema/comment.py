from datetime import datetime
from pydantic import BaseModel


class CommentCreate(BaseModel):
    content: str


class CommentRead(BaseModel):
    id: int
    content: str
    created_at: datetime
    author_id: int

    class Config:
        from_attributes = True
