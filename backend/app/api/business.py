from __future__ import annotations

import random
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.orm import Session

from ..models.models import User
from .deps import current_user, get_db

router = APIRouter(prefix="/api", tags=["business"])

DEAL_STATUSES = ["待联系", "沟通中", "已报价", "已签约", "已终止"]


def _audit(db: Session, user: User, action: str, detail: str) -> None:
    db.execute(text("INSERT INTO audit_logs(user_id, action, detail) VALUES (:u,:a,:d)"),
               {"u": user.id, "a": action, "d": detail[:300]})


def _new_no(prefix: str) -> str:
    """年月日时分秒 + 3 位随机，避免同一秒建两条撞唯一键"""
    return f"{prefix}{datetime.now().strftime('%Y%m%d%H%M%S')}{random.randint(100, 999)}"


def _scope_sql(user: User, alias: str = "d") -> tuple[str, dict]:
    """数据范围：admin 全量 / 绑定企业的账号看本企业 / manager 本部门 / sales 仅本人"""
    if user.role_code == "admin":
        return " 1=1 ", {}
    if getattr(user, "company_id", None):
        return (f" ({alias}.buyer_company_id = :cid OR {alias}.supplier_company_id = :cid) ",
                {"cid": user.company_id})
    if user.role_code == "manager" and user.department_id:
        return " u.department_id = :dept ", {"dept": user.department_id}
    return f" {alias}.owner_id = :uid ", {"uid": user.id}


# ---------------- 对接 ----------------
@router.get("/deals")
def list_deals(status: str | None = None, q: str | None = None,
               limit: int = Query(50, ge=1, le=200),
               user: User = Depends(current_user), db: Session = Depends(get_db)):
    cond, params = _scope_sql(user, "d")
    sql = f"""SELECT d.*, b.name AS buyer_name, s.name AS supplier_name,
                     u.real_name AS owner_name, DATEDIFF(d.next_at, CURDATE()) AS days_left
              FROM deals d
              JOIN companies b ON b.id = d.buyer_company_id
              JOIN companies s ON s.id = d.supplier_company_id
              LEFT JOIN users u ON u.id = d.owner_id
              WHERE {cond}"""
    if status:
        sql += " AND d.status = :st"
        params["st"] = status
    if q:
        sql += " AND (d.title LIKE :q OR b.name LIKE :q OR s.name LIKE :q)"
        params["q"] = f"%{q}%"
    sql += " ORDER BY d.id DESC LIMIT :lim"
    params["lim"] = limit
    return [dict(r) for r in db.execute(text(sql), params).mappings()]


@router.get("/deals/{deal_id}")
def deal_detail(deal_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    deal = db.execute(text("""
        SELECT d.*, b.name AS buyer_name, s.name AS supplier_name, u.real_name AS owner_name
        FROM deals d
        JOIN companies b ON b.id = d.buyer_company_id
        JOIN companies s ON s.id = d.supplier_company_id
        LEFT JOIN users u ON u.id = d.owner_id
        WHERE d.id = :id"""), {"id": deal_id}).mappings().first()
    if not deal:
        raise HTTPException(404, "对接记录不存在")
    deal = dict(deal)
    # 越权判定：非 admin 且不是本人/本部门 -> 403
    if user.role_code != "admin":
        same_company = getattr(user, "company_id", None) in (
            deal["buyer_company_id"], deal["supplier_company_id"])
        owner_dept = db.execute(text("SELECT department_id FROM users WHERE id=:i"),
                                {"i": deal["owner_id"]}).scalar()
        allowed = (same_company or deal["owner_id"] == user.id
                   or (user.role_code == "manager" and owner_dept == user.department_id))
        if not allowed:
            raise HTTPException(403, "无权访问该对接记录")
    events = [dict(r) for r in db.execute(text("""
        SELECT e.*, u.real_name AS operator_name FROM deal_events e
        LEFT JOIN users u ON u.id = e.operator_id
        WHERE e.deal_id = :id ORDER BY e.id"""), {"id": deal_id}).mappings()]
    deal["events"] = events
    deal["statuses"] = DEAL_STATUSES
    return deal


class StatusIn(BaseModel):
    to_status: str = Field(min_length=1, max_length=20)
    note: str | None = None
    next_action: str | None = None
    next_at: str | None = None


@router.post("/deals/{deal_id}/status")
def change_status(deal_id: int, body: StatusIn,
                  user: User = Depends(current_user), db: Session = Depends(get_db)):
    if body.to_status not in DEAL_STATUSES:
        raise HTTPException(422, f"状态必须是 {DEAL_STATUSES} 之一")
    deal = db.execute(text("SELECT * FROM deals WHERE id=:id"), {"id": deal_id}).mappings().first()
    if not deal:
        raise HTTPException(404, "对接记录不存在")
    if user.role_code == "sales" and deal["owner_id"] != user.id:
        raise HTTPException(403, "只能操作自己负责的对接")
    old = deal["status"]
    db.execute(text("""UPDATE deals SET status=:st,
                       next_action=COALESCE(:na, next_action),
                       next_at=COALESCE(:nat, next_at) WHERE id=:id"""),
               {"st": body.to_status, "na": body.next_action,
                "nat": body.next_at, "id": deal_id})
    db.execute(text("""INSERT INTO deal_events(deal_id, from_status, to_status, note, operator_id)
                       VALUES (:d, :f, :t, :n, :u)"""),
               {"d": deal_id, "f": old, "t": body.to_status,
                "n": body.note or f"{old} → {body.to_status}", "u": user.id})
    _audit(db, user, "deal.status", f"deal#{deal_id} {old} -> {body.to_status}")
    db.commit()
    return {"ok": True, "from": old, "to": body.to_status}


class DealIn(BaseModel):
    title: str = Field(min_length=2, max_length=120)
    buyer_company_id: int
    supplier_company_id: int
    demand_id: int | None = None
    resource_id: int | None = None
    amount: float | None = None


@router.post("/deals", status_code=201)
def create_deal(body: DealIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    if body.buyer_company_id == body.supplier_company_id:
        raise HTTPException(422, "买方与供方不能是同一家企业")
    no = _new_no("D")
    db.execute(text("""INSERT INTO deals(deal_no,title,demand_id,resource_id,
                       buyer_company_id,supplier_company_id,owner_id,status,amount)
                       VALUES (:no,:t,:d,:r,:b,:s,:o,'待联系',:a)"""),
               {"no": no, "t": body.title, "d": body.demand_id, "r": body.resource_id,
                "b": body.buyer_company_id, "s": body.supplier_company_id,
                "o": user.id, "a": body.amount})
    did = db.execute(text("SELECT id FROM deals WHERE deal_no=:no"), {"no": no}).scalar()
    db.execute(text("""INSERT INTO deal_events(deal_id,from_status,to_status,note,operator_id)
                       VALUES (:d,NULL,'待联系','新建对接',:u)"""), {"d": did, "u": user.id})
    _audit(db, user, "deal.create", f"deal#{did} {body.title}")
    db.commit()
    return {"id": did, "deal_no": no}


# ---------------- 合同 ----------------
@router.get("/contracts")
def list_contracts(limit: int = Query(50, ge=1, le=200),
                   user: User = Depends(current_user), db: Session = Depends(get_db)):
    cond, params = _scope_sql(user, "d")
    sql = f"""SELECT c.*, d.deal_no, d.title AS deal_title,
                     (SELECT COUNT(*) FROM receivables r WHERE r.contract_id=c.id) AS receivable_count
              FROM contracts c
              LEFT JOIN deals d ON d.id = c.deal_id
              LEFT JOIN users u ON u.id = d.owner_id
              WHERE {cond} ORDER BY c.id DESC LIMIT :lim"""
    params["lim"] = limit
    return [dict(r) for r in db.execute(text(sql), params).mappings()]


class ContractIn(BaseModel):
    deal_id: int
    title: str = Field(min_length=2, max_length=120)
    amount: float
    due_date: str | None = None


@router.post("/contracts", status_code=201)
def create_contract(body: ContractIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    deal = db.execute(text("SELECT * FROM deals WHERE id=:i"), {"i": body.deal_id}).mappings().first()
    if not deal:
        raise HTTPException(404, "对接记录不存在")
    if user.role_code == "sales" and deal["owner_id"] != user.id:
        raise HTTPException(403, "只能为自己负责的对接建合同")
    no = _new_no("C")
    db.execute(text("""INSERT INTO contracts(contract_no,deal_id,title,amount,status,signed_at)
                       VALUES (:no,:d,:t,:a,'已签',CURDATE())"""),
               {"no": no, "d": body.deal_id, "t": body.title, "a": body.amount})
    cid = db.execute(text("SELECT id FROM contracts WHERE contract_no=:no"), {"no": no}).scalar()
    db.execute(text("""INSERT INTO receivables(contract_id,amount_due,amount_paid,due_date,status)
                       VALUES (:c,:a,0,:due,'未收')"""),
               {"c": cid, "a": body.amount, "due": body.due_date})
    _audit(db, user, "contract.create", f"contract#{cid} {body.title} {body.amount}")
    db.commit()
    return {"id": cid, "contract_no": no, "receivable_created": True}


# ---------------- 财务 ----------------
def _finance_scope(user: User) -> tuple[str, dict]:
    if user.role_code in ("admin", "finance"):
        return " 1=1 ", {}
    perms = (getattr(user, "perms", "") or "").split(",")
    if getattr(user, "company_id", None) and (getattr(user, "is_owner", 0) or "view_finance" in perms):
        return (" (d.buyer_company_id = :cid OR d.supplier_company_id = :cid) ",
                {"cid": user.company_id})
    if getattr(user, "company_id", None):
        return " 1=0 ", {}   # 企业成员但无财务权限 -> 看不到
    return _scope_sql(user, "d")


@router.get("/finance/summary")
def finance_summary(user: User = Depends(current_user), db: Session = Depends(get_db)):
    cond, params = _finance_scope(user)
    row = db.execute(text(f"""
        SELECT COALESCE(SUM(r.amount_due),0) AS due,
               COALESCE(SUM(r.amount_paid),0) AS paid,
               COALESCE(SUM(r.amount_due - r.amount_paid),0) AS outstanding,
               SUM(CASE WHEN r.status <> '已收' AND r.due_date < CURDATE() THEN 1 ELSE 0 END) AS overdue_count,
               COALESCE(SUM(CASE WHEN r.status <> '已收' AND r.due_date < CURDATE()
                                 THEN r.amount_due - r.amount_paid ELSE 0 END),0) AS overdue_amount
        FROM receivables r
        JOIN contracts c ON c.id = r.contract_id
        LEFT JOIN deals d ON d.id = c.deal_id
        LEFT JOIN users u ON u.id = d.owner_id
        WHERE {cond}"""), params).mappings().first()
    out = dict(row)
    for k in ("overdue_count",):
        out[k] = out[k] or 0
    return out


@router.get("/finance/receivables")
def list_receivables(status: str | None = None,
                     user: User = Depends(current_user), db: Session = Depends(get_db)):
    cond, params = _finance_scope(user)
    sql = f"""SELECT r.*, c.contract_no, c.title AS contract_title,
                     DATEDIFF(r.due_date, CURDATE()) AS days_left
              FROM receivables r
              JOIN contracts c ON c.id = r.contract_id
              LEFT JOIN deals d ON d.id = c.deal_id
              LEFT JOIN users u ON u.id = d.owner_id
              WHERE {cond}"""
    if status:
        sql += " AND r.status = :s"
        params["s"] = status
    sql += " ORDER BY r.due_date"
    from datetime import date
    rows = [dict(r) for r in db.execute(text(sql), params).mappings()]
    today = date.today()
    for r in rows:
        r["overdue"] = bool(r["status"] != "已收" and r["due_date"] and r["due_date"] < today)
    return rows


class PayIn(BaseModel):
    amount: float
    note: str | None = None


@router.post("/finance/receivables/{rid}/pay")
def register_payment(rid: int, body: PayIn,
                     user: User = Depends(current_user), db: Session = Depends(get_db)):
    rcv = db.execute(text("SELECT * FROM receivables WHERE id=:id FOR UPDATE"), {"id": rid}).mappings().first()
    if not rcv:
        raise HTTPException(404, "应收记录不存在")
    remain = round(float(rcv["amount_due"]) - float(rcv["amount_paid"]), 2)
    if body.amount <= 0 or body.amount > remain + 0.001:
        raise HTTPException(422, f"收款金额需在 0 到 {remain:.2f} 之间")
    # 防重复提交：同一应收、同一金额、10 秒内已有记录则拒绝
    dup = db.execute(text("""SELECT COUNT(*) FROM payments_in
        WHERE receivable_id=:r AND amount=:a AND created_at > NOW() - INTERVAL 10 SECOND"""),
        {"r": rid, "a": body.amount}).scalar()
    if dup:
        raise HTTPException(409, "疑似重复提交（10 秒内相同金额），请刷新确认")
    paid = round(float(rcv["amount_paid"]) + body.amount, 2)
    status = "已收" if paid >= float(rcv["amount_due"]) - 0.001 else "部分"
    db.execute(text("INSERT INTO payments_in(receivable_id,amount,paid_at,note) "
                    "VALUES (:r,:a,CURDATE(),:n)"),
               {"r": rid, "a": body.amount, "n": body.note})
    db.execute(text("UPDATE receivables SET amount_paid=:p, status=:s WHERE id=:id"),
               {"p": paid, "s": status, "id": rid})
    _audit(db, user, "finance.pay", f"receivable#{rid} +{body.amount} -> {status}")
    db.commit()
    return {"ok": True, "amount_paid": paid, "status": status}
