from datetime import datetime, timedelta
from app.core.timeutil import utcnow
from tests.conftest import expire, login


def _id(client, h):
    return client.get("/api/auth/me", headers=h).json()["id"]


def _expiry(client, h):
    return datetime.fromisoformat(client.get("/api/auth/me", headers=h).json()["expires_at"])


def test_admin_api_requires_admin(client, shop):
    _, h = shop
    r = client.get("/api/admin/stats", headers=h)
    assert r.status_code == 403 and r.headers["X-Error-Code"] == "admin_only"


def test_admin_flag_on_me(client, admin):
    assert client.get("/api/auth/me", headers=admin).json()["is_admin"] is True


def test_approve_renews_expired_shop(client, admin, shop):
    phone, h = shop
    expire(phone)
    req = client.post("/api/subscription/requests", headers=h, json={
        "plan_months": 1, "method": "nagad", "transaction_id": "APPROVE1", "payer_phone": "01722222222"}).json()
    assert client.get("/api/admin/stats", headers=admin).json()["pending_subscription_requests"] >= 1

    r = client.post(f"/api/admin/subscription-requests/{req['id']}/approve", headers=admin, json={"note": "ok"})
    assert r.status_code == 200 and r.json()["status"] == "approved"
    assert r.json()["user"]["phone"] == phone

    days_left = (_expiry(client, h) - utcnow()).days
    assert 29 <= days_left <= 30
    assert client.get("/api/products/", headers=h).status_code == 200
    # can't review twice
    assert client.post(f"/api/admin/subscription-requests/{req['id']}/approve", headers=admin).status_code == 400


def test_early_renewal_adds_to_current_expiry(client, admin, shop):
    _, h = shop
    before = _expiry(client, h)  # trial: ~30 days left
    req = client.post("/api/subscription/requests", headers=h, json={
        "plan_months": 6, "method": "bkash", "transaction_id": "EARLY6M", "payer_phone": "01733333333"}).json()
    client.post(f"/api/admin/subscription-requests/{req['id']}/approve", headers=admin)
    assert abs((_expiry(client, h) - before) - timedelta(days=180)) < timedelta(minutes=1)


def test_reject_keeps_shop_expired(client, admin, shop):
    phone, h = shop
    expire(phone)
    req = client.post("/api/subscription/requests", headers=h, json={
        "plan_months": 1, "method": "bkash", "transaction_id": "REJECT1", "payer_phone": "01744444444"}).json()
    r = client.post(f"/api/admin/subscription-requests/{req['id']}/reject", headers=admin, json={"note": "টাকা পাওয়া যায়নি"})
    assert r.json()["status"] == "rejected" and r.json()["admin_note"] == "টাকা পাওয়া যায়নি"
    assert client.get("/api/products/", headers=h).status_code == 403
    # after a rejection the shop may send a new request
    assert client.post("/api/subscription/requests", headers=h, json={
        "plan_months": 1, "method": "bkash", "transaction_id": "REJECT2", "payer_phone": "01744444444"}).status_code == 200


def test_manual_extend(client, admin, shop):
    phone, h = shop
    expire(phone)
    r = client.post(f"/api/admin/shops/{_id(client, h)}/extend", headers=admin, json={"days": 10})
    assert r.status_code == 200 and r.json()["subscription_active"] is True
    assert client.post(f"/api/admin/shops/{_id(client, h)}/extend", headers=admin, json={"days": 0}).status_code == 422


def test_password_reset_flow(client, admin, shop):
    phone, _ = shop
    client.post("/api/auth/forgot-password", json={"phone": phone})
    req = next(r for r in client.get("/api/admin/password-resets?status=pending", headers=admin).json()
               if r["user"]["phone"] == phone)
    r = client.post(f"/api/admin/password-resets/{req['id']}/resolve", headers=admin)
    assert r.status_code == 200
    temp = r.json()["temp_password"]
    login(client, phone, temp)
    pending = client.get("/api/admin/password-resets?status=pending", headers=admin).json()
    assert all(p["user"]["phone"] != phone for p in pending)
    assert client.post(f"/api/admin/password-resets/{req['id']}/resolve", headers=admin).status_code == 400


def test_dismiss_password_reset(client, admin, shop):
    phone, _ = shop
    client.post("/api/auth/forgot-password", json={"phone": phone})
    req = next(r for r in client.get("/api/admin/password-resets?status=pending", headers=admin).json()
               if r["user"]["phone"] == phone)
    assert client.post(f"/api/admin/password-resets/{req['id']}/dismiss", headers=admin).status_code == 200
    login(client, phone)  # old password unchanged


def test_admin_cannot_disable_self(client, admin):
    assert client.patch(f"/api/admin/shops/{_id(client, admin)}", headers=admin, json={"is_active": False}).status_code == 400


def test_shop_search_and_stats(client, admin, shop):
    phone, _ = shop
    found = client.get(f"/api/admin/shops?q={phone}", headers=admin).json()
    assert [s["phone"] for s in found] == [phone]
    stats = client.get("/api/admin/stats", headers=admin).json()
    assert stats["total_shops"] == stats["active_shops"] + stats["expired_shops"] + stats["disabled_shops"]


def test_admin_keeps_shop_access_when_own_trial_expired(client, admin):
    from tests.conftest import ADMIN_PHONE
    expire(ADMIN_PHONE)
    assert client.get("/api/products/", headers=admin).status_code == 200
    client.post(f"/api/admin/shops/{_id(client, admin)}/extend", headers=admin, json={"days": 30})


def test_admin_cannot_disable_or_reset_another_admin(client, admin, shop):
    from app.core.config import settings
    phone, h = shop
    other_id = _id(client, h)
    phones = settings.ADMIN_PHONES
    settings.ADMIN_PHONES = phones + "," + phone   # the shop becomes a second admin
    try:
        assert client.patch(f"/api/admin/shops/{other_id}", headers=admin, json={"is_active": False}).status_code == 400
        assert client.post(f"/api/admin/shops/{other_id}/reset-password", headers=admin).status_code == 400
        assert client.post(f"/api/admin/shops/{other_id}/extend", headers=admin, json={"days": 30}).status_code == 400
        # admins count as active in the stats even with an old expiry date
        from tests.conftest import expire
        expire(phone)
        found = client.get(f"/api/admin/shops?q={phone}", headers=admin).json()[0]
        assert found["subscription_active"] is True
        # resetting your own password is still allowed
        assert client.post(f"/api/admin/shops/{_id(client, admin)}/reset-password", headers=admin).status_code == 200
    finally:
        settings.ADMIN_PHONES = phones
