"""需求拆解 + 智能匹配（11 例）"""
from __future__ import annotations


def test_breakdown_recharge(client, h_owner):
    r = client.post("/api/breakdown", headers=h_owner, json={"text": "我要做一款充电宝"})
    assert r.status_code == 200
    d = r.json()
    # v3：页面只保留最关键 6 个环节（规则模板原来 10 个）
    assert 4 <= d["item_count"] <= 6
    assert d["degraded"] is True          # 测试环境无 LLM key，走规则模板
    assert d["provider"] == "rule-engine"
    assert isinstance(d["items"], list)
    assert d["summary"]
    assert d["items"][0]["priority"] == "核心"
    assert all(len(it["candidates"]) <= 2 for it in d["items"])


def test_breakdown_items_have_candidates(client, h_owner):
    d = client.post("/api/breakdown", headers=h_owner, json={"text": "我要做电动车"}).json()
    assert d["items"]
    first = d["items"][0]
    for key in ("seq", "link", "item", "tags", "candidates"):
        assert key in first


def test_breakdown_short_text_rejected(client, h_owner):
    r = client.post("/api/breakdown", headers=h_owner, json={"text": "a"})
    assert r.status_code == 422


def test_breakdowns_list(client, h_owner):
    r = client.get("/api/breakdowns", headers=h_owner)
    assert r.status_code == 200
    assert isinstance(r.json(), list)


def test_breakdown_detail(client, h_owner):
    created = client.post("/api/breakdown", headers=h_owner, json={"text": "做光伏接线盒"}).json()
    r = client.get(f"/api/breakdowns/{created['id']}", headers=h_owner)
    assert r.status_code == 200
    assert r.json()["id"] == created["id"]


def test_breakdown_detail_404(client, h_owner):
    assert client.get("/api/breakdowns/999999", headers=h_owner).status_code == 404


def test_matching_overview(client, h_owner):
    r = client.get("/api/matching/overview", headers=h_owner)
    assert r.status_code == 200
    d = r.json()
    for key in ("companies", "resources", "demands", "matches", "tables"):
        assert key in d


def test_matching_demands_and_resources(client, h_owner):
    assert client.get("/api/matching/demands", headers=h_owner).status_code == 200
    assert client.get("/api/matching/resources", headers=h_owner).status_code == 200


def test_run_match_returns_reasons(client, h_owner):
    r = client.post("/api/matching/match/1", headers=h_owner)
    assert r.status_code == 200
    d = r.json()
    assert d["degraded"] is True
    assert d["count"] >= 1
    top = d["matches"][0]
    assert top["score"] > 0
    assert "品类" in top["reason"]
    # 评分纳入起订量与交期
    assert "起订" in top["reason"]
    assert "交期" in top["reason"]


def test_run_match_404(client, h_owner):
    assert client.post("/api/matching/match/999999", headers=h_owner).status_code == 404


def test_match_records_and_script(client, h_owner):
    client.post("/api/matching/match/1", headers=h_owner)
    lst = client.get("/api/matching/matches", params={"demand_id": 1}, headers=h_owner)
    assert lst.status_code == 200
    matches = lst.json()
    assert matches
    mid = matches[0]["id"]
    r = client.post(f"/api/matching/script/{mid}", headers=h_owner)
    assert r.status_code == 200
    assert r.json().get("script")
