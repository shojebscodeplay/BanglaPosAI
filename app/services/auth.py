from datetime import datetime
from app.repositories.user import UserRepository
from app.schemas.user import RegisterRequest, LoginRequest, TokenResponse
from app.core.security import verify_password, create_access_token
from app.core.exceptions import BusinessError, Unauthorized, SubscriptionExpired, InvalidCredentials, UserNotFound

class AuthService:

    def __init__(self, repo: UserRepository):
        self.repo = repo

    async def register(self, data: RegisterRequest):
        # একই phone আছে কিনা check
        existing = await self.repo.get_by_phone(data.phone)
        if existing:
            raise BusinessError("এই phone number দিয়ে আগেই account আছে।")
        
        user = await self.repo.create(data)
        return user

    async def login(self, data: LoginRequest) -> TokenResponse:
        # User আছে কিনা check
        user = await self.repo.get_by_phone(data.phone)
        if not user:
            raise UserNotFound()        # আগে Unauthorized ছিল

        if not verify_password(data.password, user.password_hash):
            raise InvalidCredentials()
        # Subscription check
        now = datetime.utcnow()
        trial_ok = user.trial_ends and user.trial_ends > now
        sub_ok = user.sub_ends and user.sub_ends > now
        if not trial_ok and not sub_ok:
            raise SubscriptionExpired()

        # Token বানাও
        token = create_access_token({"user_id": user.id})
        return TokenResponse(access_token=token)

    async def get_current_user(self, user_id: int):
        user = await self.repo.get_by_id(user_id)
        if not user:
            raise Unauthorized()
        return user