from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.exceptions import BusinessError
from app.models.user import User
from sqlalchemy.orm import joinedload, selectinload
from app.models.subscription_request import SubscriptionRequest


class SubscriptionRequestRepository:

    def __init__(self, db: AsyncSession):
        self.db = db

    async def lock_user(self, user_id: int) -> None:
        """Serialize one user's requests, so two at once can't both pass the
        'one pending request' check."""
        await self.db.execute(select(User.id).where(User.id == user_id).with_for_update())

    async def create(self, **fields) -> SubscriptionRequest:
        req = SubscriptionRequest(**fields)
        self.db.add(req)
        try:
            await self.db.commit()
        except IntegrityError:
            # another request with the same transaction ID won the race
            await self.db.rollback()
            raise BusinessError("এই Transaction ID আগেই ব্যবহার করা হয়েছে।")
        await self.db.refresh(req)
        return req

    async def list_for_user(self, user_id: int) -> list[SubscriptionRequest]:
        result = await self.db.execute(
            select(SubscriptionRequest)
            .where(SubscriptionRequest.user_id == user_id)
            .order_by(SubscriptionRequest.created_at.desc())
        )
        return result.scalars().all()

    async def get_pending_for_user(self, user_id: int) -> SubscriptionRequest | None:
        result = await self.db.execute(
            select(SubscriptionRequest).where(
                SubscriptionRequest.user_id == user_id,
                SubscriptionRequest.status == "pending",
            )
        )
        return result.scalars().first()

    async def transaction_id_exists(self, transaction_id: str) -> bool:
        result = await self.db.execute(
            select(SubscriptionRequest.id).where(
                SubscriptionRequest.transaction_id == transaction_id,
                SubscriptionRequest.status != "rejected",
            )
        )
        return result.first() is not None

    async def list_all(self, status: str | None = None) -> list[SubscriptionRequest]:
        # joined: one round trip instead of two (each costs ~0.4s to the Supabase DB)
        query = select(SubscriptionRequest).options(joinedload(SubscriptionRequest.user, innerjoin=True))
        if status:
            query = query.where(SubscriptionRequest.status == status)
        result = await self.db.execute(query.order_by(SubscriptionRequest.created_at.desc()))
        return result.scalars().all()

    async def get_for_update(self, request_id: int) -> SubscriptionRequest | None:
        result = await self.db.execute(
            select(SubscriptionRequest)
            .options(selectinload(SubscriptionRequest.user))
            .where(SubscriptionRequest.id == request_id)
            .with_for_update()
        )
        return result.scalar_one_or_none()

    async def count_pending(self) -> int:
        result = await self.db.execute(
            select(func.count()).select_from(SubscriptionRequest).where(SubscriptionRequest.status == "pending")
        )
        return result.scalar_one()
