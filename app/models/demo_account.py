from sqlalchemy import Column, Integer, DateTime, ForeignKey
from app.database import Base
from app.core.timeutil import utcnow


class DemoAccount(Base):
    """Marks a user as a throwaway demo shop, deleted after DEMO_TTL_HOURS."""
    __tablename__ = "demo_accounts"

    user_id = Column(Integer, ForeignKey("users.id"), primary_key=True)
    created_at = Column(DateTime, nullable=False, default=utcnow, index=True)
