from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Index, text
from sqlalchemy.orm import relationship
from app.database import Base
from app.core.timeutil import utcnow


class SubscriptionRequest(Base):
    """A shop's renewal request: they pay by bKash/Nagad and submit the
    transaction ID; an admin checks it and approves or rejects."""
    __tablename__ = "subscription_requests"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    plan_months = Column(Integer, nullable=False)
    amount = Column(Integer, nullable=False)              # taka, fixed at request time
    method = Column(String(20), nullable=False)           # bkash | nagad
    transaction_id = Column(String(40), nullable=False)
    payer_phone = Column(String(20), nullable=False)
    status = Column(String(20), nullable=False, default="pending", index=True)  # pending | approved | rejected
    admin_note = Column(String(255), nullable=True)
    created_at = Column(DateTime, nullable=False, default=utcnow)
    reviewed_at = Column(DateTime, nullable=True)
    reviewed_by = Column(Integer, ForeignKey("users.id"), nullable=True)

    user = relationship("User", foreign_keys=[user_id])

    __table_args__ = (
        # A transaction ID can be used once — but a rejected request frees it,
        # so the shop can resubmit the same payment (e.g. money arrived late).
        Index(
            "uq_subscription_requests_trx_not_rejected", "transaction_id",
            unique=True, postgresql_where=text("status <> 'rejected'"),
        ),
    )
