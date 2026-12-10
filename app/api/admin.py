from typing import List, Literal, Optional
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.dependencies import get_admin_user
from app.schemas.admin import (
    AdminStats, ShopSummary, AdminSubscriptionRequest, AdminPasswordReset,
    ExtendRequest, ShopUpdate, ReviewNote, TempPasswordResponse,
)
from app.services.admin import AdminService

router = APIRouter(prefix="/api/admin", tags=["Admin"])


def get_service(db: AsyncSession = Depends(get_db)) -> AdminService:
    return AdminService(db)


@router.get("/stats", response_model=AdminStats)
async def stats(service=Depends(get_service), admin=Depends(get_admin_user)):
    return await service.stats()


# ---- Shops ----

@router.get("/shops", response_model=List[ShopSummary])
async def list_shops(q: Optional[str] = None, service=Depends(get_service), admin=Depends(get_admin_user)):
    return await service.list_shops(q)


@router.post("/shops/{user_id}/extend", response_model=ShopSummary)
async def extend_shop(user_id: int, data: ExtendRequest, service=Depends(get_service), admin=Depends(get_admin_user)):
    return await service.extend(admin, user_id, data.days)


@router.patch("/shops/{user_id}", response_model=ShopSummary)
async def update_shop(user_id: int, data: ShopUpdate, service=Depends(get_service), admin=Depends(get_admin_user)):
    return await service.set_active(admin, user_id, data.is_active)


@router.post("/shops/{user_id}/reset-password", response_model=TempPasswordResponse)
async def reset_shop_password(user_id: int, service=Depends(get_service), admin=Depends(get_admin_user)):
    return await service.reset_password(admin, user_id)


# ---- Subscription requests ----

Status = Optional[Literal["pending", "approved", "rejected"]]


@router.get("/subscription-requests", response_model=List[AdminSubscriptionRequest])
async def list_subscription_requests(status: Status = None, service=Depends(get_service), admin=Depends(get_admin_user)):
    return await service.list_subscription_requests(status)


@router.post("/subscription-requests/{request_id}/approve", response_model=AdminSubscriptionRequest)
async def approve_request(request_id: int, data: ReviewNote = ReviewNote(), service=Depends(get_service), admin=Depends(get_admin_user)):
    return await service.review_subscription_request(admin, request_id, True, data.note)


@router.post("/subscription-requests/{request_id}/reject", response_model=AdminSubscriptionRequest)
async def reject_request(request_id: int, data: ReviewNote = ReviewNote(), service=Depends(get_service), admin=Depends(get_admin_user)):
    return await service.review_subscription_request(admin, request_id, False, data.note)


# ---- Password reset requests ----

ResetStatus = Optional[Literal["pending", "resolved", "dismissed"]]


@router.get("/password-resets", response_model=List[AdminPasswordReset])
async def list_password_resets(status: ResetStatus = None, service=Depends(get_service), admin=Depends(get_admin_user)):
    return await service.list_password_resets(status)


@router.post("/password-resets/{request_id}/resolve", response_model=TempPasswordResponse)
async def resolve_password_reset(request_id: int, service=Depends(get_service), admin=Depends(get_admin_user)):
    return await service.resolve_password_reset(admin, request_id)


@router.post("/password-resets/{request_id}/dismiss")
async def dismiss_password_reset(request_id: int, service=Depends(get_service), admin=Depends(get_admin_user)):
    return await service.dismiss_password_reset(admin, request_id)
