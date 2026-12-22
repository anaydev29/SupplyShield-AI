"""Pydantic schemas for organization-scoped user provisioning."""

from pydantic import BaseModel, EmailStr, Field

from app.db.enums import UserRole


class CreateUserRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=160)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    role: UserRole


class UpdateUserRoleRequest(BaseModel):
    role: UserRole


class UpdateUserStatusRequest(BaseModel):
    is_active: bool
