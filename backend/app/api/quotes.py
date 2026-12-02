from __future__ import annotations

import random
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.orm import Session

from ..models.models import User
from .deps import current_user, get_db

router = APIRouter(prefix="/api/quotes", tags=["quotes"])


class QuoteIn(BaseModel):
    demand_id: int
    unit_price: float = Field(gt=0, le=10_000_000)
    unit: str = Field(default="件", max_length=10)
    moq_qty: int | None = Field(default=None, ge=0, le=10_000_000)
    lead_days: int | None = Field(default=None, ge=0, le=3650)
    payment_terms: str | None = Field(default=None, max_length=50)
    valid_days: int = Field(default=30, ge=1, le=365)
    note: str | None = Field(default=None, max_length=300)


@router.post("", status_code=201)
def submit_quote(body: QuoteIn, user: User = Depends(current_user),
                 db: Session = Depends(get_db)):
    """供应商对需求报价（同一需求同一企业只保留一份，重复提交即更新）"""
    if not user.company_id:
        raise HTTPException(422, "当前账号未绑定企业，无法报价")
    d = db.execute(text("SELECT * FROM demands WHERE id=:i"), {"i": body.demand_id}).mappings().first()
    if not d:
        raise HTTPException(404, "需求不存在")
    if d["company_id"] == user.company_id:
        raise HTTPException(422, "不能给自己的需求报价")

    db.execute(text("""INSERT INTO quotes(demand_id, supplier_company_id, user_id, unit_price,
                       unit, moq_qty, lead_days, payment_terms, valid_days, note, status)
                       VALUES (:d,:c,:u,:p,:un,:moq,:lead,:pay,:vd,:n,'待选')
                       ON DUPLICATE KEY UPDATE unit_price=VALUES(unit_price),
                         unit=VALUES(unit), moq_qty=VALUES(moq_qty), lead_days=VALUES(lead_days),
                         payment_terms=VALUES(payment_terms), valid_days=VALUES(valid_days),
                         note=VALUES(note), created_at=NOW(), status='待选'"""),
               {"d": body.demand_id, "c": user.company_id, "u": user.id,
                "p": body.unit_price, "un": body.unit, "moq": body.moq_qty,
                "lead": body.lead_days, "pay": body.payment_terms,
                "vd": body.valid_days, "n": body.note})
    qid = db.execute(text("SELECT id FROM quotes WHERE demand_id=:d AND supplier_company_id=:c"),
                     {"d": body.demand_id, "c": user.company_id}).scalar()
    db.execute(text("INSERT INTO audit_logs(user_id, action, detail) VALUES (:u,'quote.submit',:d)"),
               {"u": user.id, "d": f"quote#{qid} demand#{body.demand_id} {body.unit_price}"})
    db.commit()
    return {"id": qid, "ok": True, "hint": "报价已提交，等待采购方比价"}


@router.get("")
def list_quotes(demand_id: int = Query(...), user: User = Depends(current_user),
                db: Session = Depends(get_db)):
    """比价：返回该需求下所有报价，并算出总价、价差、综合推荐"""
    d = db.execute(text("SELECT * FROM demands WHERE id=:i"), {"i": demand_id}).mappings().first()
    if not d:
        raise HTTPException(404, "需求不存在")
    demand = dict(d)
    qty = demand.get("monthly_qty") or 0

    rows = [dict(r) for r in db.execute(text("""
        SELECT q.*, c.name AS company, c.city, c.scale, c.credit_code,
               c.certifications, u.real_name AS contact,
               EXISTS(SELECT 1 FROM users uu WHERE uu.company_id = c.id) AS claimed
        FROM quotes q
        JOIN companies c ON c.id = q.supplier_company_id
        LEFT JOIN users u ON u.id = q.user_id
        WHERE q.demand_id = :d ORDER BY q.unit_price ASC"""), {"d": demand_id}).mappings()]

    if not rows:
        return {"demand": demand, "total": 0, "items": [], "summary": None}

    prices = [float(r["unit_price"]) for r in rows]
    low, high = min(prices), max(prices)
    for r in rows:
        r["unit_price"] = float(r["unit_price"])
        r["total_price"] = round(r["unit_price"] * qty, 2) if qty else None
        r["price_gap"] = round((r["unit_price"] - low) / low * 100, 1) if low else 0
        # 综合分：价格 60% + 交期 20% + 起订量 20%
        p = 1 - (r["unit_price"] - low) / high if high > low else 1.0
        lead = r["lead_days"] or 30
        lead_s = 1.0 if lead <= 15 else max(0.3, 15 / lead)
        moq = r["moq_qty"] or qty or 1
        moq_s = 1.0 if (not qty or moq <= qty) else max(0.2, qty / moq)
        r["rank_score"] = round(100 * (0.6 * p + 0.2 * lead_s + 0.2 * moq_s), 1)
        if r["claimed"]:
            r["rank_score"] = min(100.0, r["rank_score"] + 3)

    best = max(rows, key=lambda x: x["rank_score"])
    summary = {
        "count": len(rows),
        "lowest": low, "highest": high,
        "spread": round((high - low) / low * 100, 1) if low else 0,
        "recommend_id": best["id"], "recommend_company": best["company"],
        "qty": qty, "unit": demand.get("unit") or "件",
    }
    rows.sort(key=lambda x: -x["rank_score"])
    return {"demand": demand, "total": len(rows), "items": rows, "summary": summary}


class SelectIn(BaseModel):
    note: str | None = Field(default=None, max_length=200)


@router.post("/{qid}/select")
def select_quote(qid: int, body: SelectIn | None = None,
                 user: User = Depends(current_user), db: Session = Depends(get_db)):
    """选定报价 → 生成对接(已签约) + 合同 + 应收，一条链走完"""
    q = db.execute(text("SELECT * FROM quotes WHERE id=:i"), {"i": qid}).mappings().first()
    if not q:
        raise HTTPException(404, "报价不存在")
    d = db.execute(text("SELECT * FROM demands WHERE id=:i"), {"i": q["demand_id"]}).mappings().first()
    if not d:
        raise HTTPException(404, "需求不存在")
    # 只有需求方（或平台管理员）能选定
    if user.role_code != "admin" and user.company_id != d["company_id"]:
        raise HTTPException(403, "只有需求方可以选定报价")
    if q["status"] == "已选中":
        raise HTTPException(409, "该报价已被选定")

    qty = d["monthly_qty"] or 1
    amount = round(float(q["unit_price"]) * qty, 2)
    no = f"D{datetime.now().strftime('%Y%m%d%H%M%S')}{random.randint(100, 999)}"
    title = f"[报价成交] {d['title'][:40]} · {qty}{q['unit'] or '件'}"

    db.execute(text("""INSERT INTO deals(deal_no,title,demand_id,buyer_company_id,
                       supplier_company_id,owner_id,status,amount)
                       VALUES (:no,:t,:d,:b,:s,:o,'已签约',:a)"""),
               {"no": no, "t": title, "d": d["id"], "b": d["company_id"],
                "s": q["supplier_company_id"], "o": user.id, "a": amount})
    did = db.execute(text("SELECT LAST_INSERT_ID()")).scalar()
    db.execute(text("""INSERT INTO deal_events(deal_id,from_status,to_status,note,operator_id)
                       VALUES (:d,NULL,'已签约',:n,:u)"""),
               {"d": did, "n": f"通过报价选定成交，单价 {q['unit_price']} 元", "u": user.id})

    cno = f"C{datetime.now().strftime('%Y%m%d%H%M%S')}{random.randint(100, 999)}"
    db.execute(text("""INSERT INTO contracts(contract_no,deal_id,title,amount,signed_at,status)
                       VALUES (:no,:d,:t,:a,NOW(),'生效中')"""),
               {"no": cno, "d": did, "t": title[:110], "a": amount})
    cid = db.execute(text("SELECT LAST_INSERT_ID()")).scalar()
    db.execute(text("""INSERT INTO receivables(contract_id,amount_due,due_date,status)
                       VALUES (:c,:a,:due,'未收')"""),
               {"c": cid, "a": amount,
                "due": (datetime.now().replace(microsecond=0)).date()})

    db.execute(text("UPDATE quotes SET status='未选中' WHERE demand_id=:d AND id<>:i"),
               {"d": d["id"], "i": qid})
    db.execute(text("UPDATE quotes SET status='已选中' WHERE id=:i"), {"i": qid})
    db.execute(text("UPDATE demands SET status='已成交' WHERE id=:i"), {"i": d["id"]})
    db.execute(text("INSERT INTO audit_logs(user_id, action, detail) VALUES (:u,'quote.select',:d)"),
               {"u": user.id, "d": f"quote#{qid} -> deal#{did} contract#{cid}"})
    db.commit()
    return {"ok": True, "deal_id": did, "deal_no": no, "contract_id": cid,
            "contract_no": cno, "amount": amount,
            "hint": "已生成对接、合同与应收，可在业务合同与财务台账查看"}


@router.get("/mine")
def my_quotes(user: User = Depends(current_user), db: Session = Depends(get_db)):
    if not user.company_id:
        return {"total": 0, "items": []}
    rows = [dict(r) for r in db.execute(text("""
        SELECT q.id, q.demand_id, q.unit_price, q.unit, q.lead_days, q.status, q.created_at,
               d.title AS demand_title, d.monthly_qty, d.unit AS demand_unit
        FROM quotes q JOIN demands d ON d.id = q.demand_id
        WHERE q.supplier_company_id = :c ORDER BY q.id DESC"""), {"c": user.company_id}).mappings()]
    for r in rows:
        r["unit_price"] = float(r["unit_price"])
    return {"total": len(rows), "items": rows}


# ---------------- 发货 / 签收 ----------------
class DeliveryIn(BaseModel):
    contract_id: int
    qty: int = Field(gt=0, le=10_000_000)
    note: str | None = Field(default=None, max_length=200)


@router.post("/deliveries", status_code=201)
def create_delivery(body: DeliveryIn, user: User = Depends(current_user),
                    db: Session = Depends(get_db)):
    c = db.execute(text("SELECT * FROM contracts WHERE id=:i"), {"i": body.contract_id}).mappings().first()
    if not c:
        raise HTTPException(404, "合同不存在")
    n = db.execute(text("SELECT COUNT(*) FROM deliveries WHERE contract_id=:c"),
                   {"c": body.contract_id}).scalar()
    batch = f"B{n + 1:02d}"
    db.execute(text("""INSERT INTO deliveries(contract_id,batch_no,qty,status,shipped_at,note)
                       VALUES (:c,:b,:q,'未签收',NOW(),:n)"""),
               {"c": body.contract_id, "b": batch, "q": body.qty, "n": body.note})
    db.execute(text("UPDATE contracts SET delivery_status='部分发出' WHERE id=:i"),
               {"i": body.contract_id})
    db.execute(text("INSERT INTO audit_logs(user_id, action, detail) VALUES (:u,'delivery.create',:d)"),
               {"u": user.id, "d": f"contract#{body.contract_id} {batch} qty={body.qty}"})
    db.commit()
    return {"ok": True, "batch_no": batch, "hint": "已登记发货，等待对方签收"}


class SignIn(BaseModel):
    signed_qty: int = Field(gt=0, le=10_000_000)
    note: str | None = Field(default=None, max_length=200)


@router.post("/deliveries/{did}/sign")
def sign_delivery(did: int, body: SignIn, user: User = Depends(current_user),
                  db: Session = Depends(get_db)):
    d = db.execute(text("SELECT * FROM deliveries WHERE id=:i"), {"i": did}).mappings().first()
    if not d:
        raise HTTPException(404, "发货批次不存在")
    remain = d["qty"] - (d["signed_qty"] or 0)
    if body.signed_qty > remain:
        raise HTTPException(422, f"签收数量超过剩余可签收量（剩 {remain}）")
    new_signed = (d["signed_qty"] or 0) + body.signed_qty
    status = "已签收" if new_signed >= d["qty"] else "部分签收"
    db.execute(text("""UPDATE deliveries SET signed_qty=:q, status=:s, signed_at=NOW(),
                       note=COALESCE(:n, note) WHERE id=:i"""),
               {"q": new_signed, "s": status, "n": body.note, "i": did})

    # 合同整体签收状态
    total = db.execute(text("SELECT COALESCE(SUM(qty),0) FROM deliveries WHERE contract_id=:c"),
                       {"c": d["contract_id"]}).scalar()
    signed = db.execute(text("SELECT COALESCE(SUM(signed_qty),0) FROM deliveries WHERE contract_id=:c"),
                        {"c": d["contract_id"]}).scalar()
    if total and signed >= total:
        cs = "已签收"
    elif signed > 0:
        cs = "部分签收"
    else:
        cs = "未签收"
    db.execute(text("UPDATE contracts SET delivery_status=:s WHERE id=:i"),
               {"s": cs, "i": d["contract_id"]})
    db.execute(text("INSERT INTO audit_logs(user_id, action, detail) VALUES (:u,'delivery.sign',:d)"),
               {"u": user.id, "d": f"delivery#{did} +{body.signed_qty} -> {status}"})
    db.commit()
    return {"ok": True, "status": status, "signed_qty": new_signed, "contract_status": cs}


@router.get("/deliveries")
def list_deliveries(contract_id: int = Query(...), user: User = Depends(current_user),
                    db: Session = Depends(get_db)):
    rows = [dict(r) for r in db.execute(text(
        "SELECT * FROM deliveries WHERE contract_id=:c ORDER BY id"), {"c": contract_id}).mappings()]
    total = sum(r["qty"] for r in rows)
    signed = sum(r["signed_qty"] or 0 for r in rows)
    return {"total": len(rows), "items": rows, "qty": total, "signed": signed,
            "progress": round(signed / total * 100, 1) if total else 0}
