import re
from pydantic import BaseModel, field_validator
from datetime import datetime
from typing import Optional

class RegisterRequest(BaseModel):
    shop_name: str
    owner_name: str
    phone: str
    password: str

    @field_validator('phone')
    def phone_must_be_valid(cls, v):
        v = v.strip()
        if not re.fullmatch(r'01\d{9}', v):
            raise ValueError('সঠিক phone number দিন')
        return v

    @field_validator('password')
    def password_must_be_strong(cls, v):
        if len(v) < 6:
            raise ValueError('password কমপক্ষে ৬ অক্ষরের হতে হবে')
        return v

class LoginRequest(BaseModel):
    phone: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"

class UserResponse(BaseModel):
    id: int
    shop_name: str
    owner_name: str
    phone: str
    is_active: bool
    trial_ends: Optional[datetime]
    sub_ends: Optional[datetime]
    is_admin: bool = False
    is_demo: bool = False
    subscription_active: bool = False
    expires_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ForgotPasswordRequest(BaseModel):
    phone: str


class ChangePasswordRequest(BaseModel):
    old_password: str
    new_password: str

    @field_validator('new_password')
    def password_must_be_strong(cls, v):
        if len(v) < 6:
            raise ValueError('password কমপক্ষে ৬ অক্ষরের হতে হবে')
        return v
