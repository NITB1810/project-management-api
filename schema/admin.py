from pydantic import BaseModel, EmailStr
from utils.roles import Role


class AdminCreateUser(BaseModel):
    email: EmailStr
    password: str
    role: Role


class AdminUpdateUser(BaseModel):
    email: EmailStr | None = None
    is_active: bool | None = None


class AdminChangeRole(BaseModel):
    role: Role

class AdminReadUser(BaseModel):
    id: int
    email: EmailStr
    role: Role
    is_active: bool

