"""报价比价 → 选定成交 → 发货签收（12 例）"""
from __future__ import annotations


def _quote(client, headers, demand_id=1, price=2.8, **kw):
    body = {"demand_id": demand_id, "unit_price": price, "unit": "片",
            "moq_qty": kw.get("moq_qty", 500), "lead_days": kw.get("lead_days", 12),
            "payment_terms": kw.get("payment_terms", "预付30%"), "valid_days": 30}
    return client.post("/api/quotes", headers=headers, json=body)


def test_quote_rejected_for_demand_owner(client, h_member):
    """member_b 属企业 2，需求 1 也是企业 2 的 → 不能自己给自己报价"""
    r = _quote(client, h_member)
    assert r.status_code == 422


def test_quote_submit(client, h_owner):
    r = _quote(client, h_owner, price=2.8, moq_qty=500, lead_days=12)
    assert r.status_code == 201
    assert r.json()["ok"] is True


def test_quote_unbound_user_rejected(client, h_free):
    r = _quote(client, h_free)
    assert r.status_code == 422


def test_quote_list_and_ranking(client, h_member, h_owner):
    _quote(client, h_owner, price=2.8, moq_qty=500, lead_days=12)
    r = client.get("/api/quotes", params={"demand_id": 1}, headers=h_member)
    assert r.status_code == 200
    d = r.json()
    assert d["total"] >= 1
    assert d["summary"]["lowest"] <= d["summary"]["highest"]
    scores = [x["rank_score"] for x in d["items"]]
    assert scores == sorted(scores, reverse=True)
    # 比价包含总价与价差
    assert "total_price" in d["items"][0]
    assert "price_gap" in d["items"][0]


def test_quote_select_forbidden_for_other_company(client, h_owner):
    qid = _quote(client, h_owner).json()["id"]
    r = client.post(f"/api/quotes/{qid}/select", headers=h_owner)
    assert r.status_code == 403


def test_quote_select_creates_contract(client, h_member, h_owner, db):
    qid = _quote(client, h_owner, price=3.0).json()["id"]
    r = client.post(f"/api/quotes/{qid}/select", headers=h_member)
    assert r.status_code == 200
    d = r.json()
    assert d["contract_id"] and d["deal_id"]
    assert d["amount"] > 0
    with db.cursor() as cur:
        cur.execute("SELECT delivery_status FROM contracts WHERE id=%s", (d["contract_id"],))
        assert cur.fetchone()[0] == "未发货"
    # 选定后其他报价不再可选
    r2 = client.post(f"/api/quotes/{qid}/select", headers=h_member)
    assert r2.status_code == 409


def test_my_quotes(client, h_owner):
    r = client.get("/api/quotes/mine", headers=h_owner)
    assert r.status_code == 200
    assert r.json()["total"] >= 1


def test_delivery_create_and_progress(client, h_member, db):
    cid = db_cid(db)
    r = client.post("/api/quotes/deliveries", headers=h_member,
                    json={"contract_id": cid, "qty": 500})
    assert r.status_code == 201
    assert r.json()["batch_no"].startswith("B")
    lst = client.get("/api/quotes/deliveries", params={"contract_id": cid}, headers=h_member)
    assert lst.status_code == 200
    assert lst.json()["qty"] >= 500


def test_sign_partial_then_full(client, h_member, db):
    cid = db_cid(db)
    client.post("/api/quotes/deliveries", headers=h_member, json={"contract_id": cid, "qty": 400})
    with db.cursor() as cur:
        cur.execute("SELECT id FROM deliveries WHERE contract_id=%s ORDER BY id DESC LIMIT 1", (cid,))
        did = cur.fetchone()[0]
    r = client.post(f"/api/quotes/deliveries/{did}/sign", headers=h_member,
                    json={"signed_qty": 300})
    assert r.status_code == 200
    assert r.json()["status"] == "部分签收"
    r2 = client.post(f"/api/quotes/deliveries/{did}/sign", headers=h_member,
                     json={"signed_qty": 100})
    assert r2.status_code == 200
    assert r2.json()["status"] == "已签收"


def test_oversign_rejected(client, h_member, db):
    cid = db_cid(db)
    client.post("/api/quotes/deliveries", headers=h_member, json={"contract_id": cid, "qty": 100})
    with db.cursor() as cur:
        cur.execute("SELECT id FROM deliveries WHERE contract_id=%s ORDER BY id DESC LIMIT 1", (cid,))
        did = cur.fetchone()[0]
    r = client.post(f"/api/quotes/deliveries/{did}/sign", headers=h_member,
                    json={"signed_qty": 999})
    assert r.status_code == 422


def test_delivery_unknown_contract(client, h_member):
    r = client.post("/api/quotes/deliveries", headers=h_member,
                    json={"contract_id": 999999, "qty": 10})
    assert r.status_code == 404


def db_cid(db) -> int:
    with db.cursor() as cur:
        cur.execute("SELECT id FROM contracts ORDER BY id DESC LIMIT 1")
        return cur.fetchone()[0]
