"""
User Authentication Schemas
Pydantic models for user registration, login, and authentication
"""

import sys
import os

# Add parent directory to path for direct execution
if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from pydantic import BaseModel, Field, EmailStr
from datetime import datetime, timezone
from typing import Optional, List
from enum import Enum


class UserRole(str, Enum):
    """User role enumeration"""
    USER = "user"
    ADMIN = "admin"


# =====================
# REQUEST SCHEMAS
# =====================

class UserRegister(BaseModel):
    """Request schema for user registration"""
    email: EmailStr = Field(..., description="User email address")
    password: str = Field(..., min_length=8, max_length=128, description="Password (min 8 characters)")
    full_name: str = Field(..., min_length=2, max_length=100, description="User's full name")
    
    class Config:
        extra = "ignore"  # Ignore extra fields in request


class UserLogin(BaseModel):
    """Request schema for user login"""
    email: EmailStr = Field(..., description="User email address")
    password: str = Field(..., description="User password")


class TokenRefresh(BaseModel):
    """Request schema for token refresh"""
    refresh_token: str = Field(..., description="Refresh token")


class ForgotPassword(BaseModel):
    """Request schema for forgot password"""
    email: EmailStr = Field(..., description="User email address")


class ResetPassword(BaseModel):
    """Request schema for password reset"""
    token: str = Field(..., description="Password reset token")
    new_password: str = Field(..., min_length=8, description="New password (min 8 characters)")


# =====================
# RESPONSE SCHEMAS
# =====================

class UserResponse(BaseModel):
    """Response schema for user data"""
    id: str = Field(..., description="User ID")
    email: str = Field(..., description="User email")
    full_name: str = Field(..., description="User's full name")
    role: UserRole = Field(default=UserRole.USER, description="User role")
    is_active: bool = Field(default=True, description="Whether user is active")
    created_at: datetime = Field(..., description="Account creation timestamp")
    last_login: Optional[datetime] = Field(None, description="Last login timestamp")
    
    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    """Response schema for successful authentication"""
    access_token: str = Field(..., description="JWT access token")
    refresh_token: str = Field(..., description="JWT refresh token")
    token_type: str = Field(default="bearer", description="Token type")
    expires_in: int = Field(..., description="Token expiration time in seconds")
    user: Optional[UserResponse] = Field(None, description="User profile data")


class MessageResponse(BaseModel):
    """Generic message response"""
    message: str = Field(..., description="Response message")
    success: bool = Field(default=True, description="Success status")


# =====================
# HISTORY SCHEMAS
# =====================

class ScreeningHistoryResponse(BaseModel):
    """Response schema for screening history record"""
    id: str = Field(..., description="Record ID")
    user_id: str = Field(..., description="User ID who performed screening")
    job_description: str = Field(..., description="Job description used")
    resume_text_hash: str = Field(..., description="Hash of resume text for reference")
    final_score: float = Field(..., description="Final screening score")
    shortlist: bool = Field(..., description="Whether candidate was shortlisted")
    decision: str = Field(..., description="Screening decision")
    matched_skills: List[str] = Field(default_factory=list, description="Matched skills")
    missing_skills: List[str] = Field(default_factory=list, description="Missing skills")
    created_at: datetime = Field(..., description="Screening timestamp")
    
    class Config:
        from_attributes = True


class UserHistoryResponse(BaseModel):
    """Response schema for user's screening history"""
    user: UserResponse = Field(..., description="User information")
    total_screenings: int = Field(..., description="Total number of screenings")
    screenings: List[ScreeningHistoryResponse] = Field(
        default_factory=list, 
        description="List of screening records (max 3)"
    )


# =====================
# DATABASE MODELS (for internal use)
# =====================

class UserInDB(BaseModel):
    """User model for database storage"""
    id: str = Field(..., description="User ID")
    email: str = Field(..., description="User email")
    hashed_password: str = Field(..., description="Hashed password")
    full_name: str = Field(..., description="User's full name")
    role: UserRole = Field(default=UserRole.USER, description="User role")
    is_active: bool = Field(default=True, description="Whether user is active")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), description="Account creation timestamp")
    last_login: Optional[datetime] = Field(None, description="Last login timestamp")
    
    class Config:
        from_attributes = True


class ScreeningHistoryInDB(BaseModel):
    """Screening history model for database storage"""
    id: str = Field(..., description="Record ID")
    user_id: str = Field(..., description="User ID who performed screening")
    job_description: str = Field(..., description="Job description used")
    resume_text_hash: str = Field(..., description="Hash of resume text for reference")
    final_score: float = Field(..., description="Final screening score")
    shortlist: bool = Field(..., description="Whether candidate was shortlisted")
    decision: str = Field(..., description="Screening decision")
    matched_skills: List[str] = Field(default_factory=list, description="Matched skills")
    missing_skills: List[str] = Field(default_factory=list, description="Missing skills")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), description="Screening timestamp")
    
    class Config:
        from_attributes = True


class PasswordResetInDB(BaseModel):
    """Password reset token model for database storage"""
    id: str = Field(..., description="Record ID")
    user_id: str = Field(..., description="User ID")
    token: str = Field(..., description="Reset token")
    expires_at: datetime = Field(..., description="Token expiration time")
    used: bool = Field(default=False, description="Whether token has been used")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), description="Creation timestamp")
    
    class Config:
        from_attributes = True

