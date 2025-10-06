from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, EmailStr


# Shared properties
class UserBase(BaseModel):
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    is_active: Optional[bool] = True
    role: Optional[str] = "patient"


# Properties to receive on user creation
class UserCreate(UserBase):
    email: EmailStr
    password: str
    role: str = "patient"


# Properties to receive on user update
class UserUpdate(UserBase):
    password: Optional[str] = None


# Properties to return via API
class User(UserBase):
    id: UUID
    email: EmailStr
    is_active: bool
    is_superuser: bool
    role: str
    mfa_enabled: bool
    created_at: datetime
    updated_at: datetime
    last_login_at: Optional[datetime] = None
    failed_login_attempts: int
    password_changed_at: datetime

    class Config:
        from_attributes = True


# Properties for user in database
class UserInDB(User):
    hashed_password: str
    mfa_secret: Optional[str] = None
    account_locked_until: Optional[datetime] = None