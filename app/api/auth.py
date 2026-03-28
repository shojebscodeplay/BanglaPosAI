from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.repositories.user import UserRepository
from app.services.auth import AuthService
from app.schemas.user import RegisterRequest, LoginRequest, TokenResponse, UserResponse
from app.dependencies import get_current_user
from datetime import datetime
router = APIRouter(prefix="/api/auth", tags=["Authentication"])

@router.post("/register", response_model=UserResponse)
async def register(
    data: RegisterRequest,
    db: AsyncSession = Depends(get_db)
):
    repo = UserRepository(db)
    service = AuthService(repo)
    return await service.register(data)

@router.post("/login", response_model=TokenResponse)
async def login(
    data: LoginRequest,
    db: AsyncSession = Depends(get_db)
):
    repo = UserRepository(db)
    service = AuthService(repo)
    return await service.login(data)

@router.get("/me", response_model=UserResponse)
async def me(current_user = Depends(get_current_user)):
    return current_user

@router.post("/activate/{phone}")
async def activate_subscription(
    phone: str,
    db: AsyncSession = Depends(get_db)
):
    repo = UserRepository(db)
    user = await repo.get_by_phone(phone)
    if not user:
        from app.core.exceptions import NotFound
        raise NotFound("User")
    
    from datetime import timedelta
    user.sub_ends = datetime.utcnow() + timedelta(days=30)
    await db.commit()
    return {"message": f"{user.owner_name} এর subscription 30 দিন activate হয়েছে।"}