import re
from app.core.config import settings
from app.repositories.user import UserRepository
from app.repositories.password_reset import PasswordResetRepository
from app.schemas.user import RegisterRequest, LoginRequest, TokenResponse, UserResponse, ChangePasswordRequest
from app.core.security import verify_password, create_access_token, hash_password
from app.core.exceptions import BusinessError, Unauthorized, InvalidCredentials, UserNotFound, AccountDisabled
from app.core.subscription import expires_at, is_admin, is_subscription_active


def user_profile(user) -> UserResponse:
    profile = UserResponse.model_validate(user)
    return profile.model_copy(update={
        "is_admin": is_admin(user),
        "subscription_active": is_subscription_active(user),
        "expires_at": expires_at(user),
        "is_demo": getattr(user, "is_demo", False),
    })


class AuthService:

    def __init__(self, repo: UserRepository):
        self.repo = repo

    async def register(self, data: RegisterRequest):
        # Admin rights come from ADMIN_PHONES, and registration doesn't prove
        # who owns a number — so an admin number can't be registered publicly.
        # To add an admin: they register first, then add their number.
        if data.phone in settings.admin_phones:
            raise BusinessError("এই নম্বর দিয়ে রেজিস্ট্রেশন করা যাবে না।")
        # একই phone আছে কিনা check
        existing = await self.repo.get_by_phone(data.phone)
        if existing:
            raise BusinessError("এই phone number দিয়ে আগেই account আছে।")

        user = await self.repo.create(data)
        return user_profile(user)

    async def login(self, data: LoginRequest) -> TokenResponse:
        user = await self.repo.get_by_phone(data.phone.strip())
        if not user:
            raise UserNotFound()

        if not verify_password(data.password, user.password_hash):
            raise InvalidCredentials()

        if not user.is_active:
            raise AccountDisabled()

        # Expired subscriptions can still log in — they land on the renewal
        # page; shop features are blocked by get_active_user.
        token = create_access_token({"user_id": user.id})
        return TokenResponse(access_token=token)

    async def get_current_user(self, user_id: int):
        user = await self.repo.get_by_id(user_id)
        if not user:
            raise Unauthorized()
        return user

    async def change_password(self, user, data: ChangePasswordRequest) -> dict:
        if not verify_password(data.old_password, user.password_hash):
            raise BusinessError("বর্তমান পাসওয়ার্ড সঠিক নয়।")
        if data.old_password == data.new_password:
            raise BusinessError("নতুন পাসওয়ার্ড আগেরটা থেকে আলাদা হতে হবে।")
        user.password_hash = hash_password(data.new_password)
        await self.repo.save(user)
        return {"message": "পাসওয়ার্ড পরিবর্তন হয়েছে।"}

    async def forgot_password(self, phone: str, resets: PasswordResetRepository) -> dict:
        # Same answer whether or not the number has an account, so this can't
        # be used to find out who is registered.
        message = {"message": "অনুরোধ পাঠানো হয়েছে। Admin শীঘ্রই আপনার সাথে যোগাযোগ করে নতুন পাসওয়ার্ড জানাবেন।"}
        phone = phone.strip()
        if not re.fullmatch(r"01\d{9}", phone):
            raise BusinessError("সঠিক ফোন নম্বর দিন (01XXXXXXXXX)")
        user = await self.repo.get_by_phone(phone)
        if user:
            # lock the user so two requests at once can't both pass has_pending
            user = await self.repo.get_by_id(user.id, for_update=True)
        if user and user.is_active and not await resets.has_pending(user.id):
            await resets.create(user.id)
        return message
