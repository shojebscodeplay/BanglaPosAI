from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.dependencies import get_current_user, get_real_user
from app.repositories.subscription import SubscriptionRequestRepository
from app.schemas.subscription import SubscriptionInfo, SubscriptionRequestCreate, SubscriptionRequestResponse
from app.services.subscription import SubscriptionService

# get_current_user (not get_active_user): expired shops must reach these to renew.
router = APIRouter(prefix="/api/subscription", tags=["Subscription"])


def get_service(db: AsyncSession = Depends(get_db)) -> SubscriptionService:
    return SubscriptionService(SubscriptionRequestRepository(db))


@router.get("/", response_model=SubscriptionInfo)
async def subscription_info(service=Depends(get_service), current_user=Depends(get_current_user)):
    return await service.info(current_user)


@router.get("/requests", response_model=List[SubscriptionRequestResponse])
async def my_requests(service=Depends(get_service), current_user=Depends(get_current_user)):
    return await service.my_requests(current_user)


@router.post("/requests", response_model=SubscriptionRequestResponse)
async def create_request(
    data: SubscriptionRequestCreate,
    service=Depends(get_service),
    current_user=Depends(get_real_user),
):
    return await service.create_request(current_user, data)
