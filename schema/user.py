from typing import Optional
from pydantic import BaseModel, EmailStr
from utils.roles import Role


class UserRead(BaseModel):
    id: int
    email: EmailStr
    role: Role
    is_active: bool


class UserCreate(BaseModel):
    email: EmailStr
    password: str
    role: Role

class UserUpdate(BaseModel):
    email: EmailStr | None = None
    password: Optional[str] | None = None
    role: Role | None = None
    is_active: bool | None = None
