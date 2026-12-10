from app.core.config import settings
from app.core.exceptions import BusinessError
from app.core.subscription import PLAN_DAYS, expires_at, is_subscription_active
from app.repositories.subscription import SubscriptionRequestRepository
from app.schemas.subscription import (
    Plan, SubscriptionInfo, SubscriptionRequestCreate, SubscriptionRequestResponse,
)


def list_plans() -> list[Plan]:
    return [Plan(months=m, days=PLAN_DAYS[m], price=p) for m, p in settings.plan_prices.items()]


class SubscriptionService:

    def __init__(self, repo: SubscriptionRequestRepository):
        self.repo = repo

    async def info(self, user) -> SubscriptionInfo:
        pending = await self.repo.get_pending_for_user(user.id)
        return SubscriptionInfo(
            active=is_subscription_active(user),
            expires_at=expires_at(user),
            payment_number=settings.PAYMENT_NUMBER,
            plans=list_plans(),
            pending_request=SubscriptionRequestResponse.model_validate(pending) if pending else None,
        )

    async def create_request(self, user, data: SubscriptionRequestCreate):
        await self.repo.lock_user(user.id)
        if await self.repo.get_pending_for_user(user.id):
            raise BusinessError("আপনার একটা অনুরোধ ইতিমধ্যে অপেক্ষায় আছে। Admin সেটা দেখার পর আবার পাঠাতে পারবেন।")
        if await self.repo.transaction_id_exists(data.transaction_id):
            raise BusinessError("এই Transaction ID আগেই ব্যবহার করা হয়েছে।")
        return await self.repo.create(
            user_id=user.id,
            plan_months=data.plan_months,
            amount=settings.plan_prices[data.plan_months],
            method=data.method,
            transaction_id=data.transaction_id,
            payer_phone=data.payer_phone,
        )

    async def my_requests(self, user):
        return await self.repo.list_for_user(user.id)
