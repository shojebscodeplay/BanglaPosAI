from fastapi import Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.core.security import decode_access_token
from app.core.exceptions import Unauthorized, SubscriptionExpired, AccountDisabled, AdminOnly, DemoRestricted
from app.core.subscription import is_admin, is_subscription_active
from app.repositories.user import UserRepository
from app.services.auth import AuthService

security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db)
):
    """Logged in and not disabled. Subscription may be expired — used for
    profile, renewal requests and password change."""
    payload = decode_access_token(credentials.credentials)
    if not payload:
        raise Unauthorized()

    user_id = payload.get("user_id")
    if not user_id:
        raise Unauthorized()

    user = await AuthService(UserRepository(db)).get_current_user(user_id)
    if not user.is_active:
        raise AccountDisabled()
    user.is_demo = bool(payload.get("demo"))  # set by /api/auth/demo tokens
    return user


async def get_real_user(user=Depends(get_current_user)):
    """Blocks demo shops from account actions (password, payments)."""
    if user.is_demo:
        raise DemoRestricted()
    return user


async def get_active_user(user=Depends(get_current_user)):
    """Logged in with a running trial/subscription — required for shop features."""
    if not is_subscription_active(user) and not is_admin(user):
        raise SubscriptionExpired()
    return user


async def get_admin_user(user=Depends(get_current_user)):
    if not is_admin(user):
        raise AdminOnly()
    return user
