"""员工申请加入项目 → 管理层审批

覆盖：可申请列表、提交/重复申请、同公司只读预览、审批权限、同意后成为成员、拒绝后可重新申请、待办聚合。
"""
from __future__ import annotations

import pytest
from passlib.context import CryptContext

pwd = CryptContext(schemes=["bcrypt"], deprecated="auto")
NEXT: dict = {}


def _login(client, username: str, password: str = "Test@123") -> dict:
    r = client.post("/api/auth/login", json={"username": username, "password": password})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


@pytest.fixture(scope="module")
def h_employee(client, db):
    """在测试库里加一个「测试甲方」的员工，上级是 owner_a"""
    cur = db.cursor()
    cur.execute("SELECT id FROM users WHERE username='worker1'")
    row = cur.fetchone()
    if not row:
        cur.execute("""INSERT INTO users(username,password_hash,real_name,role_code,company_id,
                       company_role,is_owner,perms,account_type,position,supervisor_id)
                       VALUES ('worker1',%s,'员工甲','sales',1,'member',0,'view','worker','跟单',2)""",
                    (pwd.hash("Test@123"),))
    return _login(client, "worker1")


def test_create_two_projects(h_owner, client):
    for key, name in (("a", "申请审批-项目A"), ("b", "申请审批-项目B")):
        r = client.post("/api/projects", headers=h_owner, json={
            "name": name, "customer_company_id": 2, "owner_id": 2, "due_date": "2027-03-01"})
        assert r.status_code == 201, r.text
        NEXT[key] = r.json()["id"]


def test_open_projects_list(h_employee, client):
    d = client.get("/api/projects/open", headers=h_employee)
    assert d.status_code == 200
    ids = [x["id"] for x in d.json()["items"]]
    assert NEXT["a"] in ids and NEXT["b"] in ids
    item = next(x for x in d.json()["items"] if x["id"] == NEXT["a"])
    assert item["my_app_status"] is None


def test_employee_cannot_open_others_project_without_apply(h_employee, client):
    # 只读预览：不是成员也能看基础信息，但不含任务/汇报
    r = client.get(f"/api/projects/{NEXT['a']}", headers=h_employee)
    assert r.status_code == 200
    body = r.json()
    assert body["preview"] is True
    assert body["is_member"] is False
    assert body["tasks"] == [] and body["reports"] == []


def test_apply_project(h_employee, client):
    r = client.post(f"/api/projects/{NEXT['a']}/apply", headers=h_employee,
                    json={"reason": "我做过同类交付，可以负责跟单"})
    assert r.status_code == 201, r.text
    assert r.json()["ok"] is True


def test_duplicate_apply(h_employee, client):
    r = client.post(f"/api/projects/{NEXT['a']}/apply", headers=h_employee, json={"reason": "再试"})
    assert r.status_code == 409


def test_my_applications(h_employee, client):
    d = client.get("/api/applications/mine", headers=h_employee).json()
    assert d["total"] == 1
    assert d["items"][0]["status"] == "待审批"


def test_manager_sees_pending(h_owner, client):
    d = client.get(f"/api/projects/{NEXT['a']}/applications", headers=h_owner).json()
    assert d["total"] == 1
    NEXT["aid"] = d["items"][0]["id"]
    detail = client.get(f"/api/projects/{NEXT['a']}", headers=h_owner).json()
    assert detail["can_review"] is True
    assert len(detail["applications"]) == 1
    agenda = client.get("/api/agenda", headers=h_owner).json()
    assert any(x["project_id"] == NEXT["a"] for x in agenda["pending_apps"])


def test_employee_cannot_review(h_employee, client):
    r = client.post(f"/api/applications/{NEXT['aid']}/review", headers=h_employee,
                    json={"approve": True})
    assert r.status_code == 403


def test_cross_company_apply_rejected(h_member, client):
    # member_b 属于测试乙方，不能申请测试甲方的项目
    assert client.get(f"/api/projects/{NEXT['a']}", headers=h_member).status_code == 404
    assert client.post(f"/api/projects/{NEXT['a']}/apply", headers=h_member,
                       json={"reason": "x"}).status_code == 404


def test_approve_and_become_member(h_owner, h_employee, client):
    r = client.post(f"/api/applications/{NEXT['aid']}/review", headers=h_owner,
                    json={"approve": True, "note": "欢迎加入"})
    assert r.status_code == 200, r.text
    assert r.json()["status"] == "已通过"
    detail = client.get(f"/api/projects/{NEXT['a']}", headers=h_employee).json()
    assert detail["is_member"] is True
    assert detail["preview"] is False
    # 再申请：已是成员
    assert client.post(f"/api/projects/{NEXT['a']}/apply", headers=h_employee,
                       json={"reason": "x"}).status_code == 409
    # 重复审批：已处理
    assert client.post(f"/api/applications/{NEXT['aid']}/review", headers=h_owner,
                       json={"approve": True}).status_code == 409


def test_reject_then_reapply(h_owner, h_employee, client):
    assert client.post(f"/api/projects/{NEXT['b']}/apply", headers=h_employee,
                       json={"reason": "申请 B"}).status_code == 201
    apps = client.get(f"/api/projects/{NEXT['b']}/applications", headers=h_owner).json()
    aid = apps["items"][0]["id"]
    r = client.post(f"/api/applications/{aid}/review", headers=h_owner,
                    json={"approve": False, "note": "本批人手够了"})
    assert r.status_code == 200 and r.json()["status"] == "已拒绝"
    mine = client.get("/api/applications/mine", headers=h_employee).json()
    item = next(x for x in mine["items"] if x["project_id"] == NEXT["b"])
    assert item["status"] == "已拒绝" and item["review_note"] == "本批人手够了"
    # 允许重新申请
    again = client.post(f"/api/projects/{NEXT['b']}/apply", headers=h_employee,
                        json={"reason": "重新申请"})
    assert again.status_code == 201 and again.json().get("reapply") is True

def test_withdraw_application(h_employee, client):
    mine = client.get("/api/applications/mine", headers=h_employee).json()
    pending = next(x for x in mine["items"] if x["project_id"] == NEXT["b"] and x["status"] == "待审批")
    r = client.delete(f"/api/applications/{pending['id']}", headers=h_employee)
    assert r.status_code == 200, r.text
    opens = client.get("/api/projects/open", headers=h_employee).json()
    item = next(x for x in opens["items"] if x["id"] == NEXT["b"])
    assert item["my_app_status"] is None
