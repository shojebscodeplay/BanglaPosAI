from sqlalchemy import select, func, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload, selectinload
from app.models.password_reset_request import PasswordResetRequest
from app.core.timeutil import utcnow


class PasswordResetRepository:

    def __init__(self, db: AsyncSession):
        self.db = db

    async def has_pending(self, user_id: int) -> bool:
        result = await self.db.execute(
            select(PasswordResetRequest.id).where(
                PasswordResetRequest.user_id == user_id,
                PasswordResetRequest.status == "pending",
            )
        )
        return result.first() is not None

    async def create(self, user_id: int) -> PasswordResetRequest:
        req = PasswordResetRequest(user_id=user_id)
        self.db.add(req)
        await self.db.commit()
        return req

    async def list_all(self, status: str | None = None) -> list[PasswordResetRequest]:
        # joined: one round trip instead of two (each costs ~0.4s to the Supabase DB)
        query = select(PasswordResetRequest).options(joinedload(PasswordResetRequest.user, innerjoin=True))
        if status:
            query = query.where(PasswordResetRequest.status == status)
        result = await self.db.execute(query.order_by(PasswordResetRequest.created_at.desc()))
        return result.scalars().all()

    async def get_for_update(self, request_id: int) -> PasswordResetRequest | None:
        # Locked, so two admins (or a double click) can't both resolve it.
        result = await self.db.execute(
            select(PasswordResetRequest)
            .options(selectinload(PasswordResetRequest.user))
            .where(PasswordResetRequest.id == request_id)
            .with_for_update()
        )
        return result.scalar_one_or_none()

    async def close_pending_for_user(self, user_id: int, admin_id: int, status: str = "resolved") -> None:
        await self.db.execute(
            update(PasswordResetRequest)
            .where(PasswordResetRequest.user_id == user_id, PasswordResetRequest.status == "pending")
            .values(status=status, resolved_at=utcnow(), resolved_by=admin_id)
        )

    async def count_pending(self) -> int:
        result = await self.db.execute(
            select(func.count()).select_from(PasswordResetRequest).where(PasswordResetRequest.status == "pending")
        )
        return result.scalar_one()
