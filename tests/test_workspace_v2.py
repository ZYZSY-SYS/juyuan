"""v2：项目 / 任务 / 汇报 / 合同中心 / 群聊 / 顾客中心

覆盖双视角改造新增的接口。
"""
from __future__ import annotations

import pytest
from passlib.context import CryptContext

pwd = CryptContext(schemes=["bcrypt"], deprecated="auto")


def _login(client, username: str, password: str = "Test@123") -> dict:
    r = client.post("/api/auth/login", json={"username": username, "password": password})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


@pytest.fixture(scope="module")
def h_customer(client, db):
    """在测试库里加一个属于「测试乙方」的顾客账号"""
    cur = db.cursor()
    cur.execute("SELECT id FROM users WHERE username='customer_c'")
    row = cur.fetchone()
    if row:
        uid = row[0]
    else:
        cur.execute("""INSERT INTO users(username,password_hash,real_name,role_code,company_id,
                       company_role,is_owner,perms,account_type,position)
                       VALUES ('customer_c',%s,'顾客丙','sales',2,'member',0,'view','customer','采购')""",
                    (pwd.hash("Test@123"),))
        uid = cur.lastrowid
    return _login(client, "customer_c")


NEXT = {}


def test_project_crud(h_owner, client):
    r = client.post("/api/projects", headers=h_owner, json={
        "name": "测试项目：PCB 打样", "customer_company_id": 2,
        "stage": "打样", "due_date": "2026-12-20", "description": "pytest"})
    assert r.status_code == 201, r.text
    pid = r.json()["id"]
    NEXT["pid"] = pid

    lst = client.get("/api/projects", headers=h_owner)
    assert lst.status_code == 200 and lst.json()["total"] >= 1
    assert any(x["id"] == pid for x in lst.json()["items"])

    detail = client.get(f"/api/projects/{pid}", headers=h_owner)
    assert detail.status_code == 200
    assert detail.json()["customer_name"] == "测试乙方制造有限公司"

    p = client.patch(f"/api/projects/{pid}", headers=h_owner, json={"stage": "批量生产", "progress": 30})
    assert p.status_code == 200
    assert client.get(f"/api/projects/{pid}", headers=h_owner).json()["progress"] == 30


def test_task_flow(h_owner, client):
    pid = NEXT["pid"]
    r = client.post("/api/tasks", headers=h_owner, json={
        "project_id": pid, "title": "电测与首件报告", "due_date": "2026-12-10", "priority": "高"})
    assert r.status_code == 201, r.text
    tid = r.json()["id"]
    NEXT["tid"] = tid

    lst = client.get(f"/api/tasks?project_id={pid}", headers=h_owner)
    assert lst.status_code == 200 and lst.json()["total"] == 1
    assert lst.json()["counts"]["待开始"] == 1

    p = client.patch(f"/api/tasks/{tid}", headers=h_owner, json={"status": "进行中", "progress": 50})
    assert p.status_code == 200
    done = client.patch(f"/api/tasks/{tid}", headers=h_owner, json={"status": "已完成"})
    assert done.status_code == 200
    item = client.get(f"/api/tasks?project_id={pid}", headers=h_owner).json()["items"][0]
    assert item["status"] == "已完成" and item["progress"] == 100

    bad = client.patch(f"/api/tasks/{tid}", headers=h_owner, json={"status": "瞎写"})
    assert bad.status_code == 422


def test_task_forbidden_for_non_manager(h_member, client):
    pid = NEXT["pid"]
    r = client.post("/api/tasks", headers=h_member, json={"project_id": pid, "title": "越权任务"})
    assert r.status_code in (403, 404)


def test_progress_report(h_owner, client):
    pid = NEXT["pid"]
    r = client.post(f"/api/projects/{pid}/progress", headers=h_owner,
                    json={"progress": 66, "note": "钻孔完成"})
    assert r.status_code == 200 and r.json()["progress"] == 66
    reports = client.get("/api/reports", headers=h_owner).json()
    assert reports["total"] >= 1
    assert client.get(f"/api/projects/{pid}", headers=h_owner).json()["progress"] == 66


def test_reports_permissions(h_owner, h_member, client):
    r = client.post("/api/reports", headers=h_member,
                    json={"type": "日报", "content": "今天跟进了两个客户"})
    assert r.status_code == 201
    assert client.get("/api/reports", headers=h_member).json()["total"] >= 1
    # 员工看团队汇报：403
    assert client.get("/api/reports?scope=team", headers=h_member).status_code == 403
    # 所有者可以
    assert client.get("/api/reports?scope=team", headers=h_owner).status_code == 200


def test_report_review(h_owner, h_member, client):
    r = client.post("/api/reports", headers=h_member,
                    json={"type": "日报", "content": "待点评的日报"})
    rid = r.json()["id"]
    # owner 没有把 member 设为下级 -> 不能点评
    deny = client.post(f"/api/reports/{rid}/review", headers=h_owner, json={"review_note": "不错"})
    assert deny.status_code == 403


def test_org_overview_and_members(h_owner, client):
    ov = client.get("/api/org/overview", headers=h_owner)
    assert ov.status_code == 200
    assert ov.json()["user"]["is_manager"] is True
    assert ov.json()["can_manage_team"] is True
    mem = client.get("/api/org/members", headers=h_owner)
    assert mem.status_code == 200
    assert mem.json()["total"] >= 1


def test_contract_center(h_owner, client):
    st = client.get("/api/contract-center/stats", headers=h_owner)
    assert st.status_code == 200
    assert st.json()["total"] >= 1

    r = client.post("/api/contract-center", headers=h_owner, json={
        "title": "测试框架合同", "customer_company_id": 2, "amount": 100000,
        "contract_type": "框架", "due_date": "2026-12-31"})
    assert r.status_code == 201, r.text
    cid = r.json()["id"]
    assert r.json()["contract_no"].startswith("HT-")
    NEXT["cid"] = cid

    lst = client.get("/api/contract-center?q=测试框架", headers=h_owner)
    assert lst.status_code == 200 and lst.json()["total"] == 1
    groups = lst.json()["groups"]
    assert groups and groups[0]["count"] == 1

    detail = client.get(f"/api/contract-center/{cid}", headers=h_owner)
    assert detail.status_code == 200
    assert detail.json()["customer_name"] == "测试乙方制造有限公司"

    p = client.patch(f"/api/contract-center/{cid}", headers=h_owner, json={"status": "履行中"})
    assert p.status_code == 200
    assert client.get(f"/api/contract-center/{cid}", headers=h_owner).json()["status"] == "履行中"

    bad = client.patch(f"/api/contract-center/{cid}", headers=h_owner, json={"status": "不存在"})
    assert bad.status_code == 422


def test_contract_assign_requires_manager(h_member, h_owner, client):
    cid = NEXT["cid"]
    deny = client.post(f"/api/contract-center/{cid}/assign", headers=h_member, json={"owner_id": 3})
    assert deny.status_code == 403
    ok = client.post(f"/api/contract-center/{cid}/assign", headers=h_owner, json={"owner_id": 2})
    assert ok.status_code == 200


def test_chat_group(h_owner, client):
    r = client.post("/api/chat/conversations", headers=h_owner, json={
        "type": "internal", "title": "测试内部群", "member_ids": [2]})
    assert r.status_code == 201, r.text
    conv = r.json()["id"]
    NEXT["conv"] = conv

    threads = client.get("/api/chat/threads", headers=h_owner)
    assert threads.status_code == 200
    assert any(x["id"] == conv for x in threads.json()["items"])

    m = client.post(f"/api/chat/conversations/{conv}/messages", headers=h_owner,
                    json={"body": "周会：把 65W 项目排期过一遍"})
    assert m.status_code == 201
    msgs = client.get(f"/api/chat/conversations/{conv}/messages", headers=h_owner)
    assert msgs.status_code == 200
    assert msgs.json()["items"][0]["body"].startswith("周会")

    card = client.post(f"/api/chat/conversations/{conv}/messages", headers=h_owner,
                       json={"body": "合同 HT-2026-0001", "msg_type": "contract", "ref_id": 1})
    assert card.status_code == 201
    items = client.get(f"/api/chat/conversations/{conv}/messages", headers=h_owner).json()["items"]
    assert items[-1]["msg_type"] == "contract"

    bad = client.post(f"/api/chat/conversations/{conv}/messages", headers=h_owner,
                      json={"body": "x", "msg_type": "什么"})
    assert bad.status_code == 422


def test_chat_group_members(h_owner, client):
    conv = NEXT["conv"]
    detail = client.get(f"/api/chat/conversations/{conv}", headers=h_owner)
    assert detail.status_code == 200
    assert detail.json()["members"]


def test_chat_outsider_forbidden(h_member, client):
    conv = NEXT["conv"]
    assert client.get(f"/api/chat/conversations/{conv}", headers=h_member).status_code == 403


def test_client_portal(h_customer, client):
    s = client.get("/api/client/summary", headers=h_customer)
    assert s.status_code == 200, s.text
    body = s.json()
    assert body["company"]["name"] == "测试乙方制造有限公司"
    assert "kpi" in body and "contracts" in body
    assert client.get("/api/client/projects", headers=h_customer).status_code == 200
    assert client.get("/api/client/contracts", headers=h_customer).status_code == 200


def test_client_demand_and_wall(h_customer, client):
    r = client.post("/api/client/demands", headers=h_customer, json={
        "title": "求购 PCB 打样 500 片", "category": "消费电子", "budget": "2-4 元/片"})
    assert r.status_code == 201, r.text
    posts = client.get("/api/posts?q=求购 PCB 打样").json()
    items = posts["items"] if isinstance(posts, dict) else posts
    assert items and any("求购 PCB 打样" in x["title"] for x in items)


def test_client_only_for_customer(h_owner, client):
    assert client.get("/api/client/summary", headers=h_owner).status_code == 403


def test_prefs_roundtrip(h_owner, client):
    r = client.put("/api/me/prefs", headers=h_owner,
                   json={"font": "lg", "width": "std", "density": "compact", "palette": "jade"})
    assert r.status_code == 200
    assert client.get("/api/me/prefs", headers=h_owner).json()["font"] == "lg"


def test_agenda(h_owner, client):
    a = client.get("/api/agenda", headers=h_owner)
    assert a.status_code == 200
    body = a.json()
    assert "tasks" in body and "contracts" in body and "is_manager" in body
