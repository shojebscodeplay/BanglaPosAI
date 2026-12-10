from tests.conftest import register, login, expire, new_phone


def test_me_reports_subscription_and_role(client, shop):
    _, h = shop
    me = client.get("/api/auth/me", headers=h).json()
    assert me["subscription_active"] is True
    assert me["is_admin"] is False
    assert me["expires_at"]


def test_expired_shop_can_log_in_but_shop_features_are_blocked(client, shop):
    phone, _ = shop
    expire(phone)
    h = login(client, phone)  # login still works
    assert client.get("/api/auth/me", headers=h).json()["subscription_active"] is False
    r = client.get("/api/products/", headers=h)
    assert r.status_code == 403
    assert r.headers["X-Error-Code"] == "subscription_expired"


def test_disabled_account_cannot_log_in(client, admin, shop):
    phone, h = shop
    shop_id = client.get("/api/auth/me", headers=h).json()["id"]
    assert client.patch(f"/api/admin/shops/{shop_id}", headers=admin, json={"is_active": False}).status_code == 200
    r = client.post("/api/auth/login", json={"phone": phone, "password": "secret1"})
    assert r.status_code == 403 and r.headers["X-Error-Code"] == "account_disabled"
    # existing tokens stop working too
    assert client.get("/api/auth/me", headers=h).status_code == 403
    client.patch(f"/api/admin/shops/{shop_id}", headers=admin, json={"is_active": True})
    login(client, phone)


def test_change_password(client, shop):
    phone, h = shop
    bad = client.post("/api/auth/change-password", headers=h, json={"old_password": "wrong1", "new_password": "newpass1"})
    assert bad.status_code == 400
    short = client.post("/api/auth/change-password", headers=h, json={"old_password": "secret1", "new_password": "123"})
    assert short.status_code == 422
    ok = client.post("/api/auth/change-password", headers=h, json={"old_password": "secret1", "new_password": "newpass1"})
    assert ok.status_code == 200
    login(client, phone, "newpass1")


def test_forgot_password_does_not_reveal_accounts(client, admin, shop):
    phone, _ = shop
    known = client.post("/api/auth/forgot-password", json={"phone": phone})
    unknown = client.post("/api/auth/forgot-password", json={"phone": new_phone()})
    assert known.status_code == unknown.status_code == 200
    assert known.json() == unknown.json()
    # asking twice keeps a single pending request
    client.post("/api/auth/forgot-password", json={"phone": phone})
    pending = client.get("/api/admin/password-resets?status=pending", headers=admin).json()
    assert [r["user"]["phone"] for r in pending].count(phone) == 1


def test_admin_numbers_cannot_be_registered(client):
    from app.core.config import settings
    phones = settings.ADMIN_PHONES
    settings.ADMIN_PHONES = phones + ",01988888888"
    try:
        r = client.post("/api/auth/register", json={
            "shop_name": "X", "owner_name": "X", "phone": "01988888888", "password": "secret1"})
        assert r.status_code == 400
    finally:
        settings.ADMIN_PHONES = phones
