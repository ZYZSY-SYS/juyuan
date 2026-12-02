"""对接 / 合同 / 财务：数据范围、流转、收款、逾期（12 例）"""
from __future__ import annotations


def test_deals_scoped_for_owner(client, h_owner):
    r = client.get("/api/deals", headers=h_owner)
    assert r.status_code == 200
    deals = r.json()
    assert any(d["id"] == 1 for d in deals)


def test_deals_empty_for_unbound_user(client, h_free):
    r = client.get("/api/deals", headers=h_free)
    assert r.status_code == 200
    assert r.json() == []


def test_deal_detail_forbidden_for_outsider(client, h_free):
    r = client.get("/api/deals/1", headers=h_free)
    assert r.status_code == 403


def test_deal_status_change_writes_event(client, h_owner, db):
    r = client.post("/api/deals/1/status", headers=h_owner,
                    json={"to_status": "沟通中", "note": "已电话联系"})
    assert r.status_code == 200
    with db.cursor() as cur:
        cur.execute("SELECT to_status, note FROM deal_events WHERE deal_id=1 ORDER BY id DESC LIMIT 1")
        row = cur.fetchone()
    assert row[0] == "沟通中"
    assert "电话" in row[1]


def test_create_deal_buyer_equals_supplier_rejected(client, h_owner):
    r = client.post("/api/deals", headers=h_owner,
                    json={"title": "自相矛盾对接", "buyer_company_id": 1, "supplier_company_id": 1})
    assert r.status_code == 422


def test_create_deal_ok(client, h_owner):
    r = client.post("/api/deals", headers=h_owner,
                    json={"title": "新建对接测试", "buyer_company_id": 1, "supplier_company_id": 3})
    assert r.status_code == 201
    assert r.json()["deal_no"].startswith("D")


def test_contracts_list(client, h_owner):
    r = client.get("/api/contracts", headers=h_owner)
    assert r.status_code == 200
    assert isinstance(r.json(), list)
    assert any(c["contract_no"].startswith("C") for c in r.json())


def test_create_contract(client, h_owner, db):
    r = client.post("/api/contracts", headers=h_owner,
                    json={"deal_id": 1, "title": "测试合同二", "amount": 1000})
    assert r.status_code in (200, 201)
    with db.cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM contracts")
        assert cur.fetchone()[0] >= 2


def test_receivables_list(client, h_owner):
    r = client.get("/api/finance/receivables", headers=h_owner)
    assert r.status_code == 200
    rows = r.json()
    assert rows and "amount_due" in rows[0]


def test_pay_partial_then_duplicate_guard(client, h_owner, db):
    with db.cursor() as cur:
        cur.execute("SELECT id, amount_due, amount_paid FROM receivables ORDER BY id LIMIT 1")
        rid, due, paid = cur.fetchone()
    remain = float(due) - float(paid)
    body = {"amount": round(remain / 2, 2), "note": "首款"}
    r1 = client.post(f"/api/finance/receivables/{rid}/pay", headers=h_owner, json=body)
    assert r1.status_code == 200
    # 相同的重复提交 → 409
    r2 = client.post(f"/api/finance/receivables/{rid}/pay", headers=h_owner, json=body)
    assert r2.status_code == 409


def test_pay_over_amount_rejected(client, h_owner, db):
    with db.cursor() as cur:
        cur.execute("SELECT id, amount_due, amount_paid FROM receivables ORDER BY id DESC LIMIT 1")
        rid, due, paid = cur.fetchone()
    remain = float(due) - float(paid)
    r = client.post(f"/api/finance/receivables/{rid}/pay", headers=h_owner,
                    json={"amount": remain + 1000, "note": "超付"})
    assert r.status_code == 422


def test_finance_summary_and_monthly(client, h_owner):
    s = client.get("/api/finance/summary", headers=h_owner)
    assert s.status_code == 200
    d = s.json()
    for key in ("due", "paid", "outstanding", "overdue_count"):
        assert key in d
    assert d["due"] >= d["paid"]
    m = client.get("/api/finance/monthly", headers=h_owner)
    assert m.status_code == 200
    assert isinstance(m.json(), list)
    o = client.get("/api/finance/overdue", headers=h_owner)
    assert o.status_code == 200


def test_finance_hidden_for_member_without_perm(client, h_member):
    """member_b 只有 view/publish，没有 view_finance → 看不到金额"""
    r = client.get("/api/finance/summary", headers=h_member)
    assert r.status_code == 200
    assert float(r.json()["due"]) == 0
