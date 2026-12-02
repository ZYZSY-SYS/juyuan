"""企业库：检索、筛选、详情、联想、分面（12 例）"""
from __future__ import annotations


def test_search_by_keyword(client, h_owner):
    r = client.get("/api/companies", params={"q": "测试甲方"}, headers=h_owner)
    assert r.status_code == 200
    d = r.json()
    assert d["total"] >= 1
    assert any("测试甲方" in x["name"] for x in d["items"])


def test_search_no_result(client, h_owner):
    r = client.get("/api/companies", params={"q": "完全不存在的公司zzz"}, headers=h_owner)
    assert r.status_code == 200
    assert r.json()["total"] == 0


def test_filter_oem(client, h_owner):
    r = client.get("/api/companies", params={"oem": "true", "size": 50}, headers=h_owner)
    assert r.status_code == 200
    items = r.json()["items"]
    assert items and all(x["oem_support"] for x in items)


def test_filter_sample(client, h_owner):
    r = client.get("/api/companies", params={"sample": "true", "size": 50}, headers=h_owner)
    assert r.status_code == 200
    assert all(x["sample_support"] for x in r.json()["items"])


def test_filter_max_lead(client, h_owner):
    r = client.get("/api/companies", params={"max_lead": 10, "size": 50}, headers=h_owner)
    assert r.status_code == 200
    for x in r.json()["items"]:
        assert x["lead_days"] is not None and x["lead_days"] <= 10


def test_filter_max_moq(client, h_owner):
    r = client.get("/api/companies", params={"max_moq": 600, "size": 50}, headers=h_owner)
    assert r.status_code == 200
    for x in r.json()["items"]:
        assert x["moq_qty"] is not None and x["moq_qty"] <= 600


def test_search_pagination(client, h_owner):
    r = client.get("/api/companies", params={"size": 1}, headers=h_owner)
    assert r.status_code == 200
    d = r.json()
    assert len(d["items"]) <= 1
    assert d["size"] == 1


def test_size_over_limit_rejected(client, h_owner):
    r = client.get("/api/companies", params={"size": 500}, headers=h_owner)
    assert r.status_code == 422


def test_detail_fields(client, h_owner):
    # 用企业 3 断言（企业 1 的资料会被团队用例修改）
    r = client.get("/api/companies/3", headers=h_owner)
    assert r.status_code == 200
    d = r.json()
    for key in ("id", "name", "tags", "resources", "demands", "deals", "finance", "claimed"):
        assert key in d
    assert d["name"] == "测试丙方贸易有限公司"
    assert d["moq_qty"] == 100
    assert d["lead_days"] == 7


def test_detail_not_found(client, h_owner):
    r = client.get("/api/companies/999999", headers=h_owner)
    assert r.status_code == 404


def test_suggest_returns_lists(client, h_owner):
    r = client.get("/api/companies/suggest", params={"q": "测试"}, headers=h_owner)
    assert r.status_code == 200
    d = r.json()
    assert "companies" in d and "tags" in d


def test_facets_shape(client):
    r = client.get("/api/companies/facets")
    assert r.status_code == 200
    d = r.json()
    for key in ("total", "industries", "provinces", "scales"):
        assert key in d
    assert d["total"] >= 3
