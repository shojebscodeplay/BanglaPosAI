"""
Demo mode: every "Try demo" click gets its own throwaway shop with sample
products and two weeks of sales, so visitors can't spoil it for each other.
Demo shops expire after DEMO_TTL_HOURS and are deleted on the next demo login.
"""
import random
import secrets
import time
from collections import defaultdict, deque
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy import delete, func, insert, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.exceptions import BusinessError, NotFound
from app.core.security import create_access_token, hash_password
from app.core.timeutil import utcnow
from app.models.demo_account import DemoAccount
from app.models.password_reset_request import PasswordResetRequest
from app.models.product import Product
from app.models.sale import Sale, SaleItem
from app.models.subscription_request import SubscriptionRequest
from app.models.user import User
from app.schemas.user import TokenResponse

# name, buying price, selling price, current stock, unit
DEMO_PRODUCTS = [
    ("মিনিকেট চাল", 62, 70, 120, "কেজি"),
    ("মসুর ডাল", 105, 120, 45, "কেজি"),
    ("সয়াবিন তেল", 165, 180, 30, "লিটার"),
    ("চিনি", 118, 130, 3, "কেজি"),           # low stock
    ("আটা (২ কেজি)", 110, 125, 25, "প্যাকেট"),
    ("ডিম", 11, 13, 180, "টি"),
    ("লবণ", 35, 42, 40, "প্যাকেট"),
    ("চা পাতা (২০০ গ্রাম)", 95, 115, 4, "প্যাকেট"),  # low stock
    ("বিস্কুট", 18, 25, 60, "প্যাকেট"),
    ("পেঁয়াজ", 85, 100, 35, "কেজি"),
    ("আলু", 40, 50, 80, "কেজি"),
    ("সাবান", 45, 55, 0, "টি"),              # out of stock
]
# how often each product shows up in a sale (rice, eggs, onions sell most)
DEMO_WEIGHTS = [10, 6, 6, 5, 4, 9, 3, 3, 5, 7, 7, 2]
DEMO_DAYS = 14

# Hashed once at startup: bcrypt is slow on purpose, and hashing per demo would
# stall the server. Nobody knows this password, and demo shops have no real
# phone number, so they can't be logged into with a password anyway.
_DEMO_PASSWORD_HASH = hash_password(secrets.token_urlsafe(16))

# Per-IP demo creations in the last hour (in memory: one Render instance).
_recent: dict[str, deque] = defaultdict(deque)
# Any fixed number: serializes demo cleanup/creation across concurrent requests.
_DEMO_LOCK_ID = 74_210_001


def _check_rate(ip: str) -> None:
    now = time.monotonic()
    hits = _recent[ip]
    while hits and now - hits[0] > 3600:
        hits.popleft()
    if len(hits) >= settings.DEMO_PER_IP_PER_HOUR:
        raise BusinessError("আপনি অনেকবার ডেমো খুলেছেন। কিছুক্ষণ পর আবার চেষ্টা করুন। · Too many demos, please try again later.")
    hits.append(now)
    if len(_recent) > 10_000:  # don't grow forever
        for key in [k for k, v in _recent.items() if not v]:
            del _recent[key]


def _quantity(rng: random.Random, unit: str) -> float:
    if unit in ("কেজি", "লিটার"):
        return rng.choice([0.5, 1, 1, 2, 2, 3, 5])
    if unit == "টি":
        return rng.choice([1, 2, 4, 6, 12])
    return rng.choice([1, 1, 2, 3])


async def _make_room(db: AsyncSession) -> None:
    """Delete expired demo shops, and if still at the cap, the oldest ones —
    so a flood of demo logins can't lock real visitors out."""
    cutoff = utcnow() - timedelta(hours=settings.DEMO_TTL_HOURS)
    ids = list((await db.execute(
        select(DemoAccount.user_id).where(DemoAccount.created_at < cutoff)
    )).scalars().all())
    active = (await db.execute(select(func.count()).select_from(DemoAccount))).scalar_one() - len(ids)
    if active >= settings.DEMO_MAX_ACTIVE:
        ids += (await db.execute(
            select(DemoAccount.user_id)
            .where(DemoAccount.created_at >= cutoff)
            .order_by(DemoAccount.created_at, DemoAccount.user_id)
            .limit(active - settings.DEMO_MAX_ACTIVE + 1)
        )).scalars().all()
    if ids:
        await _delete_demo_users(db, ids)


async def _delete_demo_users(db: AsyncSession, ids: list[int]) -> None:
    sale_ids = select(Sale.id).where(Sale.created_by.in_(ids))
    for stmt in (
        delete(SaleItem).where(SaleItem.sale_id.in_(sale_ids)),
        delete(Sale).where(Sale.created_by.in_(ids)),
        delete(Product).where(Product.user_id.in_(ids)),
        delete(SubscriptionRequest).where(SubscriptionRequest.user_id.in_(ids)),
        delete(PasswordResetRequest).where(PasswordResetRequest.user_id.in_(ids)),
        delete(DemoAccount).where(DemoAccount.user_id.in_(ids)),
        delete(User).where(User.id.in_(ids)),
    ):
        await db.execute(stmt)


async def _seed(db: AsyncSession, user_id: int) -> None:
    rng = random.Random()

    rows = (await db.execute(
        insert(Product).returning(Product.id, sort_by_parameter_order=True),
        [
            {"user_id": user_id, "name": n, "buying_price": b, "selling_price": s, "stock": st,
             "profit_margin": round((s - b) / s * 100, 2), "unit": u, "is_active": True}
            for n, b, s, st, u in DEMO_PRODUCTS
        ],
    )).scalars().all()
    products = [(pid, *p) for pid, p in zip(rows, DEMO_PRODUCTS)]

    # created_at is a naive timestamp in the DB server's own timezone (what now()
    # writes), so build the sale times from the DB clock, not Python's.
    db_now: datetime = (await db.execute(text("SELECT LOCALTIMESTAMP"))).scalar_one()
    shop_now = datetime.now(ZoneInfo(settings.SHOP_TIMEZONE)).replace(tzinfo=None)

    sales, baskets = [], []
    for day in range(DEMO_DAYS - 1, -1, -1):          # oldest first, so ids follow time
        times = sorted(
            shop_now.replace(hour=rng.randint(8, 21), minute=rng.randint(0, 59), second=0, microsecond=0)
            - timedelta(days=day)
            for _ in range(rng.randint(4, 9))
        )
        for t in times:
            if t >= shop_now:
                continue                               # today: only sales that already happened
            # 1–4 different products, popular ones more often
            picks = sorted(set(rng.choices(range(len(products)), weights=DEMO_WEIGHTS, k=rng.randint(1, 4))))
            basket = [(products[i][0], _quantity(rng, products[i][5]), products[i][3]) for i in picks]
            sales.append({
                "created_by": user_id,
                "created_at": db_now - (shop_now - t),
                "total_amount": round(sum(q * price for _, q, price in basket), 2),
            })
            baskets.append(basket)

    sale_ids = (await db.execute(
        insert(Sale).returning(Sale.id, sort_by_parameter_order=True), sales,
    )).scalars().all()
    await db.execute(insert(SaleItem), [
        {"sale_id": sid, "product_id": pid, "quantity": q, "unit_price": price}
        for sid, basket in zip(sale_ids, baskets)
        for pid, q, price in basket
    ])


async def create_demo_shop(db: AsyncSession, ip: str) -> TokenResponse:
    if not settings.DEMO_ENABLED:
        raise NotFound("ডেমো")
    _check_rate(ip)

    # One demo creation at a time: concurrent cleanups deleting the same rows
    # could deadlock. Released automatically at commit.
    await db.execute(text("SELECT pg_advisory_xact_lock(:k)"), {"k": _DEMO_LOCK_ID})
    await _make_room(db)

    user = User(
        shop_name="ডেমো মুদি দোকান",
        owner_name="ডেমো ব্যবহারকারী",
        phone=f"demo{secrets.token_hex(6)}",           # not a real number: can't log in or reset
        password_hash=_DEMO_PASSWORD_HASH,
        trial_ends=utcnow() + timedelta(hours=settings.DEMO_TTL_HOURS),
    )
    db.add(user)
    await db.flush()
    db.add(DemoAccount(user_id=user.id))
    await _seed(db, user.id)
    await db.commit()

    token = create_access_token({"user_id": user.id, "demo": True}, expires_hours=settings.DEMO_TTL_HOURS)
    return TokenResponse(access_token=token)
