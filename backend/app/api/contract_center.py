# -*- coding: utf-8 -*-
"""合同中心（工作者视角）

解决「合同繁多」：独立菜单 + 统计 + 多维筛选 + 主子合同树 + 到期提示。
"""
from __future__ import annotations

from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.orm import Session

from ..models.models import User
from .deps import current_user, get_db
from .workspace import is_manager

router = APIRouter(prefix="/api/contract-center", tags=["contracts"])

STATUSES = ["草稿", "待签", "已签", "履行中", "待验收", "已完成", "已终止"]

_SCOPE = """(ct.provider_company_id=:cid OR ct.customer_company_id=:cid
              OR ct.deal_id IN (SELECT d.id FROM deals d
                                WHERE d.buyer_company_id=:cid OR d.supplier_company_id=:cid))"""

_EMP_SCOPE = """(ct.owner_id=:uid
                 OR ct.project_id IN (SELECT m.project_id FROM project_members m WHERE m.user_id=:uid)
                 OR ct.customer_company_id=:cid)"""

_LIST_SQL = """
SELECT ct.id, ct.contract_no, ct.title, ct.amount, ct.status, ct.signed_at, ct.due_date,
       ct.contract_type, ct.parent_id, ct.project_id, ct.owner_id,
       COALESCE(ct.customer_company_id, d.buyer_company_id) AS customer_company_id,
       COALESCE(ct.provider_company_id, d.supplier_company_id) AS provider_company_id,
       cc.name AS customer_name, pc.name AS provider_name,
       u.real_name AS owner_name, p.name AS project_name,
       DATEDIFF(ct.due_date, CURDATE()) AS days_left,
       (SELECT COUNT(*) FROM contracts k WHERE k.parent_id=ct.id) AS order_count
FROM contracts ct
LEFT JOIN deals d ON d.id = ct.deal_id
LEFT JOIN companies cc ON cc.id = COALESCE(ct.customer_company_id, d.buyer_company_id)
LEFT JOIN companies pc ON pc.id = COALESCE(ct.provider_company_id, d.supplier_company_id)
LEFT JOIN users u ON u.id = ct.owner_id
LEFT JOIN projects p ON p.id = ct.project_id
"""


def _scope_sql(db: Session, user: User) -> tuple[str, dict]:
    if user.role_code == "admin":
        return "1=1", {}
    cid = user.company_id
    if not cid:
        return "1=0", {}
    if is_manager(db, user):
        return _SCOPE, {"cid": cid}
    return f"{_SCOPE} AND {_EMP_SCOPE}", {"cid": cid, "uid": user.id}


@router.get("")
def list_contracts(status: str | None = None, q: str | None = None,
                   customer_company_id: int | None = None, owner_id: int | None = None,
                   due_from: date | None = None, due_to: date | None = None,
                   amount_min: float | None = None, amount_max: float | None = None,
                   parent_id: int | None = None, only_root: bool = False,
                   view: str = "list",
                   user: User = Depends(current_user), db: Session = Depends(get_db)):
    where, params = _scope_sql(db, user)
    if status:
        where += " AND ct.status=:st"
        params["st"] = status
    if q:
        where += " AND (ct.contract_no LIKE :q OR ct.title LIKE :q OR cc.name LIKE :q OR pc.name LIKE :q)"
        params["q"] = f"%{q}%"
    if customer_company_id:
        where += " AND COALESCE(ct.customer_company_id,d.buyer_company_id)=:cc"
        params["cc"] = customer_company_id
    if owner_id:
        where += " AND ct.owner_id=:ow"
        params["ow"] = owner_id
    if due_from:
        where += " AND ct.due_date>=:df"
        params["df"] = due_from
    if due_to:
        where += " AND ct.due_date<=:dt"
        params["dt"] = due_to
    if amount_min is not None:
        where += " AND ct.amount>=:amin"
        params["amin"] = amount_min
    if amount_max is not None:
        where += " AND ct.amount<=:amax"
        params["amax"] = amount_max
    if parent_id:
        where += " AND ct.parent_id=:pa"
        params["pa"] = parent_id
    if only_root:
        where += " AND ct.parent_id IS NULL"
    sql = _LIST_SQL + f" WHERE {where} ORDER BY ct.status='已完成' ASC, ct.due_date IS NULL, ct.due_date, ct.id DESC LIMIT 300"
    rows = [dict(r) for r in db.execute(text(sql), params).mappings()]
    # 分组视图：按客户聚合
    groups: dict[int, dict] = {}
    for r in rows:
        key = r["customer_company_id"] or 0
        g = groups.setdefault(key, {"customer_company_id": key, "customer_name": r["customer_name"] or "未关联客户",
                                    "count": 0, "amount": 0.0, "items": []})
        g["count"] += 1
        g["amount"] += float(r["amount"] or 0)
        g["items"].append(r)
    return {"total": len(rows), "items": rows, "groups": list(groups.values()), "view": view}


@router.get("/stats")
def contract_stats(user: User = Depends(current_user), db: Session = Depends(get_db)):
    where, params = _scope_sql(db, user)
    rows = [dict(r) for r in db.execute(text(f"""
        SELECT ct.status, COUNT(*) n, COALESCE(SUM(ct.amount),0) amount,
               SUM(CASE WHEN ct.due_date IS NOT NULL AND ct.due_date<CURDATE()
                        AND ct.status NOT IN ('已完成','已终止') THEN 1 ELSE 0 END) overdue,
               SUM(CASE WHEN ct.due_date BETWEEN CURDATE() AND DATE_ADD(CURDATE(),INTERVAL 30 DAY) THEN 1 ELSE 0 END) soon
        FROM contracts ct LEFT JOIN deals d ON d.id=ct.deal_id
        WHERE {where} GROUP BY ct.status"""), params).mappings()]
    by_status = {r["status"]: {"count": r["n"], "amount": float(r["amount"])} for r in rows}
    total = sum(r["n"] for r in rows)
    amount = sum(float(r["amount"]) for r in rows)
    month = db.execute(text(f"""SELECT COALESCE(SUM(ct.amount),0) FROM contracts ct
        LEFT JOIN deals d ON d.id=ct.deal_id
        WHERE {where} AND ct.signed_at>=DATE_FORMAT(CURDATE(),'%Y-%m-01')"""), params).scalar()
    active = sum(v["count"] for k, v in by_status.items() if k in ("已签", "履行中", "待验收"))
    pending = by_status.get("待签", {}).get("count", 0) + by_status.get("草稿", {}).get("count", 0)
    soon = sum(r["soon"] or 0 for r in rows)
    overdue = sum(r["overdue"] or 0 for r in rows)
    return {"total": total, "amount": amount, "active": active, "pending": pending,
            "soon": soon, "overdue": overdue, "month_amount": float(month or 0),
            "by_status": by_status}


@router.get("/{cid}")
def contract_detail(cid: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    where, params = _scope_sql(db, user)
    params["cid_"] = cid
    row = db.execute(text(_LIST_SQL + f" WHERE ct.id=:cid_ AND {where}"),
                     params).mappings().first()
    if not row:
        raise HTTPException(404, "合同不存在或无权查看")
    ct = dict(row)
    ct["deliveries"] = [dict(r) for r in db.execute(text(
        "SELECT * FROM deliveries WHERE contract_id=:i ORDER BY id"), {"i": cid}).mappings()]
    ct["receivables"] = [dict(r) for r in db.execute(text(
        "SELECT * FROM receivables WHERE contract_id=:i ORDER BY id"), {"i": cid}).mappings()]
    ct["children"] = [dict(r) for r in db.execute(text(
        "SELECT id,contract_no,title,amount,status FROM contracts WHERE parent_id=:i ORDER BY id"),
        {"i": cid}).mappings()]
    if ct.get("parent_id"):
        ct["parent"] = dict(db.execute(text(
            "SELECT id,contract_no,title,amount,status FROM contracts WHERE id=:i"),
            {"i": ct["parent_id"]}).mappings().first() or {})
    if ct.get("project_id"):
        ct["project"] = dict(db.execute(text(
            "SELECT id,name,progress,health,due_date FROM projects WHERE id=:i"),
            {"i": ct["project_id"]}).mappings().first() or {})
    return ct


class ContractIn(BaseModel):
    title: str = Field(min_length=2, max_length=120)
    customer_company_id: int
    amount: float = 0
    contract_type: str = "订单"
    parent_id: int | None = None
    project_id: int | None = None
    owner_id: int | None = None
    signed_at: date | None = None
    due_date: date | None = None
    note: str | None = None


@router.post("", status_code=201)
def create_contract(body: ContractIn, user: User = Depends(current_user),
                    db: Session = Depends(get_db)):
    if not user.company_id:
        raise HTTPException(400, "请先加入企业")
    if not is_manager(db, user) and user.role_code != "admin":
        raise HTTPException(403, "只有管理者可以建合同")
    if body.contract_type not in ("框架", "订单"):
        raise HTTPException(422, "合同类型只能是框架或订单")
    if body.contract_type == "框架" and body.parent_id:
        raise HTTPException(422, "框架合同不能挂在别的合同下面")
    seq = db.execute(text("SELECT COUNT(*)+1 FROM contracts WHERE contract_no LIKE 'HT-%'")).scalar()
    no = f"HT-{date.today().year}-{seq:04d}"
    db.execute(text("""INSERT INTO contracts(contract_no,title,amount,status,contract_type,parent_id,
                       customer_company_id,provider_company_id,project_id,owner_id,signed_at,due_date,note)
                       VALUES (:no,:t,:a,'草稿',:tp,:pa,:cc,:pc,:pj,:ow,:sa,:dd,:n)"""),
               {"no": no, "t": body.title, "a": body.amount, "tp": body.contract_type,
                "pa": body.parent_id, "cc": body.customer_company_id, "pc": user.company_id,
                "pj": body.project_id, "ow": body.owner_id or user.id, "sa": body.signed_at,
                "dd": body.due_date, "n": body.note})
    cid = db.execute(text("SELECT LAST_INSERT_ID()")).scalar()
    if body.project_id:
        db.execute(text("UPDATE projects SET contract_id=:c WHERE id=:p"),
                   {"c": cid, "p": body.project_id})
    db.execute(text("INSERT INTO audit_logs(user_id,action,detail) VALUES (:u,'contract.create',:d)"),
               {"u": user.id, "d": f"contract#{cid} {body.title}"[:300]})
    db.commit()
    return {"id": cid, "contract_no": no}


class ContractPatch(BaseModel):
    title: str | None = None
    status: str | None = None
    amount: float | None = None
    owner_id: int | None = None
    signed_at: date | None = None
    due_date: date | None = None
    note: str | None = None
    project_id: int | None = None


@router.patch("/{cid}")
def patch_contract(cid: int, body: ContractPatch, user: User = Depends(current_user),
                   db: Session = Depends(get_db)):
    where, params = _scope_sql(db, user)
    params["cid_"] = cid
    row = db.execute(text(f"""SELECT ct.* FROM contracts ct LEFT JOIN deals d ON d.id=ct.deal_id
                              WHERE ct.id=:cid_ AND {where}"""), params).mappings().first()
    if not row:
        raise HTTPException(404, "合同不存在")
    if not is_manager(db, user) and row["owner_id"] != user.id and user.role_code != "admin":
        raise HTTPException(403, "只有负责人或管理者可以改合同")
    if body.status and body.status not in STATUSES:
        raise HTTPException(422, "合同状态不合法")
    sets, vals = [], {"cid": cid}
    for f in ("title", "status", "amount", "owner_id", "signed_at", "due_date", "note", "project_id"):
        v = getattr(body, f)
        if v is not None:
            sets.append(f"{f}=:{f}")
            vals[f] = v
    if not sets:
        return {"ok": True}
    db.execute(text(f"UPDATE contracts SET {','.join(sets)} WHERE id=:cid"), vals)
    db.commit()
    return {"ok": True}


class AssignIn(BaseModel):
    owner_id: int


@router.post("/{cid}/assign")
def assign_contract(cid: int, body: AssignIn, user: User = Depends(current_user),
                    db: Session = Depends(get_db)):
    if not is_manager(db, user):
        raise HTTPException(403, "只有管理者可以分配合同")
    target = db.get(User, body.owner_id)
    if not target or target.company_id != user.company_id:
        raise HTTPException(400, "只能分配给本公司成员")
    where, params = _scope_sql(db, user)
    params["cid_"] = cid
    exist = db.execute(text(f"SELECT ct.id FROM contracts ct LEFT JOIN deals d ON d.id=ct.deal_id WHERE ct.id=:cid_ AND {where}"),
                       params).scalar()
    if not exist:
        raise HTTPException(404, "合同不存在")
    db.execute(text("UPDATE contracts SET owner_id=:o WHERE id=:i"),
               {"o": body.owner_id, "i": cid})
    db.commit()
    return {"ok": True}
