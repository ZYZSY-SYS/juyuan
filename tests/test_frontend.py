"""前端页面冒烟 + CSS 变量完整性

后端 API 已有 125 条用例，但「聊天气泡错位」「需求广场详情框透明」这类问题都出在 CSS 上。
这里补三类回归：

1. 5 个页面都能 200 返回、HTML 完整；
2. 关键文案与结构还在（防止改版时误删）；
3. 每个页面的 <style> 里，var(--x) 用到的变量必须在本文件里定义，
   且 :root 里每条声明都只有一行（漏分号会让下一个变量被吞掉——就是弹窗透明的根因）。
"""
from __future__ import annotations

import pathlib
import re

import pytest

STATIC = pathlib.Path(__file__).resolve().parents[1] / "backend" / "static"

PAGES = {
    "/": "portal.html",
    "/app": "app.html",
    "/client": "client.html",
    "/wall": "wall.html",
    "/matching": "matching.html",
}


def _styles(html: str) -> str:
    return "\n".join(re.findall(r"(?s)<style>(.*?)</style>", html))


@pytest.mark.parametrize("path", list(PAGES))
def test_page_served(client, path):
    r = client.get(path)
    assert r.status_code == 200, path
    assert "text/html" in r.headers["content-type"]
    assert "</html>" in r.text


def test_worker_page_key_markup(client):
    html = client.get("/app").text
    for token in ("合同中心", "项目", "任务", "消息", "汇报", "拉群", "显示设置",
                  "chatWrap", "threadBody", "chatInput", "stFont"):
        assert token in html, f"/app 缺少关键内容：{token}"


def test_client_page_key_markup(client):
    html = client.get("/client").text
    for token in ("项目进度", "报价", "合同与验收", "消息", "显示设置", "confirmContract"):
        assert token in html, f"/client 缺少关键内容：{token}"


def test_wall_page_key_markup(client):
    html = client.get("/wall").text
    for token in ("detailMask", "dTitle", "dContent", "需求", "广告"):
        assert token in html, f"/wall 缺少关键内容：{token}"


@pytest.mark.parametrize("path", list(PAGES))
def test_css_vars_defined(client, path):
    html = client.get(path).text
    styles = _styles(html)
    assert styles, f"{path} 没有 <style>"
    defined = set(re.findall(r"(--[a-zA-Z0-9-]+)\s*:", styles))
    used = set(re.findall(r"var\(\s*(--[a-zA-Z0-9-]+)\s*\)", styles))
    missing = sorted(used - defined)
    assert not missing, f"{path} 用了未定义的 CSS 变量（会退回透明/继承色）：{missing}"


@pytest.mark.parametrize("path", list(PAGES))
def test_root_declarations_single_line(path):
    """:root 里一条声明只能占一行；漏分号会把下一行吞进上一个变量的值。"""
    text = (STATIC / PAGES[path]).read_text(encoding="utf-8")
    root = re.search(r":root\s*\{(.*?)\}", _styles(text), re.S)
    if not root:
        return
    for decl in [d.strip() for d in root.group(1).split(";") if d.strip()]:
        lines = [ln for ln in decl.splitlines() if ln.strip()]
        assert len(lines) == 1, f"{PAGES[path]} 的 :root 疑似漏分号：{lines[:2]}"


def test_ui_custom_closes_on_cancel():
    """uiCustom 的取消/确定必须走 _dlgClose，否则弹窗会留在屏幕上（之前踩过）。"""
    html = (STATIC / "app.html").read_text(encoding="utf-8")
    assert "m.querySelector('#dlgCancel').onclick = () => _dlgClose(null)" in html
    assert "m.querySelector('#dlgOk').onclick = () => _dlgClose(true)" in html
    assert "onclick = () => res(null)" not in html
    # 取消按钮应是次要样式（ghost），别和主按钮一样蓝
    assert '<button class="btn ghost" id="dlgCancel">取消</button>' in html


def test_company_picker_wired():
    """新建项目 / 申报项目 必须用企业搜索选择器；size=200 会 422 导致选不了企业"""
    html = (STATIC / "app.html").read_text(encoding="utf-8")
    assert "function bindCompanyPicker" in html
    assert "bindCompanyPicker('npCust')" in html
    assert "bindCompanyPicker('prCust')" in html
    assert "size=200" not in html
