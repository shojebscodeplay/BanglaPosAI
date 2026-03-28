from fastapi import Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.core.security import decode_access_token
from app.core.exceptions import Unauthorized
from app.repositories.user import UserRepository
from app.services.auth import AuthService

security = HTTPBearer()

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db)
):
    token = credentials.credentials
    payload = decode_access_token(token)
    if not payload:
        raise Unauthorized()
    
    user_id = payload.get("user_id")
    if not user_id:
        raise Unauthorized()
    
    repo = UserRepository(db)
    service = AuthService(repo)
    user = await service.get_current_user(user_id)

    from datetime import datetime
    from app.core.exceptions import SubscriptionExpired
    now = datetime.utcnow()
    trial_ok = user.trial_ends and user.trial_ends > now
    sub_ok = user.sub_ends and user.sub_ends > now
    if not trial_ok and not sub_ok:
        raise SubscriptionExpired()

    return user