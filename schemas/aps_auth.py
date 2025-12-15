from pydantic import BaseModel, EmailStr
from typing import Optional
from models.aps_user import UserRole


class LoginRequest(BaseModel):
    """Login request schema"""
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    """Token response schema"""
    access_token: str
    token_type: str = "bearer"
    user: dict


class TokenData(BaseModel):
    """Token data schema - JWT payload"""
    user_id: int
    email: str
    role: UserRole
    is_demo: bool = False


class DemoUserRequest(BaseModel):
    """Demo user creation request"""
    full_name: Optional[str] = "Demo User"
    role: UserRole = UserRole.DEMO


class DemoUserResponse(BaseModel):
    """Demo user creation response"""
    email: str
    password: str
    role: UserRole  # Plain password for demo user
    expires_at: str
    message: str