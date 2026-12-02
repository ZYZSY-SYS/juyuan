"""认证与权限：登录、当前用户、token 校验（6 例）"""
from __future__ import annotations


def test_login_success(client):
    r = client.post("/api/auth/login", json={"username": "admin", "password": "Test@123"})
    assert r.status_code == 200
    body = r.json()
    assert body["access_token"]
    assert body["user"]["name"] == "平台管理员"
    assert body["token_type"] == "bearer"


def test_login_wrong_password(client):
    r = client.post("/api/auth/login", json={"username": "admin", "password": "wrongpass"})
    assert r.status_code == 401


def test_login_unknown_user(client):
    r = client.post("/api/auth/login", json={"username": "nobody", "password": "Test@123"})
    assert r.status_code == 401


def test_login_short_password_rejected(client):
    """密码长度不足由 Pydantic 拦截，返回 422"""
    r = client.post("/api/auth/login", json={"username": "admin", "password": "123"})
    assert r.status_code == 422


def test_me_requires_token(client):
    r = client.get("/api/auth/me")
    assert r.status_code in (401, 403)


def test_me_returns_profile(client, h_owner):
    r = client.get("/api/auth/me", headers=h_owner)
    assert r.status_code == 200
    body = r.json()
    assert body["username"] == "owner_a"
    assert body["name"] == "张三"


def test_bad_token_rejected(client):
    r = client.get("/api/auth/me", headers={"Authorization": "Bearer not-a-token"})
    assert r.status_code in (401, 403)
