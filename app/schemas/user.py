from datetime import datetime

from pydantic import BaseModel, EmailStr, Field

from app.schemas.common import ORMModel, PaginationParams
from app.utils.enums import RoleType


class UserBase(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: EmailStr
    phone: str | None = Field(default=None, max_length=20)
    is_active: bool = True


class UserUpdateRequest(BaseModel):
    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=20)
    is_active: bool | None = None


class UserRoleUpdateRequest(BaseModel):
    role_name: RoleType


class UserQueryParams(PaginationParams):
    keyword: str | None = None
    role_name: RoleType | None = None
    is_active: bool | None = None


class RoleOut(ORMModel):
    id: int
    name: str
    description: str | None = None


class UserOut(ORMModel):
    id: int
    username: str
    email: EmailStr
    phone: str | None = None
    is_active: bool
    role: RoleOut
    created_at: datetime
    updated_at: datetime


class UserSimpleOut(BaseModel):
    id: int
    username: str
    role: str
