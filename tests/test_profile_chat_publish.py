"""个人中心 / 聊天 / 发布 / 安全（16 例）"""
from __future__ import annotations


# ---------------- 收藏与历史 ----------------
def test_favorite_toggle(client, h_owner):
    assert client.post("/api/profile/favorites/2", headers=h_owner).status_code == 201
    assert client.get("/api/profile/favorites/2", headers=h_owner).json()["favorited"] is True
    lst = client.get("/api/profile/favorites", headers=h_owner).json()
    assert lst["total"] >= 1
    assert client.delete("/api/profile/favorites/2", headers=h_owner).status_code == 200
    assert client.get("/api/profile/favorites/2", headers=h_owner).json()["favorited"] is False


def test_favorite_unknown_company(client, h_owner):
    assert client.post("/api/profile/favorites/999999", headers=h_owner).status_code == 404


def test_history_track_and_clear(client, h_owner):
    client.get("/api/companies/3", params={"track": "true"}, headers=h_owner)
    h = client.get("/api/profile/history", headers=h_owner).json()
    assert h["total"] >= 1
    assert client.delete("/api/profile/history", headers=h_owner).status_code == 200
    assert client.get("/api/profile/history", headers=h_owner).json()["total"] == 0


def test_profile_summary(client, h_owner):
    r = client.get("/api/profile/summary", headers=h_owner)
    assert r.status_code == 200
    assert "favorites" in r.json() and "history" in r.json()


# ---------------- 资料 / 密码 / 反馈 ----------------
def test_update_profile_position(client, h_owner):
    r = client.patch("/api/profile/me", headers=h_owner,
                     json={"real_name": "张三改", "position": "采购总监"})
    assert r.status_code == 200
    me = client.get("/api/accounts/me", headers=h_owner).json()
    assert me["name"] == "张三改"
    assert me["position"] == "采购总监"


def test_change_password_flow(client, h_owner):
    bad = client.post("/api/profile/password", headers=h_owner,
                      json={"old_password": "wrongpass", "new_password": "new123456"})
    assert bad.status_code == 400
    ok = client.post("/api/profile/password", headers=h_owner,
                     json={"old_password": "Test@123", "new_password": "new123456"})
    assert ok.status_code == 200
    # 改回来，避免影响后续用例
    back = client.post("/api/profile/password",
                       headers={"Authorization": "Bearer " + client.post(
                           "/api/auth/login", json={"username": "owner_a",
                                                    "password": "new123456"}).json()["access_token"]},
                       json={"old_password": "new123456", "new_password": "Test@123"})
    assert back.status_code == 200


def test_feedback_submit_and_list(client, h_owner):
    r = client.post("/api/profile/feedback", headers=h_owner,
                    json={"content": "自动化测试提交的反馈", "category": "软件问题"})
    assert r.status_code == 201
    lst = client.get("/api/profile/feedback", headers=h_owner).json()
    assert any("自动化测试" in x["content"] for x in lst["items"])


def test_feedback_too_short(client, h_owner):
    r = client.post("/api/profile/feedback", headers=h_owner, json={"content": "a"})
    assert r.status_code == 422


# ---------------- 聊天 ----------------
def test_chat_threads_for_participant(client, h_owner):
    r = client.get("/api/chat/threads", headers=h_owner)
    assert r.status_code == 200
    d = r.json()
    assert "items" in d and "unread" in d


def test_chat_send_and_read(client, h_owner, h_member):
    send = client.post("/api/chat/1", headers=h_owner, json={"body": "你好，关于交期确认一下"})
    assert send.status_code == 201
    msgs = client.get("/api/chat/1", headers=h_owner).json()
    assert msgs["total"] >= 1
    assert any("交期" in m["body"] for m in msgs["items"])
    # 对方也能看到
    other = client.get("/api/chat/1", headers=h_member).json()
    assert other["total"] >= 1


def test_chat_forbidden_for_outsider(client, h_free):
    assert client.get("/api/chat/1", headers=h_free).status_code == 403
    assert client.post("/api/chat/1", headers=h_free, json={"body": "越权"}).status_code == 403


# ---------------- 批量发布 ----------------
def test_parse_rule_mode(client, h_owner):
    text = "我们需要采购电芯，月需 30 万只；我们厂承接 PCB 代工，500 片起订。"
    r = client.post("/api/publish/parse", headers=h_owner, json={"text": text})
    assert r.status_code == 200
    d = r.json()
    assert d["count"] >= 2
    assert d["degraded"] is True
    types = {x["type"] for x in d["items"]}
    assert "需求" in types


def test_parse_too_short(client, h_owner):
    assert client.post("/api/publish/parse", headers=h_owner,
                       json={"text": "ab"}).status_code == 422


def test_bulk_publish_admin_published(client, h_admin, db):
    r = client.post("/api/publish/bulk", headers=h_admin, json={"items": [
        {"type": "需求", "title": "批量发布测试需求一"},
        {"type": "广告", "title": "批量发布测试广告二"},
    ]})
    assert r.status_code == 201
    assert r.json()["count"] == 2
    assert r.json()["status"] == "已发布"


def test_bulk_publish_member_pending(client, h_owner):
    r = client.post("/api/publish/bulk", headers=h_owner,
                    json={"items": [{"type": "需求", "title": "员工批量发布测试"}]})
    assert r.status_code == 201
    assert r.json()["status"] == "待审核"


def test_import_posts_csv(client, h_admin):
    csv = "类型,标题,内容,分类,地区,预算\n需求,CSV导入测试需求,内容,模具,广东,面议\n"
    files = {"file": ("posts.csv", csv.encode("utf-8-sig"), "text/csv")}
    r = client.post("/api/publish/import", headers=h_admin, files=files)
    assert r.status_code == 201
    assert r.json()["count"] == 1


def test_import_posts_empty_file(client, h_admin):
    files = {"file": ("empty.csv", b"", "text/csv")}
    r = client.post("/api/publish/import", headers=h_admin, files=files)
    assert r.status_code == 422


# ---------------- 安全 ----------------
def test_sql_injection_in_search(client, h_owner):
    payload = "'; DROP TABLE companies; --"
    r = client.get("/api/companies", params={"q": payload}, headers=h_owner)
    assert r.status_code == 200          # 不 500、不执行
    assert client.get("/api/companies/facets").json()["total"] >= 3


def test_sql_injection_in_industry(client, h_owner):
    r = client.get("/api/companies", params={"industry": "' OR 1=1 --"}, headers=h_owner)
    assert r.status_code == 200
