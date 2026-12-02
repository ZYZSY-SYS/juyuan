"""身份验证改密：验证码 / 企业核验 / ticket / 新密码（7 例）"""
from __future__ import annotations


def test_methods_list(client, h_owner):
    r = client.get("/api/security/methods", headers=h_owner)
    assert r.status_code == 200
    keys = [m["key"] for m in r.json()["methods"]]
    assert "phone" in keys and "company" in keys
    assert "email" in keys


def test_send_code_returns_demo_code(client, h_owner):
    r = client.post("/api/security/send-code", headers=h_owner, json={"method": "phone"})
    assert r.status_code == 200
    assert len(r.json()["demo_code"]) == 6


def test_verify_wrong_code(client, h_owner):
    client.post("/api/security/send-code", headers=h_owner, json={"method": "phone"})
    r = client.post("/api/security/verify-code", headers=h_owner,
                    json={"method": "phone", "code": "000000"})
    assert r.status_code == 400


def test_verify_code_then_change_password(client, h_owner):
    code = client.post("/api/security/send-code", headers=h_owner,
                       json={"method": "phone"}).json()["demo_code"]
    v = client.post("/api/security/verify-code", headers=h_owner,
                    json={"method": "phone", "code": code})
    assert v.status_code == 200
    ticket = v.json()["ticket"]
    ch = client.post("/api/security/change-password", headers=h_owner,
                     json={"ticket": ticket, "new_password": "NewPass123"})
    assert ch.status_code == 200
    # 新密码能登录
    login = client.post("/api/auth/login", json={"username": "owner_a", "password": "NewPass123"})
    assert login.status_code == 200
    # 改回原密码，避免影响其它用例
    client.post("/api/security/change-password", headers=h_owner,
                json={"ticket": ticket, "new_password": "Test@123"})
    code2 = client.post("/api/security/send-code", headers=h_owner,
                        json={"method": "phone"}).json()["demo_code"]
    t2 = client.post("/api/security/verify-code", headers=h_owner,
                     json={"method": "phone", "code": code2}).json()["ticket"]
    client.post("/api/security/change-password", headers=h_owner,
                json={"ticket": t2, "new_password": "Test@123"})


def test_ticket_reusable_rejected(client, h_owner):
    code = client.post("/api/security/send-code", headers=h_owner,
                       json={"method": "phone"}).json()["demo_code"]
    ticket = client.post("/api/security/verify-code", headers=h_owner,
                         json={"method": "phone", "code": code}).json()["ticket"]
    first = client.post("/api/security/change-password", headers=h_owner,
                        json={"ticket": ticket, "new_password": "Temp123456"})
    assert first.status_code == 200
    second = client.post("/api/security/change-password", headers=h_owner,
                         json={"ticket": ticket, "new_password": "Temp123456"})
    assert second.status_code == 422
    # 恢复密码
    c2 = client.post("/api/security/send-code", headers=h_owner,
                     json={"method": "phone"}).json()["demo_code"]
    t2 = client.post("/api/security/verify-code", headers=h_owner,
                     json={"method": "phone", "code": c2}).json()["ticket"]
    client.post("/api/security/change-password", headers=h_owner,
                json={"ticket": t2, "new_password": "Test@123"})


def test_change_password_without_ticket(client, h_owner):
    r = client.post("/api/security/change-password", headers=h_owner,
                    json={"ticket": "not-a-real-ticket-xxxx", "new_password": "Abc123456"})
    assert r.status_code == 422


def test_company_verify_and_switch_company(client, h_owner):
    ok = client.post("/api/security/verify-company", headers=h_owner,
                     json={"company_name": "测试甲方科技有限公司", "phone_tail": "0001"})
    assert ok.status_code == 200
    assert ok.json()["ticket"]
    bad = client.post("/api/security/verify-company", headers=h_owner,
                      json={"company_name": "乱写的公司", "phone_tail": "0001"})
    assert bad.status_code == 400
    bad2 = client.post("/api/security/verify-company", headers=h_owner,
                       json={"company_name": "测试甲方科技有限公司", "phone_tail": "9999"})
    assert bad2.status_code == 400
