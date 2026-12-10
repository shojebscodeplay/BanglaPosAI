import secrets
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.exceptions import BusinessError, NotFound
from app.core.security import hash_password
from app.core.subscription import PLAN_DAYS, expires_at, extend_subscription, is_admin, is_subscription_active
from app.core.timeutil import utcnow
from app.repositories.user import UserRepository
from app.repositories.subscription import SubscriptionRequestRepository
from app.repositories.password_reset import PasswordResetRepository
from app.schemas.admin import AdminStats, ShopSummary, TempPasswordResponse

# No look-alike characters (0/O, 1/l/I) — the password is read out over the phone.
_TEMP_ALPHABET = "abcdefghjkmnpqrstuvwxyz23456789"


def _temp_password(length: int = 8) -> str:
    return "".join(secrets.choice(_TEMP_ALPHABET) for _ in range(length))


def shop_summary(user) -> ShopSummary:
    return ShopSummary(
        id=user.id, shop_name=user.shop_name, owner_name=user.owner_name, phone=user.phone,
        is_active=user.is_active, is_admin=is_admin(user),
        trial_ends=user.trial_ends, sub_ends=user.sub_ends,
        expires_at=expires_at(user),
        # admins keep full access whatever their expiry date
        subscription_active=is_subscription_active(user) or is_admin(user),
        created_at=user.created_at,
    )


class AdminService:

    def __init__(self, db: AsyncSession):
        self.db = db
        self.users = UserRepository(db)
        self.subs = SubscriptionRequestRepository(db)
        self.resets = PasswordResetRepository(db)

    async def _get_user(self, user_id: int, for_update: bool = False):
        user = await self.users.get_by_id(user_id, for_update=for_update)
        if not user:
            raise NotFound("দোকান")
        return user

    @staticmethod
    def _not_other_admin(admin, user):
        if user.id != admin.id and is_admin(user):
            raise BusinessError("অন্য admin-এর account পরিবর্তন করা যাবে না।")

    async def stats(self) -> AdminStats:
        return AdminStats(
            **await self.users.counts(),
            pending_subscription_requests=await self.subs.count_pending(),
            pending_password_resets=await self.resets.count_pending(),
        )

    async def list_shops(self, q: str | None):
        return [shop_summary(u) for u in await self.users.search(q)]

    async def extend(self, admin, user_id: int, days: int):
        user = await self._get_user(user_id, for_update=True)
        self._not_other_admin(admin, user)
        extend_subscription(user, days)
        return shop_summary(await self.users.save(user))

    async def set_active(self, admin, user_id: int, is_active: bool):
        user = await self._get_user(user_id)
        if user.id == admin.id and not is_active:
            raise BusinessError("নিজের account বন্ধ করা যাবে না।")
        self._not_other_admin(admin, user)
        user.is_active = is_active
        return shop_summary(await self.users.save(user))

    async def reset_password(self, admin, user_id: int) -> TempPasswordResponse:
        user = await self._get_user(user_id, for_update=True)
        self._not_other_admin(admin, user)
        temp = _temp_password()
        user.password_hash = hash_password(temp)
        await self.resets.close_pending_for_user(user.id, admin.id, status="resolved")
        await self.users.save(user)
        return TempPasswordResponse(
            phone=user.phone,
            temp_password=temp,
            message="এই অস্থায়ী পাসওয়ার্ড দোকানদারকে জানান। Login করে সেটিংস থেকে বদলে নিতে বলুন। এটা আর দেখানো হবে না।",
        )

    async def list_subscription_requests(self, status: str | None):
        return await self.subs.list_all(status)

    async def review_subscription_request(self, admin, request_id: int, approve: bool, note: str | None):
        req = await self.subs.get_for_update(request_id)
        if not req:
            raise NotFound("অনুরোধ")
        if req.status != "pending":
            raise BusinessError("এই অনুরোধ আগেই দেখা হয়েছে।")
        if approve:
            user = await self._get_user(req.user_id, for_update=True)
            extend_subscription(user, PLAN_DAYS[req.plan_months])
        req.status = "approved" if approve else "rejected"
        req.admin_note = note
        req.reviewed_at = utcnow()
        req.reviewed_by = admin.id
        await self.db.commit()
        return req

    async def list_password_resets(self, status: str | None):
        return await self.resets.list_all(status)

    async def resolve_password_reset(self, admin, request_id: int) -> TempPasswordResponse:
        req = await self.resets.get_for_update(request_id)
        if not req:
            raise NotFound("অনুরোধ")
        if req.status != "pending":
            raise BusinessError("এই অনুরোধ আগেই সমাধান হয়েছে।")
        return await self.reset_password(admin, req.user_id)

    async def dismiss_password_reset(self, admin, request_id: int):
        req = await self.resets.get_for_update(request_id)
        if not req:
            raise NotFound("অনুরোধ")
        if req.status != "pending":
            raise BusinessError("এই অনুরোধ আগেই সমাধান হয়েছে।")
        req.status = "dismissed"
        req.resolved_at = utcnow()
        req.resolved_by = admin.id
        await self.db.commit()
        return {"message": "অনুরোধ বাতিল করা হয়েছে।"}
