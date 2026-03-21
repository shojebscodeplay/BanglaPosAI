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
        if not v.startswith('01') or len(v) != 11:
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

    class Config:
        from_attributes = True