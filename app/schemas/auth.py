from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from ..models.enums import UserRoleEnum

class UserBase(BaseModel):
    email: EmailStr
    role: UserRoleEnum

class UserCreate(UserBase):
    password: str = Field(..., min_length=12, description="Password must be at least 12 characters long")

class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1, description="User password")

class Token(BaseModel):
    access_token: str
    token_type: str
    user_id: int
    role: UserRoleEnum

class TokenData(BaseModel):
    email: Optional[str] = None
    role: Optional[UserRoleEnum] = None
    user_id: Optional[int] = None