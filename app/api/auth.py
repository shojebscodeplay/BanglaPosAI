from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.repositories.user import UserRepository
from app.services.auth import AuthService
from app.schemas.user import RegisterRequest, LoginRequest, TokenResponse, UserResponse
from app.dependencies import get_current_user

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

