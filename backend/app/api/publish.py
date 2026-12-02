from __future__ import annotations

import csv
import io
import json
import os
import re

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.orm import Session

from ..models.models import User
from .deps import current_user, get_db

router = APIRouter(prefix="/api/publish", tags=["publish"])

DEMAND_KEYS = ("求购", "采购", "需要", "要找", "寻找", "求", "招", "外包", "定制", "询价")
AD_KEYS = ("供应", "提供", "承接", "厂家", "工厂", "可做", "可接", "现货", "批发", "代工", "报价")


def _rule_split(text: str) -> list[dict]:
    """无大模型时：按行/分句切分，按关键词判断是需求还是广告"""
    parts = [p.strip() for p in re.split(r"[\n\r]+|[；;。]", text or "") if p.strip()]
    out = []
    for p in parts:
        if len(p) < 4:
            continue
        typ = "广告" if any(k in p for k in AD_KEYS) and not any(k in p for k in DEMAND_KEYS) else "需求"
        out.append({
            "type": typ,
            "title": p[:60],
            "content": p if len(p) > 60 else "",
            "category": None,
            "region": None,
            "budget": None,
        })
    return out[:20]


def _ai_split(text: str) -> list[dict] | None:
    key = os.getenv("LLM_API_KEY")
    if not key:
        return None
    try:
        from openai import OpenAI
        client = OpenAI(api_key=key, base_url=os.getenv("LLM_BASE_URL", "https://api.deepseek.com"))
        prompt = (
            "把下面这段企业发布内容拆成若干条独立的『需求』或『广告』。\n"
            "只输出 JSON 数组，每项：{\"type\":\"需求/广告\",\"title\":\"20字内标题\","
            "\"content\":\"补充说明\",\"category\":\"品类\",\"region\":\"省份\",\"budget\":\"预算\"}\n"
            "无法确定的字段用 null。最多 15 条。\n\n" + text
        )
        resp = client.chat.completions.create(
            model=os.getenv("LLM_MODEL", "deepseek-chat"),
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2, max_tokens=1500,
        )
        raw = resp.choices[0].message.content.strip()
        m = re.search(r"\[.*\]", raw, re.S)
        if not m:
            return None
        data = json.loads(m.group(0))
        out = []
        for it in data[:15]:
            t = (it.get("type") or "需求").strip()
            out.append({
                "type": "广告" if "广告" in t or "供" in t else "需求",
                "title": (it.get("title") or "")[:60],
                "content": it.get("content"),
                "category": it.get("category"),
                "region": it.get("region"),
                "budget": it.get("budget"),
            })
        return [x for x in out if x["title"]]
    except Exception:
        return None


class ParseIn(BaseModel):
    text: str = Field(min_length=4, max_length=4000)
    default_type: str = Field(default="需求", pattern="^(需求|广告)$")


@router.post("/parse")
def parse(body: ParseIn, user: User = Depends(current_user)):
    """一句话 → 多条需求/广告草稿（大模型优先，失败回退规则拆分）"""
    ai = _ai_split(body.text)
    items = ai if ai else _rule_split(body.text)
    if not items:
        raise HTTPException(422, "没能识别出可发布的内容，请换种说法或换行分隔")
    for it in items:
        if not it.get("type"):
            it["type"] = body.default_type
    return {"degraded": ai is None, "count": len(items), "items": items}


class DraftItem(BaseModel):
    type: str = Field(default="需求", pattern="^(需求|广告)$")
    title: str = Field(min_length=2, max_length=120)
    content: str | None = Field(default=None, max_length=2000)
    category: str | None = None
    region: str | None = None
    budget: str | None = None


class BulkIn(BaseModel):
    items: list[DraftItem] = Field(min_length=1, max_length=50)


@router.post("/bulk", status_code=201)
def bulk(items_or_body: BulkIn, user: User = Depends(current_user),
         db: Session = Depends(get_db)):
    """批量发布（一次多条）。管理员直接上线，其他角色待审核。"""
    status = "已发布" if user.role_code == "admin" else "待审核"
    ids = []
    for it in items_or_body.items:
        db.execute(text("""INSERT INTO posts(type,title,content,category,region,budget,
                           company_id,status,created_by)
                           VALUES (:t,:ti,:c,:cat,:r,:b,:co,:s,:u)"""),
                   {"t": it.type, "ti": it.title, "c": it.content, "cat": it.category,
                    "r": it.region, "b": it.budget, "co": user.company_id,
                    "s": status, "u": user.id})
        ids.append(db.execute(text("SELECT LAST_INSERT_ID()")).scalar())
    db.execute(text("INSERT INTO audit_logs(user_id, action, detail) VALUES (:u,'post.bulk',:d)"),
               {"u": user.id, "d": f"bulk {len(ids)} posts, status={status}"[:300]})
    db.commit()
    return {"count": len(ids), "ids": ids, "status": status,
            "hint": f"已提交 {len(ids)} 条（{'已上线' if status == '已发布' else '待管理员审核'}）"}


@router.post("/import", status_code=201)
async def import_posts(file: UploadFile = File(...), user: User = Depends(current_user),
                       db: Session = Depends(get_db)):
    """表格导入：CSV（表头：类型,标题,内容,分类,地区,预算）"""
    raw = await file.read()
    if len(raw) > 3 * 1024 * 1024:
        raise HTTPException(422, "文件过大（上限 3MB）")
    text_data = None
    for enc in ("utf-8-sig", "gbk", "utf-8"):
        try:
            text_data = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    if text_data is None:
        raise HTTPException(422, "无法识别编码，请存为 UTF-8/GBK 的 CSV")

    rows = list(csv.DictReader(io.StringIO(text_data)))
    if not rows:
        raise HTTPException(422, "表格里没有数据行")

    status = "已发布" if user.role_code == "admin" else "待审核"
    ids, errors = [], []
    for i, row in enumerate(rows, 2):
        title = (row.get("标题") or row.get("title") or "").strip()
        if not title:
            continue
        typ = (row.get("类型") or row.get("type") or "需求").strip()
        typ = "广告" if "广告" in typ else "需求"
        try:
            db.execute(text("""INSERT INTO posts(type,title,content,category,region,budget,
                               company_id,status,created_by)
                               VALUES (:t,:ti,:c,:cat,:r,:b,:co,:s,:u)"""),
                       {"t": typ, "ti": title[:120], "c": (row.get("内容") or "")[:2000] or None,
                        "cat": (row.get("分类") or "")[:30] or None,
                        "r": (row.get("地区") or "")[:30] or None,
                        "b": (row.get("预算") or "")[:40] or None,
                        "co": user.company_id, "s": status, "u": user.id})
            ids.append(db.execute(text("SELECT LAST_INSERT_ID()")).scalar())
        except Exception as exc:
            if len(errors) < 5:
                errors.append(f"第 {i} 行：{str(exc)[:60]}")
    db.execute(text("INSERT INTO audit_logs(user_id, action, detail) VALUES (:u,'post.import',:d)"),
               {"u": user.id, "d": f"import {len(ids)} posts"[:300]})
    db.commit()
    return {"count": len(ids), "ids": ids, "status": status, "errors": errors,
            "total_rows": len(rows)}
