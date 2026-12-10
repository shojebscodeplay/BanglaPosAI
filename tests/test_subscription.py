from tests.conftest import expire

REQ = {"plan_months": 1, "method": "bkash", "transaction_id": "abc123xyz", "payer_phone": "01711111111"}


def test_info_lists_plans_and_payment_number(client, shop):
    _, h = shop
    info = client.get("/api/subscription/", headers=h).json()
    assert info["payment_number"] == "01800000000"
    assert {p["months"] for p in info["plans"]} == {1, 6, 12}
    assert info["pending_request"] is None


def test_expired_shop_can_request_renewal(client, shop):
    phone, h = shop
    expire(phone)
    r = client.post("/api/subscription/requests", headers=h, json={**REQ, "transaction_id": "EXP001TRX"})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["status"] == "pending" and body["amount"] == 300
    assert body["transaction_id"] == "EXP001TRX"
    assert client.get("/api/subscription/", headers=h).json()["pending_request"]["id"] == body["id"]


def test_one_pending_request_at_a_time(client, shop):
    _, h = shop
    assert client.post("/api/subscription/requests", headers=h, json={**REQ, "transaction_id": "ONE001"}).status_code == 200
    r = client.post("/api/subscription/requests", headers=h, json={**REQ, "transaction_id": "ONE002"})
    assert r.status_code == 400


def test_transaction_id_cannot_be_reused(client, shop):
    _, h1 = shop
    from tests.conftest import register, login
    h2 = login(client, register(client))
    assert client.post("/api/subscription/requests", headers=h1, json={**REQ, "transaction_id": "dup999"}).status_code == 200
    r = client.post("/api/subscription/requests", headers=h2, json={**REQ, "transaction_id": "DUP999"})  # case-insensitive
    assert r.status_code == 400


def test_invalid_request_rejected(client, shop):
    _, h = shop
    for bad in ({"plan_months": 3}, {"method": "card"}, {"transaction_id": "bad id!"}, {"payer_phone": "123"}):
        assert client.post("/api/subscription/requests", headers=h, json={**REQ, **bad}).status_code == 422


def test_rejected_transaction_id_can_be_resubmitted(client, admin, shop):
    _, h = shop
    body = {**REQ, "transaction_id": "LATEPAY1"}
    req = client.post("/api/subscription/requests", headers=h, json=body).json()
    client.post(f"/api/admin/subscription-requests/{req['id']}/reject", headers=admin, json={"note": "টাকা আসেনি"})
    again = client.post("/api/subscription/requests", headers=h, json=body)
    assert again.status_code == 200, again.text
    # while that one is pending (or once approved) the ID is taken again
    from tests.conftest import register, login
    other = login(client, register(client))
    assert client.post("/api/subscription/requests", headers=other, json=body).status_code == 400
