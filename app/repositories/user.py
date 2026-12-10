from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_
from app.models.user import User
from app.models.demo_account import DemoAccount
from app.schemas.user import RegisterRequest
from app.core.security import hash_password
from app.core.timeutil import utcnow
from datetime import timedelta
from app.core.config import settings

class UserRepository:

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, data: RegisterRequest) -> User:
        trial_ends = utcnow() + timedelta(days=settings.TRIAL_DAYS)
        user = User(
            shop_name=data.shop_name,
            owner_name=data.owner_name,
            phone=data.phone,
            password_hash=hash_password(data.password),
            trial_ends=trial_ends
        )
        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)
        return user

    async def get_by_phone(self, phone: str) -> User | None:
        result = await self.db.execute(
            select(User).where(User.phone == phone)
        )
        return result.scalar_one_or_none()

    async def get_by_id(self, user_id: int, for_update: bool = False) -> User | None:
        query = select(User).where(User.id == user_id)
        if for_update:
            # populate_existing: if this user is already in the session (e.g.
            # loaded via a relationship), replace its values with the locked row.
            query = query.with_for_update().execution_options(populate_existing=True)
        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def search(self, q: str | None = None) -> list[User]:
        query = select(User).where(User.id.not_in(select(DemoAccount.user_id)))
        if q:
            like = f"%{q.strip()}%"
            query = query.where(or_(User.shop_name.ilike(like), User.owner_name.ilike(like), User.phone.ilike(like)))
        result = await self.db.execute(query.order_by(User.id.desc()))
        return result.scalars().all()

    async def counts(self) -> dict:
        now = utcnow()
        expiry = func.greatest(User.trial_ends, User.sub_ends)  # GREATEST ignores NULLs
        # admins keep access whatever their expiry date, so count them as active
        # (coalesce: a shop with no dates at all has no access, not NULL)
        has_access = or_(func.coalesce(expiry > now, False), User.phone.in_(settings.admin_phones))
        result = await self.db.execute(
            select(
                func.count(),
                func.count().filter(User.is_active == True, has_access),
                func.count().filter(User.is_active == True, ~has_access),
                func.count().filter(User.is_active == False),
            ).select_from(User).where(User.id.not_in(select(DemoAccount.user_id)))
        )
        total, active, expired, disabled = result.one()
        return {"total_shops": total, "active_shops": active, "expired_shops": expired, "disabled_shops": disabled}

    async def save(self, user: User) -> User:
        await self.db.commit()
        await self.db.refresh(user)
        return user
