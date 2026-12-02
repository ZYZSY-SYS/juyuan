from __future__ import annotations

import re
import time
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from ..models.models import User
from .deps import current_user, get_db

router = APIRouter(prefix="/api/matching", tags=["matching"])

# 权重：品类 .25 + 语义 .20 + 区域 .15 + 产能 .12 + 时效 .10 + 起订量 .10 + 交期 .08
W_CAT, W_SEM, W_REG, W_CAP = 0.25, 0.20, 0.15, 0.12
W_TIME, W_MOQ, W_LEAD = 0.10, 0.10, 0.08

_STOP = set("的了和与及或是有在为以其该本我等你他她它个条只吨万月份年月日需求采购供应提供能力产能资源企业公司有限科技股份")


def _bigrams(s: str) -> set[str]:
    s = re.sub(r"[^\u4e00-\u9fa5A-Za-z0-9]", "", s or "")
    return {s[i:i + 2] for i in range(len(s) - 1) if s[i] not in _STOP or s[i + 1] not in _STOP}


def _semantic(demand: dict, res: dict) -> float:
    """无大模型时的语义近似：字符二元组重合度（可解释、零依赖）"""
    a = _bigrams(f"{demand.get('title','')}{demand.get('description','')}")
    b = _bigrams(f"{res.get('title','')}{res.get('description','')}")
    if not a or not b:
        return 0.3
    return min(1.0, len(a & b) / max(1, min(len(a), len(b))))


def _score(demand: dict, res: dict) -> tuple[float, str, str]:
    cat = 1.0 if demand["category"] == res["category"] else 0.0
    sem = _semantic(demand, res)
    reg = 1.0 if res["region"] and res["region"] == demand["region"] else 0.3

    cap = 0.5
    if res["monthly_qty"] and demand["monthly_qty"]:
        cap = min(1.0, res["monthly_qty"] / demand["monthly_qty"])
    elif res["monthly_qty"]:
        cap = 0.8

    tm = 0.7
    if res["valid_until"] and demand["deadline"]:
        tm = 1.0 if res["valid_until"] >= demand["deadline"] else 0.6

    # 起订量：供应商 MOQ 越低越适合小单；未填按中性 0.6
    qty = demand.get("monthly_qty") or 0
    moq = res.get("moq_qty")
    if moq is None:
        moq_s = 0.6
        moq_txt = "起订量未填"
    elif not qty:
        moq_s = 1.0 if moq <= 1000 else 0.7
        moq_txt = f"起订 {moq} 件"
    elif moq <= qty:
        moq_s = 1.0
        moq_txt = f"起订 {moq} 件 ≤ 月需 {qty}"
    else:
        moq_s = max(0.15, qty / moq)
        moq_txt = f"起订 {moq} 件 > 月需 {qty}（需拼单）"

    # 交期：需求截止日还有多少天，供应商交期能否赶上；无截止日则看是否 ≤15 天
    lead = res.get("lead_days")
    days_left = None
    if demand.get("deadline"):
        days_left = (demand["deadline"] - datetime.now().date()).days
    if lead is None:
        lead_s = 0.6
        lead_txt = "交期未填"
    elif days_left is None:
        lead_s = 1.0 if lead <= 15 else 0.75
        lead_txt = f"交期 {lead} 天" + ("（≤15 天，可接急单）" if lead <= 15 else "")
    elif lead <= max(0, days_left):
        lead_s = 1.0
        lead_txt = f"交期 {lead} 天 ≤ 剩余 {days_left} 天"
    else:
        lead_s = max(0.15, max(0, days_left) / lead)
        lead_txt = f"交期 {lead} 天 > 剩余 {days_left} 天"

    total = 100 * (W_CAT * cat + W_SEM * sem + W_REG * reg + W_CAP * cap
                   + W_TIME * tm + W_MOQ * moq_s + W_LEAD * lead_s)

    # 语义太弱的组合打折：避免"同品类但用途完全不同"的供给挤进前列
    if sem < 0.15:
        total *= 0.75

    parts = [
        f"品类{'一致' if cat else '不一致'}（{demand['category']} vs {res['category']}）",
        f"语义相关度 {sem * 100:.0f}%",
        f"区域{'同省' if reg == 1.0 else '跨省'}（需 {demand['region']}／供 {res['region']}）",
        f"产能覆盖 {cap * 100:.0f}%",
        f"有效期{'覆盖' if tm >= 1.0 else '需确认'}",
        moq_txt,
        lead_txt,
    ]
    breakdown = " | ".join(f"{k}={v}" for k, v in
                           zip(["cat", "sem", "reg", "cap", "time", "moq", "lead"],
                               [cat, sem, reg, cap, tm, moq_s, lead_s]))
    return round(total, 1), "；".join(parts), breakdown


@router.get("/overview")
def overview(db: Session = Depends(get_db)):
    row = db.execute(text("""
        SELECT (SELECT COUNT(*) FROM companies) AS companies,
               (SELECT COUNT(*) FROM resources) AS resources,
               (SELECT COUNT(*) FROM demands)   AS demands,
               (SELECT COUNT(*) FROM matches)   AS matches,
               (SELECT COUNT(*) FROM company_tags) AS tags,
               (SELECT COUNT(DISTINCT tag) FROM company_tags) AS tag_kinds,
               (SELECT COUNT(*) FROM information_schema.tables
                 WHERE table_schema = DATABASE()) AS tables
    """)).mappings().first()
    return dict(row)


@router.get("/resources")
def list_resources(category: str | None = None, q: str | None = None, db: Session = Depends(get_db)):
    sql = """SELECT r.id, r.category, r.title, r.description, r.capacity, r.monthly_qty,
                    r.region, r.valid_until, c.name AS company, c.short_name
             FROM resources r JOIN companies c ON c.id = r.company_id WHERE 1=1"""
    params: dict = {}
    if category:
        sql += " AND r.category = :cat"
        params["cat"] = category
    if q:
        sql += " AND (r.title LIKE :q OR r.description LIKE :q)"
        params["q"] = f"%{q}%"
    sql += " ORDER BY r.id"
    return [dict(r) for r in db.execute(text(sql), params).mappings()]


@router.get("/demands")
def list_demands(category: str | None = None, db: Session = Depends(get_db)):
    sql = """SELECT d.id, d.category, d.title, d.description, d.monthly_qty, d.unit,
                    d.budget, d.region, d.deadline, d.status, c.name AS company, c.short_name
             FROM demands d JOIN companies c ON c.id = d.company_id WHERE 1=1"""
    params: dict = {}
    if category:
        sql += " AND d.category = :cat"
        params["cat"] = category
    sql += " ORDER BY d.id"
    return [dict(r) for r in db.execute(text(sql), params).mappings()]


@router.post("/match/{demand_id}")
def run_match(demand_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    t0 = time.time()
    demand = db.execute(text("SELECT * FROM demands WHERE id=:id"), {"id": demand_id}).mappings().first()
    if not demand:
        raise HTTPException(404, "需求不存在")
    demand = dict(demand)

    resources = [dict(r) for r in db.execute(text("""
        SELECT r.*, c.id AS company_id, c.name AS company_name,
               c.moq_qty, c.lead_days, c.oem_support, c.sample_support
        FROM resources r
        JOIN companies c ON c.id = r.company_id
        WHERE r.status = '在供'
    """)).mappings()]

    results = []
    for res in resources:
        score, reason, breakdown = _score(demand, res)
        if score < 30:
            continue
        db.execute(text("""
            INSERT INTO matches(demand_id, resource_id, score, reason, breakdown, degraded, status)
            VALUES (:d, :r, :s, :why, :bd, 1, '待确认')
            ON DUPLICATE KEY UPDATE score=VALUES(score), reason=VALUES(reason),
                                    breakdown=VALUES(breakdown), degraded=1
        """), {"d": demand_id, "r": res["id"], "s": score, "why": reason, "bd": breakdown})
        results.append({"resource_id": res["id"], "company": res["company_name"],
                        "supplier_company_id": res["company_id"],
                        "title": res["title"], "category": res["category"],
                        "capacity": res["capacity"], "region": res["region"],
                        "score": score, "reason": reason})

    ms = int((time.time() - t0) * 1000)
    db.execute(text("INSERT INTO match_logs(demand_id, matched, duration_ms, degraded) "
                    "VALUES (:d, :m, :ms, 1)"), {"d": demand_id, "m": len(results), "ms": ms})
    db.commit()
    results.sort(key=lambda x: x["score"], reverse=True)
    return {"demand": {"id": demand_id, "buyer_company_id": demand["company_id"], "title": demand["title"], "category": demand["category"],
                       "region": demand["region"], "monthly_qty": demand["monthly_qty"]},
            "count": len(results), "elapsed_ms": ms, "degraded": True, "matches": results}


@router.get("/matches")
def list_matches(demand_id: int | None = None, db: Session = Depends(get_db)):
    sql = """SELECT m.id, m.demand_id, m.score, m.reason, m.degraded, m.status,
                    d.title AS demand_title, r.title AS resource_title, c.name AS company
             FROM matches m
             JOIN demands d ON d.id = m.demand_id
             JOIN resources r ON r.id = m.resource_id
             JOIN companies c ON c.id = r.company_id WHERE 1=1"""
    params: dict = {}
    if demand_id:
        sql += " AND m.demand_id = :d"
        params["d"] = demand_id
    sql += " ORDER BY m.score DESC LIMIT 50"
    return [dict(r) for r in db.execute(text(sql), params).mappings()]


@router.post("/script/{match_id}")
def gen_script(match_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    row = db.execute(text("""
        SELECT m.*, d.title AS demand_title, d.budget, d.monthly_qty AS d_qty,
               r.title AS resource_title, r.capacity, r.region,
               dc.name AS demand_company, sc.name AS supply_company, sc.contact_name
        FROM matches m
        JOIN demands d ON d.id = m.demand_id
        JOIN resources r ON r.id = m.resource_id
        JOIN companies dc ON dc.id = d.company_id
        JOIN companies sc ON sc.id = r.company_id
        WHERE m.id = :id
    """), {"id": match_id}).mappings().first()
    if not row:
        raise HTTPException(404, "匹配记录不存在")
    row = dict(row)
    script = (
        f"{row['contact_name'] or '您好'}，\n\n"
        f"我是平台对接专员。看到贵司在【{row['resource_title']}】上有产能资源"
        f"（{row['capacity'] or '产能充足'}，{row['region']}），"
        f"现有客户需求与贵司高度匹配：\n\n"
        f"· 需求方：{row['demand_company']}\n"
        f"· 采购内容：{row['demand_title']}\n"
        f"· 月需求量：{row['d_qty'] or '面议'}\n"
        f"· 预算区间：{row['budget'] or '面议'}\n\n"
        f"平台匹配置信度 {row['score']} 分，理由：{row['reason']}。\n\n"
        f"如方便，本周约 20 分钟线上沟通，我把需求方详细规格发您确认。"
    )
    return {"match_id": match_id, "degraded": True, "script": script}
