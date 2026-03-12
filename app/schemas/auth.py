from datetime import datetime

from pydantic import BaseModel, EmailStr, Field

from app.schemas.common import ORMModel


class RegisterRequest(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: EmailStr
    phone: str | None = Field(default=None, max_length=20)
    password: str = Field(min_length=6, max_length=64)


class LoginRequest(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=6, max_length=64)


class TokenData(BaseModel):
    access_token: str
    token_type: str = "bearer"


class SessionUser(ORMModel):
    id: int
    username: str
    role: str


class LoginOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: SessionUser


class RegisterOut(BaseModel):
    id: int
    username: str
    email: EmailStr
    role: str


class ChangePasswordRequest(BaseModel):
    old_password: str = Field(min_length=6, max_length=64)
    new_password: str = Field(min_length=6, max_length=64)


class AuthAuditItem(BaseModel):
    username: str
    ip: str | None = None
    success: bool
    created_at: datetime
