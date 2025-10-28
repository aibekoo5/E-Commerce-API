from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field, field_validator
from enum import Enum

from core.security import ensure_password_complexity

class UserRole(str, Enum):
    ADMIN = "admin"
    USER = "user"

class UserBase(BaseModel):
    email: EmailStr
    username: str

class UserCreate(UserBase):
    password: str = Field(..., min_length=1)

    @field_validator('password')
    def validate_password(cls, v: str) -> str:
        try:
            return ensure_password_complexity(v)
        except ValueError as e:
            raise ValueError(str(e)) from e


class UserUpdate(BaseModel):
    email: Optional[str] = None
    password: Optional[str] = None

class UserInDB(UserBase):
    id: int
    is_active: bool
    role: UserRole
    created_at: datetime
    updated_at: datetime
    profile_picture: Optional[str] = None

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None

class PasswordResetRequest(BaseModel):
    email: EmailStr


class PasswordReset(BaseModel):
    token: str
    new_password: str = Field(..., min_length=1)

    @field_validator('new_password')
    def validate_password(cls, v: str) -> str:
        try:
            return ensure_password_complexity(v)
        except ValueError as e:
            raise ValueError(str(e)) from e