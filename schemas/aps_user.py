from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime
from models.aps_user import UserRole


class UserBase(BaseModel):
    """Base user schema"""
    email: EmailStr
    full_name: Optional[str] = None


class UserCreate(UserBase):
    """User creation schema"""
    password: str = Field(..., min_length=8)
    role: UserRole = UserRole.CONSUMER


class UserResponse(UserBase):
    """User response schema"""
    id: int
    role: UserRole
    is_active: bool
    is_verified: bool
    is_demo: bool
    demo_expires_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True


class UserInDB(UserBase):
    """User in database schema"""
    id: int
    hashed_password: str
    role: UserRole
    is_active: bool
    is_demo: bool
    demo_expires_at: Optional[datetime] = None

    class Config:
        from_attributes = True