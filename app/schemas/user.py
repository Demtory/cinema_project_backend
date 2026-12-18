from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class UserRole(str, Enum):
    USER = "user"
    ADMIN = "admin"


def _validate_bcrypt_length(value: str | None) -> str | None:
    if value is not None and len(value.encode("utf-8")) > 72:
        raise ValueError("Пароль не должен превышать 72 байта")
    return value


class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=100)
    email: EmailStr

    @field_validator("username", "email", mode="before")
    @classmethod
    def strip_fields(cls, value):
        if isinstance(value, str):
            return value.strip()
        return value


class UserCreate(UserBase):
    password: str = Field(..., min_length=6, max_length=72)

    @field_validator("password")
    @classmethod
    def check_password_bytes(cls, value: str) -> str:
        _validate_bcrypt_length(value)
        return value


class UserUpdate(UserBase):
    password: str | None = Field(default=None, min_length=6, max_length=72)
    role: UserRole | None = None

    @field_validator("password")
    @classmethod
    def check_password_bytes(cls, value: str | None) -> str | None:
        return _validate_bcrypt_length(value)


class UserResponse(UserBase):
    id: int
    role: UserRole
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
