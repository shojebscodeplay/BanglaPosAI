from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field
from app.schemas.subscription import SubscriptionRequestResponse


class AdminStats(BaseModel):
    total_shops: int
    active_shops: int
    expired_shops: int
    disabled_shops: int
    pending_subscription_requests: int
    pending_password_resets: int


class ShopSummary(BaseModel):
    id: int
    shop_name: str
    owner_name: str
    phone: str
    is_active: bool
    is_admin: bool
    trial_ends: Optional[datetime]
    sub_ends: Optional[datetime]
    expires_at: Optional[datetime]
    subscription_active: bool
    created_at: Optional[datetime]


class ShopRef(BaseModel):
    id: int
    shop_name: str
    owner_name: str
    phone: str

    model_config = ConfigDict(from_attributes=True)


class AdminSubscriptionRequest(SubscriptionRequestResponse):
    user: ShopRef


class AdminPasswordReset(BaseModel):
    id: int
    status: str
    created_at: datetime
    resolved_at: Optional[datetime]
    user: ShopRef

    model_config = ConfigDict(from_attributes=True)


class ExtendRequest(BaseModel):
    days: int = Field(ge=1, le=3650)


class ShopUpdate(BaseModel):
    is_active: bool


class ReviewNote(BaseModel):
    note: Optional[str] = Field(default=None, max_length=255)


class TempPasswordResponse(BaseModel):
    phone: str
    temp_password: str
    message: str
