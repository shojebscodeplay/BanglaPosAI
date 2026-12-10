"""Subscription rules shared by auth, the shop panel and the admin panel."""
from datetime import datetime, timedelta
from app.core.config import settings
from app.core.timeutil import utcnow

PLAN_DAYS = {1: 30, 6: 180, 12: 365}


def expires_at(user) -> datetime | None:
    """The later of trial end and paid subscription end."""
    dates = [d for d in (user.trial_ends, user.sub_ends) if d]
    return max(dates) if dates else None


def is_admin(user) -> bool:
    return user.phone in settings.admin_phones


def is_subscription_active(user) -> bool:
    end = expires_at(user)
    return end is not None and end > utcnow()


def extend_subscription(user, days: int) -> datetime:
    """Add days counted from the current expiry, or from now if already expired,
    so renewing early never loses days."""
    base = max(expires_at(user) or utcnow(), utcnow())
    user.sub_ends = base + timedelta(days=days)
    return user.sub_ends
