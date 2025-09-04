
from pydantic import BaseModel, EmailStr, field_serializer, ConfigDict
from typing import Optional, ClassVar
from datetime import datetime

class PasswordChange(BaseModel):
    old_password: str
    new_password: str

class UserBase(BaseModel):
    name: str
    email: EmailStr

class UserCreate(UserBase):
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str


from pydantic import field_serializer
class UserRead(UserBase):
    model_config: ClassVar = ConfigDict(from_attributes=True)
    id: int
    role: str
    created_at: datetime | None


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