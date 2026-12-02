"""账号 / 团队 / 权限（12 例）"""
from __future__ import annotations


def test_account_me_shape(client, h_owner):
    r = client.get("/api/accounts/me", headers=h_owner)
    assert r.status_code == 200
    d = r.json()
    assert d["company_id"] == 1
    assert d["is_owner"] is True
    assert "view" in d["perms"]
    assert d["company"]["name"].startswith("测试甲方")


def test_permissions_dictionary(client, h_owner):
    r = client.get("/api/accounts/permissions", headers=h_owner)
    assert r.status_code == 200
    keys = [x["key"] for x in r.json()["all"]]
    assert "view" in keys and "view_finance" in keys


def test_register_new_company(client, db):
    body = {"company_name": "测试新注册企业有限公司", "city": "佛山", "province": "广东",
            "industry": "五金", "contact_name": "新老板", "phone": "13900001111",
            "password": "abc123456"}
    r = client.post("/api/accounts/register", json=body)
    assert r.status_code == 201
    d = r.json()
    assert d["company_id"] and d["token"]
    with db.cursor() as cur:
        cur.execute("SELECT data_source FROM companies WHERE id=%s", (d["company_id"],))
        assert "企业自填" in cur.fetchone()[0]


def test_register_duplicate_phone(client):
    body = {"company_name": "另一家测试公司", "city": "佛山", "contact_name": "某人",
            "phone": "13900001111", "password": "abc123456"}
    assert client.post("/api/accounts/register", json=body).status_code == 409


def test_register_invalid_phone(client):
    body = {"company_name": "手机号非法公司", "city": "佛山", "contact_name": "某人",
            "phone": "12345", "password": "abc123456"}
    assert client.post("/api/accounts/register", json=body).status_code == 422


def test_claim_company(client, db):
    cur = db.cursor()
    cur.execute("INSERT INTO companies(name,city,province,industry,data_source) "
                "VALUES('待认领测试企业','东莞','广东','制造','公开信息')")
    cid = cur.lastrowid
    r = client.post(f"/api/accounts/claim/{cid}",
                    json={"contact_name": "认领人", "phone": "13900002222", "password": "abc123456"})
    assert r.status_code == 200
    assert r.json()["token"]
    with db.cursor() as cur2:
        cur2.execute("SELECT contact_phone FROM companies WHERE id=%s", (cid,))
        assert cur2.fetchone()[0] == "13900002222"


def test_claim_twice_conflict(client, db):
    cur = db.cursor()
    cur.execute("SELECT id FROM users WHERE username='13900002222'")
    row = cur.fetchone()
    assert row
    cur.execute("SELECT company_id FROM users WHERE username='13900002222'")
    cid = cur.fetchone()[0]
    r = client.post(f"/api/accounts/claim/{cid}",
                    json={"contact_name": "冒认者", "phone": "13900003333", "password": "abc123456"})
    assert r.status_code == 409


def test_members_list(client, h_owner):
    r = client.get("/api/accounts/members", headers=h_owner)
    assert r.status_code == 200
    d = r.json()
    assert d["can_manage"] is True
    assert any(x["is_owner"] for x in d["items"])


def test_add_member_forbidden_for_member(client, h_member):
    r = client.post("/api/accounts/members", headers=h_member,
                    json={"name": "越权添加", "phone": "13900004444", "password": "abc123456"})
    assert r.status_code == 403


def test_add_member_and_patch_perms(client, h_owner):
    r = client.post("/api/accounts/members", headers=h_owner,
                    json={"name": "新员工", "phone": "13900005555", "password": "abc123456",
                          "perms": ["view", "publish"]})
    assert r.status_code == 201
    uid = r.json()["id"]
    p = client.patch(f"/api/accounts/members/{uid}", headers=h_owner,
                     json={"perms": ["view", "publish", "view_finance"]})
    assert p.status_code == 200
    lst = client.get("/api/accounts/members", headers=h_owner).json()
    target = [x for x in lst["items"] if x["id"] == uid][0]
    assert "view_finance" in target["perms"]
    # 停用
    d = client.delete(f"/api/accounts/members/{uid}", headers=h_owner)
    assert d.status_code == 200


def test_patch_owner_forbidden(client, h_owner):
    r = client.patch("/api/accounts/members/2", headers=h_owner, json={"perms": ["view"]})
    assert r.status_code == 403


def test_company_patch_requires_perm(client, h_member):
    r = client.patch("/api/accounts/me/company", headers=h_member, json={"main_products": "改一下"})
    assert r.status_code == 403


def test_company_patch_ok_for_owner(client, h_owner):
    r = client.patch("/api/accounts/me/company", headers=h_owner,
                     json={"main_products": "PCB 线路板、SMT 贴片", "moq_qty": 300,
                           "lead_days": 10, "oem_support": True})
    assert r.status_code == 200
    d = client.get("/api/accounts/me/company", headers=h_owner).json()
    assert d["moq_qty"] == 300 and d["oem_support"] == 1
