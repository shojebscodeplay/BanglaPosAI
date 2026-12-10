import re
from datetime import datetime
from typing import Literal, Optional
from pydantic import BaseModel, ConfigDict, Field, field_validator


class Plan(BaseModel):
    months: int
    days: int
    price: int


class SubscriptionInfo(BaseModel):
    active: bool
    expires_at: Optional[datetime]
    payment_number: str
    plans: list[Plan]
    pending_request: Optional["SubscriptionRequestResponse"] = None


class SubscriptionRequestCreate(BaseModel):
    plan_months: Literal[1, 6, 12]
    method: Literal["bkash", "nagad"]
    transaction_id: str = Field(min_length=6, max_length=40)
    payer_phone: str

    @field_validator("transaction_id")
    def clean_trx(cls, v):
        v = v.strip().upper()
        if not re.fullmatch(r"[A-Z0-9]{6,40}", v):
            raise ValueError("সঠিক Transaction ID দিন (শুধু ইংরেজি অক্ষর ও সংখ্যা)")
        return v

    @field_validator("payer_phone")
    def clean_phone(cls, v):
        v = v.strip()
        if not re.fullmatch(r"01\d{9}", v):
            raise ValueError("যে নম্বর থেকে টাকা পাঠিয়েছেন সেটা সঠিকভাবে দিন")
        return v


class SubscriptionRequestResponse(BaseModel):
    id: int
    plan_months: int
    amount: int
    method: str
    transaction_id: str
    payer_phone: str
    status: str
    admin_note: Optional[str]
    created_at: datetime
    reviewed_at: Optional[datetime]

    model_config = ConfigDict(from_attributes=True)


SubscriptionInfo.model_rebuild()
