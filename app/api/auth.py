from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.repositories.user import UserRepository
from app.repositories.password_reset import PasswordResetRepository
from app.services.auth import AuthService, user_profile
from app.schemas.user import (
    RegisterRequest, LoginRequest, TokenResponse, UserResponse,
    ForgotPasswordRequest, ChangePasswordRequest,
)
from app.dependencies import get_current_user, get_real_user
from app.services.demo import create_demo_shop

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


def get_service(db: AsyncSession = Depends(get_db)) -> AuthService:
    return AuthService(UserRepository(db))


@router.post("/register", response_model=UserResponse)
async def register(data: RegisterRequest, service: AuthService = Depends(get_service)):
    return await service.register(data)


@router.post("/login", response_model=TokenResponse)
async def login(data: LoginRequest, service: AuthService = Depends(get_service)):
    return await service.login(data)


@router.get("/me", response_model=UserResponse)
async def me(current_user=Depends(get_current_user)):
    return user_profile(current_user)


@router.post("/forgot-password")
async def forgot_password(
    data: ForgotPasswordRequest,
    service: AuthService = Depends(get_service),
    db: AsyncSession = Depends(get_db),
):
    return await service.forgot_password(data.phone, PasswordResetRepository(db))


@router.post("/change-password")
async def change_password(
    data: ChangePasswordRequest,
    service: AuthService = Depends(get_service),
    current_user=Depends(get_real_user),
):
    return await service.change_password(current_user, data)


def client_ip(request: Request) -> str:
    # Render sits behind Cloudflare, which puts the visitor's real IP here;
    # request.client is Render's proxy. Fall back to it locally.
    return request.headers.get("cf-connecting-ip") or (request.client.host if request.client else "unknown")


@router.post("/demo", response_model=TokenResponse)
async def demo_login(request: Request, db: AsyncSession = Depends(get_db)):
    """Fresh demo shop with sample data, for visitors who want to try the app."""
    return await create_demo_shop(db, client_ip(request))
