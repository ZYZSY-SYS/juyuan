"""需求墙 / 广告位：公开可见、联系方式鉴权、发布、审核、联系成单（12 例）"""
from __future__ import annotations


def test_public_list_hides_contact(client):
    r = client.get("/api/posts", params={"limit": 50})
    assert r.status_code == 200
    d = r.json()
    assert d["logged_in"] is False
    assert d["total"] >= 1
    assert all("contact_phone" not in x for x in d["items"])


def test_logged_list_shows_contact(client, h_owner):
    r = client.get("/api/posts", params={"limit": 50}, headers=h_owner)
    assert r.status_code == 200
    d = r.json()
    assert d["logged_in"] is True
    assert any(x.get("contact_phone") for x in d["items"])


def test_filter_by_type(client):
    r = client.get("/api/posts", params={"type": "广告"})
    assert r.status_code == 200
    assert all(x["type"] == "广告" for x in r.json()["items"])


def test_detail_increments_views(client, db):
    with db.cursor() as cur:
        cur.execute("SELECT views FROM posts WHERE id=1")
        before = cur.fetchone()[0]
    r = client.get("/api/posts/1")
    assert r.status_code == 200
    with db.cursor() as cur:
        cur.execute("SELECT views FROM posts WHERE id=1")
        after = cur.fetchone()[0]
    assert after == before + 1


def test_detail_anonymous_hides_phone(client):
    r = client.get("/api/posts/2")
    assert r.status_code == 200
    d = r.json()
    assert d.get("login_required") is True
    assert "contact_phone" not in d


def test_detail_not_found(client):
    assert client.get("/api/posts/999999").status_code == 404


def test_create_post_as_sales_pending(client, h_member):
    r = client.post("/api/posts", headers=h_member,
                    json={"type": "需求", "title": "测试发布待审核内容", "content": "x"})
    assert r.status_code == 201
    assert r.json()["status"] == "待审核"


def test_create_post_as_admin_published(client, h_admin):
    r = client.post("/api/posts", headers=h_admin,
                    json={"type": "广告", "title": "管理员直接上线测试", "content": "x"})
    assert r.status_code == 201
    assert r.json()["status"] == "已发布"


def test_my_posts_only_mine(client, h_member):
    r = client.get("/api/posts/mine/list", headers=h_member)
    assert r.status_code == 200
    assert r.json()["total"] >= 1


def test_patch_own_post(client, h_member):
    created = client.post("/api/posts", headers=h_member,
                          json={"type": "需求", "title": "待修改标题00", "content": "x"}).json()
    r = client.patch(f"/api/posts/{created['id']}", headers=h_member,
                     json={"title": "已修改的标题内容"})
    assert r.status_code == 200
    assert r.json()["ok"] is True


def test_patch_others_post_forbidden(client, h_free):
    r = client.patch("/api/posts/2", headers=h_free, json={"title": "别人改我的帖子"})
    assert r.status_code == 403


def test_contact_creates_deal_and_counts(client, h_owner, db):
    with db.cursor() as cur:
        cur.execute("SELECT contacts FROM posts WHERE id=1")
        before = cur.fetchone()[0]
    r = client.post("/api/posts/1/contact", headers=h_owner)
    assert r.status_code == 200
    d = r.json()
    assert d["deal_id"] and d["deal_no"].startswith("D")
    with db.cursor() as cur:
        cur.execute("SELECT contacts FROM posts WHERE id=1")
        after = cur.fetchone()[0]
    assert after == before + 1


def test_contact_own_post_rejected(client, h_member):
    """member_b 属于企业 2，帖子 1 也是企业 2 发的"""
    r = client.post("/api/posts/1/contact", headers=h_member)
    assert r.status_code == 422


def test_admin_pending_and_approve(client, h_admin):
    r = client.get("/api/posts/admin/pending", headers=h_admin)
    assert r.status_code == 200
    pending = r.json()["items"]
    assert pending, "应至少有一条待审核"
    pid = pending[0]["id"]
    ok = client.patch(f"/api/posts/{pid}/status", headers=h_admin, json={"status": "已发布"})
    assert ok.status_code == 200 and ok.json()["status"] == "已发布"


def test_pending_requires_admin(client, h_member):
    assert client.get("/api/posts/admin/pending", headers=h_member).status_code == 403
