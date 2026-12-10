from datetime import timedelta
from tests.conftest import run_sql


def demo(client):
    r = client.post("/api/auth/demo")
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def test_demo_shop_has_sample_data_and_working_reports(client):
    h = demo(client)
    me = client.get("/api/auth/me", headers=h).json()
    assert me["is_demo"] is True and me["subscription_active"] is True

    products = client.get("/api/products/", headers=h).json()
    assert len(products) == 12
    assert any(p["stock"] <= 5 for p in products)          # low-stock list isn't empty

    sales = client.get("/api/sales/", headers=h).json()
    assert len(sales) >= 4 * 13
    assert [s["id"] for s in sales] == sorted((s["id"] for s in sales), reverse=True)  # newest first

    # every seeded sale falls inside the last 14 shop-local days
    from app.repositories.report import shop_today
    today = shop_today()
    start = today - timedelta(days=13)
    r = client.get(f"/api/reports/custom_period?start_date={start}&end_date={today}", headers=h).json()
    assert r["total_sales"] == len(sales)
    assert r["total_profit"] > 0 and len(r["top_products"]) == 3
    assert client.get("/api/reports/daily", headers=h).status_code == 200

    receipt = client.get(f"/api/sales/{sales[0]['id']}/receipt", headers=h)
    assert receipt.content[:4] == b"%PDF"


def test_each_visitor_gets_a_separate_shop(client):
    a, b = demo(client), demo(client)
    pa = client.get("/api/products/", headers=a).json()[0]
    assert client.delete(f"/api/products/{pa['id']}", headers=b).status_code == 404
    assert client.get("/api/auth/me", headers=a).json()["id"] != client.get("/api/auth/me", headers=b).json()["id"]


def test_demo_cannot_change_password_or_pay(client):
    h = demo(client)
    r = client.post("/api/auth/change-password", headers=h, json={"old_password": "x", "new_password": "newpass1"})
    assert r.status_code == 403 and r.headers["X-Error-Code"] == "demo_restricted"
    r = client.post("/api/subscription/requests", headers=h, json={
        "plan_months": 1, "method": "bkash", "transaction_id": "DEMOTRX1", "payer_phone": "01711111111"})
    assert r.status_code == 403 and r.headers["X-Error-Code"] == "demo_restricted"


def test_demo_shops_hidden_from_admin(client, admin):
    h = demo(client)
    demo_phone = client.get("/api/auth/me", headers=h).json()["phone"]
    shops = client.get("/api/admin/shops", headers=admin).json()
    assert all(not s["phone"].startswith("demo") for s in shops)
    assert client.get(f"/api/admin/shops?q={demo_phone}", headers=admin).json() == []


def test_expired_demo_shops_are_deleted(client):
    old = demo(client)
    old_id = client.get("/api/auth/me", headers=old).json()["id"]
    run_sql("UPDATE demo_accounts SET created_at = created_at - interval '2 days' WHERE user_id = :i", i=old_id)
    demo(client)  # next demo login cleans up
    assert run_sql("SELECT count(*) FROM users WHERE id = :i", i=old_id)[0][0] == 0
    assert run_sql("SELECT count(*) FROM sales WHERE created_by = :i", i=old_id)[0][0] == 0
    assert client.get("/api/auth/me", headers=old).status_code == 401


def test_forgot_password_needs_real_number(client):
    assert client.post("/api/auth/forgot-password", json={"phone": "demo123"}).status_code == 400


def test_demo_cap_recycles_oldest_instead_of_refusing(client):
    from app.core.config import settings
    cap = settings.DEMO_MAX_ACTIVE
    settings.DEMO_MAX_ACTIVE = 2
    try:
        first = demo(client)
        demo(client)
        demo(client)                      # over the cap: still works
        assert run_sql("SELECT count(*) FROM demo_accounts")[0][0] <= 2
        assert client.get("/api/auth/me", headers=first).status_code == 401  # oldest recycled
    finally:
        settings.DEMO_MAX_ACTIVE = cap


def test_demo_limited_per_visitor_ip(client):
    from app.core.config import settings
    limit = settings.DEMO_PER_IP_PER_HOUR
    settings.DEMO_PER_IP_PER_HOUR = 2
    try:
        ip = {"cf-connecting-ip": "203.0.113.7"}
        assert client.post("/api/auth/demo", headers=ip).status_code == 200
        assert client.post("/api/auth/demo", headers=ip).status_code == 200
        assert client.post("/api/auth/demo", headers=ip).status_code == 400
        # another visitor is not affected
        assert client.post("/api/auth/demo", headers={"cf-connecting-ip": "203.0.113.8"}).status_code == 200
    finally:
        settings.DEMO_PER_IP_PER_HOUR = limit
