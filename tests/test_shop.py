from tests.conftest import register, login


def test_sales_only_use_own_products_and_reject_bad_quantities(client, shop):
    _, a = shop
    b = login(client, register(client))
    p = client.post("/api/products/", headers=a, json={
        "name": "চাল", "buying_price": 50, "selling_price": 60.5, "stock": 10, "unit": "কেজি"}).json()

    assert client.post("/api/sales/", headers=b, json={"items": [{"product_id": p["id"], "quantity": 1}]}).status_code == 404
    assert client.post("/api/sales/", headers=a, json={"items": [{"product_id": p["id"], "quantity": -5}]}).status_code == 422
    assert client.post("/api/sales/", headers=a, json={"items": []}).status_code == 422

    r = client.post("/api/sales/", headers=a, json={"items": [{"product_id": p["id"], "quantity": 1.5}]})
    assert r.status_code == 200
    assert client.get(f"/api/products/{p['id']}", headers=a).json()["stock"] == 8.5

    report = client.get("/api/reports/daily", headers=a).json()
    assert report["total_sales"] == 1
    assert abs(report["total_profit"] - 15.75) < 1e-6


def test_stock_only_edit_works_on_old_underpriced_product(client, shop):
    from tests.conftest import run_sql
    _, h = shop
    p = client.post("/api/products/", headers=h, json={"name": "পুরনো", "buying_price": 100, "selling_price": 120, "stock": 1}).json()
    run_sql("UPDATE products SET selling_price = 100 WHERE id = :i", i=p["id"])  # saved before the price rule
    # the edit form sends unchanged prices along with the new stock
    r = client.put(f"/api/products/{p['id']}", headers=h, json={"name": "পুরনো", "buying_price": 100, "selling_price": 100, "stock": 50})
    assert r.status_code == 200 and r.json()["stock"] == 50
    # changing a price still has to be valid
    assert client.put(f"/api/products/{p['id']}", headers=h, json={"selling_price": 90}).status_code == 400


def test_same_product_twice_in_one_sale_respects_stock(client, shop):
    _, h = shop
    p = client.post("/api/products/", headers=h, json={"name": "তেল", "buying_price": 150, "selling_price": 170, "stock": 10}).json()
    over = {"items": [{"product_id": p["id"], "quantity": 6}, {"product_id": p["id"], "quantity": 5}]}
    assert client.post("/api/sales/", headers=h, json=over).status_code == 400
    ok = {"items": [{"product_id": p["id"], "quantity": 6}, {"product_id": p["id"], "quantity": 4}]}
    assert client.post("/api/sales/", headers=h, json=ok).status_code == 200
    assert client.get(f"/api/products/{p['id']}", headers=h).json()["stock"] == 0


def test_daily_report_without_ai_skips_the_ai_call(client, shop):
    from unittest.mock import patch
    _, h = shop
    p = client.post("/api/products/", headers=h, json={"name": "ডাল", "buying_price": 100, "selling_price": 120, "stock": 5}).json()
    client.post("/api/sales/", headers=h, json={"items": [{"product_id": p["id"], "quantity": 1}]})
    with patch("app.services.report.generate_report_insight", side_effect=AssertionError("AI called")):
        r = client.get("/api/reports/daily?ai=false", headers=h)
    assert r.status_code == 200 and r.json()["total_sales"] == 1 and r.json()["ai_insight"] == ""


def test_frontend_files_are_revalidated(client):
    r = client.get("/frontend/app.js")
    assert r.status_code == 200 and r.headers["cache-control"] == "no-cache"
    assert "cache-control" not in client.get("/health").headers
