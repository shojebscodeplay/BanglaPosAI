from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.user import User
from app.schemas.user import RegisterRequest
from app.core.security import hash_password
from datetime import datetime, timedelta
from app.core.config import settings

class UserRepository:

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, data: RegisterRequest) -> User:
        trial_ends = datetime.utcnow() + timedelta(days=settings.TRIAL_DAYS)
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

    async def get_by_id(self, user_id: int) -> User | None:
        result = await self.db.execute(
            select(User).where(User.id == user_id)
        )
        return result.scalar_one_or_none()