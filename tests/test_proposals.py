"""项目申报：员工上报客户机会 → 管理层批准立项 / 驳回

覆盖：提交申报、我的/团队列表、工作台待办、权限、批准自动生成项目并加成员、重复审批、驳回、撤回。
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
def h_proposer(client, db):
    cur = db.cursor()
    cur.execute("SELECT id FROM users WHERE username='proposer1'")
    if not cur.fetchone():
        cur.execute("""INSERT INTO users(username,password_hash,real_name,role_code,company_id,
                       company_role,is_owner,perms,account_type,position,supervisor_id)
                       VALUES ('proposer1',%s,'申报人甲','sales',1,'member',0,'view','worker','售前',2)""",
                    (pwd.hash("Test@123"),))
    return _login(client, "proposer1")


def test_create_proposal(h_proposer, client):
    r = client.post("/api/proposals", headers=h_proposer, json={
        "name": "申报-客户A新品导入", "customer_company_id": 2,
        "description": "客户明年要上新品，预计首单 20 万", "expected_amount": 200000,
        "expected_due_date": "2027-04-01"})
    assert r.status_code == 201, r.text
    NEXT["pid"] = r.json()["id"]


def test_proposal_missing_customer(h_proposer, client):
    assert client.post("/api/proposals", headers=h_proposer, json={
        "name": "无效客户", "customer_company_id": 99999}).status_code == 404


def test_my_proposals(h_proposer, client):
    d = client.get("/api/proposals", headers=h_proposer).json()
    assert d["total"] == 1
    assert d["items"][0]["status"] == "待审批"
    assert d["items"][0]["customer_name"] == "测试乙方制造有限公司"


def test_manager_sees_and_agenda(h_owner, client):
    d = client.get("/api/proposals?scope=team", headers=h_owner).json()
    assert d["total"] >= 1
    agenda = client.get("/api/agenda", headers=h_owner).json()
    assert any(x["id"] == NEXT["pid"] for x in agenda["pending_proposals"])


def test_employee_cannot_review(h_proposer, client):
    r = client.post(f"/api/proposals/{NEXT['pid']}/review", headers=h_proposer,
                    json={"approve": True})
    assert r.status_code == 403


def test_cross_company_cannot_review(h_member, client):
    # member_b 属于另一家公司，且不是管理者
    r = client.post(f"/api/proposals/{NEXT['pid']}/review", headers=h_member,
                    json={"approve": True})
    assert r.status_code == 403


def test_approve_creates_project(h_owner, h_proposer, client):
    r = client.post(f"/api/proposals/{NEXT['pid']}/review", headers=h_owner,
                    json={"approve": True, "note": "同意立项"})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["status"] == "已批准"
    new_pid = body["project_id"]
    assert new_pid
    NEXT["new_pid"] = new_pid
    # 项目已生成，申报人是成员
    proj = client.get(f"/api/projects/{new_pid}", headers=h_proposer)
    assert proj.status_code == 200
    assert proj.json()["is_member"] is True
    assert proj.json()["name"] == "申报-客户A新品导入"
    # 我的申报里能看到生成的项目
    mine = client.get("/api/proposals", headers=h_proposer).json()
    item = next(x for x in mine["items"] if x["id"] == NEXT["pid"])
    assert item["status"] == "已批准" and item["project_id"] == new_pid


def test_review_twice_conflict(h_owner, client):
    r = client.post(f"/api/proposals/{NEXT['pid']}/review", headers=h_owner,
                    json={"approve": True})
    assert r.status_code == 409


def test_reject_proposal(h_proposer, h_owner, client):
    r = client.post("/api/proposals", headers=h_proposer, json={
        "name": "申报-客户B小单", "customer_company_id": 3, "description": "量太小"})
    pid = r.json()["id"]
    r = client.post(f"/api/proposals/{pid}/review", headers=h_owner,
                    json={"approve": False, "note": "毛利太低，暂不立项"})
    assert r.status_code == 200 and r.json()["status"] == "已驳回"
    mine = client.get("/api/proposals", headers=h_proposer).json()
    item = next(x for x in mine["items"] if x["id"] == pid)
    assert item["review_note"] == "毛利太低，暂不立项"
    # 已驳回不能撤回
    assert client.delete(f"/api/proposals/{pid}", headers=h_proposer).status_code == 409


def test_withdraw_proposal(h_proposer, client):
    r = client.post("/api/proposals", headers=h_proposer, json={
        "name": "申报-待撤回", "customer_company_id": 2})
    pid = r.json()["id"]
    assert client.delete(f"/api/proposals/{pid}", headers=h_proposer).status_code == 200
    mine = client.get("/api/proposals", headers=h_proposer).json()
    item = next(x for x in mine["items"] if x["id"] == pid)
    assert item["status"] == "已撤回"
    assert client.delete(f"/api/proposals/{pid}", headers=h_proposer).status_code == 409
