from __future__ import annotations

import os

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from ..models.models import User
from .deps import current_user, get_db

router = APIRouter(prefix="/api", tags=["insight"])


@router.get("/finance/monthly")
def monthly(user: User = Depends(current_user), db: Session = Depends(get_db)):
    """按月汇总应收/已收/未收（P3）"""
    rows = [dict(r) for r in db.execute(text("""
        SELECT DATE_FORMAT(due_date, '%Y-%m') AS month,
               COUNT(*) AS cnt,
               COALESCE(SUM(amount_due),0) AS due,
               COALESCE(SUM(amount_paid),0) AS paid,
               COALESCE(SUM(amount_due - amount_paid),0) AS outstanding
        FROM receivables
        GROUP BY DATE_FORMAT(due_date, '%Y-%m')
        ORDER BY month""")).mappings()]
    return rows


@router.get("/finance/overdue")
def overdue(user: User = Depends(current_user), db: Session = Depends(get_db)):
    rows = [dict(r) for r in db.execute(text("""
        SELECT r.id, r.due_date, r.amount_due, r.amount_paid,
               DATEDIFF(CURDATE(), r.due_date) AS days_overdue,
               c.contract_no, c.title
        FROM receivables r JOIN contracts c ON c.id = r.contract_id
        WHERE r.status <> '已收' AND r.due_date < CURDATE()
        ORDER BY r.due_date""")).mappings()]
    return rows


# ---------------- AI 画像（规则版 + 可选模型） ----------------
def _rule_profile(co: dict, tags: list[str], res_cnt: int, dem_cnt: int, deal_cnt: int) -> dict:
    score = 40 + min(20, res_cnt * 10) + min(15, dem_cnt * 8) + min(20, deal_cnt * 7)
    if {"电池", "新能源", "储能"} & set(tags):
        score += 5
    level = "A" if score >= 80 else ("B" if score >= 60 else "C")
    labels = []
    if res_cnt:
        labels.append("供给方")
    if dem_cnt:
        labels.append("采购方")
    if deal_cnt:
        labels.append("已对接")
    if "汽车" in tags or "整车" in tags:
        labels.append("车企供应链")
    if "跨境" in tags or "外贸" in tags:
        labels.append("出海")
    summary = (f"该企业在【{'/'.join(tags[:4]) or '未标注'}】领域有布局，"
               f"当前在库资源 {res_cnt} 条、需求 {dem_cnt} 条、对接 {deal_cnt} 条，"
               f"综合评分 {score}，建议按 {level} 级客户维护。")
    return {"score": score, "level": level, "labels": labels, "summary": summary}


@router.get("/ai/profile/{cid}")
def ai_profile(cid: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    co = db.execute(text("SELECT * FROM companies WHERE id=:id"), {"id": cid}).mappings().first()
    if not co:
        raise HTTPException(404, "企业不存在")
    co = dict(co)
    tags = [r["tag"] for r in db.execute(text(
        "SELECT tag FROM company_tags WHERE company_id=:id"), {"id": cid}).mappings()]
    res_cnt = db.execute(text("SELECT COUNT(*) FROM resources WHERE company_id=:id"), {"id": cid}).scalar()
    dem_cnt = db.execute(text("SELECT COUNT(*) FROM demands WHERE company_id=:id"), {"id": cid}).scalar()
    deal_cnt = db.execute(text(
        "SELECT COUNT(*) FROM deals WHERE buyer_company_id=:id OR supplier_company_id=:id"),
        {"id": cid}).scalar()

    degraded = True
    provider = "rule-engine"
    result = _rule_profile(co, tags, res_cnt, dem_cnt, deal_cnt)

    key = os.getenv("LLM_API_KEY", "").strip()
    if key:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=key, base_url=os.getenv("LLM_BASE_URL", "https://api.deepseek.com"))
            prompt = (f"企业：{co['name']}；行业标签：{'、'.join(tags)}；"
                      f"资源{res_cnt}条，需求{dem_cnt}条，对接{deal_cnt}条。"
                      "请用 80 字内给出该企业的价值等级(A/B/C)、两个画像标签、一句跟进建议。")
            r = client.chat.completions.create(
                model=os.getenv("LLM_MODEL", "deepseek-chat"),
                messages=[{"role": "user", "content": prompt}], timeout=15)
            result["summary"] = r.choices[0].message.content.strip()
            degraded = False
            provider = "deepseek"
        except Exception as e:  # 降级：保留规则结果
            result["error"] = str(e)[:120]

    db.execute(text("INSERT INTO ai_call_log(scene, customer_id, provider, duration_ms, degraded, error_code) "
                    "VALUES ('company_profile', :c, :p, 0, :d, :e)"),
               {"c": cid, "p": provider, "d": 1 if degraded else 0,
                "e": result.get("error")})
    db.commit()
    return {"company_id": cid, "name": co["name"], **result,
            "degraded": degraded, "provider": provider}
