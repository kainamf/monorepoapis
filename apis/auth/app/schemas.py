from pydantic import BaseModel, EmailStr
from typing import Optional

class UserBase(BaseModel):
    name: str
    email: EmailStr

class UserCreate(UserBase):
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserRead(UserBase):
    id: int
    role: str
    created_at: Optional[str]

    class Config:
        orm_mode = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    user_id: int
    email: EmailStr
    role: str

class PasswordResetRequest(BaseModel):
    email: EmailStr

class PasswordResetTokenCreate(BaseModel):
    user_id: int
    token: str
    expires_at: str

class PasswordResetConfirm(BaseModel):
    token: str
    new_password: str

class LoginAttemptRead(BaseModel):
    email: EmailStr
    success: bool
    timestamp: str