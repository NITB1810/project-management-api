from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime


class ActivityLog(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    action: str
    actor_id: int
    entity_type: str
    entity_id: int
    timestamp: datetime = Field(default_factory=datetime.utcnow)
