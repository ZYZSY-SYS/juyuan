# -*- coding: utf-8 -*-
"""顾客中心（甲方视角）

顾客只读 / 只确认：
  - 概览：进行中的合同、待确认、项目进度
  - 我的需求：发布需求（进需求广场）、看报价
  - 合同：查看、签收确认
  - 项目进度：时间线（不显示内部备注与员工汇报正文）
  - 消息：复用 /api/chat
"""
from __future__ import annotations

from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.orm import Session

from ..models.models import User
from .deps import current_user, get_db

router = APIRouter(prefix="/api/client", tags=["client"])


def _customer_company(user: User) -> int:
    if user.role_code == "admin":
        raise HTTPException(400, "管理员请用工作者工作台")
    if not user.company_id:
        raise HTTPException(400, "当前账号未归属企业")
    if user.account_type != "customer":
        raise HTTPException(403, "该接口仅顾客账号可用")
    return user.company_id


def _rows(rs) -> list[dict]:
    return [dict(r) for r in rs]


@router.get("/summary")
def summary(user: User = Depends(current_user), db: Session = Depends(get_db)):
    cid = _customer_company(user)
    company = dict(db.execute(text(
        "SELECT id,name,industry,province,city,address,contact_name,contact_phone,credit_code "
        "FROM companies WHERE id=:i"), {"i": cid}).mappings().first() or {})
    contracts = _rows(db.execute(text("""
        SELECT ct.id,ct.contract_no,ct.title,ct.amount,ct.status,ct.due_date,
               pc.name provider_name,
               DATEDIFF(ct.due_date,CURDATE()) days_left
        FROM contracts ct LEFT JOIN companies pc ON pc.id=ct.provider_company_id
        WHERE ct.customer_company_id=:c
        ORDER BY ct.status='已完成', ct.due_date IS NULL, ct.due_date LIMIT 20"""), {"c": cid}).mappings())
    projects = _rows(db.execute(text("""
        SELECT p.id,p.name,p.stage,p.progress,p.health,p.due_date,
               DATEDIFF(p.due_date,CURDATE()) days_left, pc.name provider_name
        FROM projects p LEFT JOIN companies pc ON pc.id=p.company_id
        WHERE p.customer_company_id=:c ORDER BY p.due_date IS NULL, p.due_date LIMIT 20"""),
        {"c": cid}).mappings())
    demands = _rows(db.execute(text("""
        SELECT d.id,d.title,d.category,d.status,d.deadline,
               (SELECT COUNT(*) FROM quotes q WHERE q.demand_id=d.id) quote_count
        FROM demands d WHERE d.company_id=:c ORDER BY d.id DESC LIMIT 20"""), {"c": cid}).mappings())
    quotes = _rows(db.execute(text("""
        SELECT q.id,q.demand_id,q.unit_price,q.unit,q.moq_qty,q.lead_days,q.status,q.note,
               q.created_at,d.title demand_title, sc.name supplier_name
        FROM quotes q JOIN demands d ON d.id=q.demand_id
        LEFT JOIN companies sc ON sc.id=q.supplier_company_id
        WHERE d.company_id=:c ORDER BY q.id DESC LIMIT 20"""), {"c": cid}).mappings())
    unread = db.execute(text("""
        SELECT COUNT(*) FROM messages m
        JOIN conversation_members cm ON cm.conversation_id=m.conversation_id AND cm.user_id=:u
        WHERE m.from_user_id<>:u AND (cm.last_read_at IS NULL OR m.created_at>cm.last_read_at)"""),
        {"u": user.id}).scalar() or 0
    active = [x for x in contracts if x["status"] in ("已签", "履行中", "待验收")]
    return {"company": company, "contracts": contracts, "projects": projects,
            "demands": demands, "quotes": quotes, "unread": unread,
            "kpi": {"active_contracts": len(active),
                    "pending_confirm": sum(1 for x in contracts if x["status"] in ("待签", "待验收")),
                    "amount": float(sum(x["amount"] or 0 for x in active)),
                    "projects": len(projects)}}


@router.get("/projects")
def projects(user: User = Depends(current_user), db: Session = Depends(get_db)):
    cid = _customer_company(user)
    rows = _rows(db.execute(text("""
        SELECT p.*, pc.name provider_name, u.real_name owner_name,
               DATEDIFF(p.due_date,CURDATE()) days_left
        FROM projects p LEFT JOIN companies pc ON pc.id=p.company_id
        LEFT JOIN users u ON u.id=p.owner_id
        WHERE p.customer_company_id=:c ORDER BY p.due_date IS NULL, p.due_date"""),
        {"c": cid}).mappings())
    return {"total": len(rows), "items": rows}


@router.get("/projects/{pid}")
def project(pid: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    cid = _customer_company(user)
    row = db.execute(text("""
        SELECT p.*, pc.name provider_name, u.real_name owner_name,
               DATEDIFF(p.due_date,CURDATE()) days_left
        FROM projects p LEFT JOIN companies pc ON pc.id=p.company_id
        LEFT JOIN users u ON u.id=p.owner_id
        WHERE p.id=:p AND p.customer_company_id=:c"""), {"p": pid, "c": cid}).mappings().first()
    if not row:
        raise HTTPException(404, "项目不存在")
    p = dict(row)
    # 只给客户看任务标题与状态，不给内部汇报正文
    p["timeline"] = _rows(db.execute(text("""
        SELECT t.title, t.status, t.due_date, t.progress
        FROM tasks t WHERE t.project_id=:p ORDER BY t.due_date IS NULL, t.due_date"""),
        {"p": pid}).mappings())
    p["contract"] = dict(db.execute(text("""
        SELECT id,contract_no,title,amount,status,due_date FROM contracts
        WHERE customer_company_id=:c AND (project_id=:p OR project_id IS NULL) ORDER BY id DESC LIMIT 1"""),
        {"c": cid, "p": pid}).mappings().first() or {})
    return p


@router.get("/contracts")
def contracts(user: User = Depends(current_user), db: Session = Depends(get_db)):
    cid = _customer_company(user)
    rows = _rows(db.execute(text("""
        SELECT ct.*, pc.name provider_name, p.name project_name,
               DATEDIFF(ct.due_date,CURDATE()) days_left
        FROM contracts ct LEFT JOIN companies pc ON pc.id=ct.provider_company_id
        LEFT JOIN projects p ON p.id=ct.project_id
        WHERE ct.customer_company_id=:c ORDER BY ct.id DESC"""), {"c": cid}).mappings())
    return {"total": len(rows), "items": rows}


@router.get("/contracts/{cid}")
def contract(cid: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    company = _customer_company(user)
    row = db.execute(text("""
        SELECT ct.*, pc.name provider_name, p.name project_name, p.progress project_progress
        FROM contracts ct LEFT JOIN companies pc ON pc.id=ct.provider_company_id
        LEFT JOIN projects p ON p.id=ct.project_id
        WHERE ct.id=:i AND ct.customer_company_id=:c"""), {"i": cid, "c": company}).mappings().first()
    if not row:
        raise HTTPException(404, "合同不存在")
    ct = dict(row)
    ct["deliveries"] = _rows(db.execute(text(
        "SELECT * FROM deliveries WHERE contract_id=:i ORDER BY id"), {"i": cid}).mappings())
    return ct


class ConfirmIn(BaseModel):
    note: str = Field(default="", max_length=300)


@router.post("/contracts/{cid}/confirm")
def confirm_contract(cid: int, body: ConfirmIn, user: User = Depends(current_user),
                     db: Session = Depends(get_db)):
    company = _customer_company(user)
    row = db.execute(text("SELECT * FROM contracts WHERE id=:i AND customer_company_id=:c"),
                     {"i": cid, "c": company}).mappings().first()
    if not row:
        raise HTTPException(404, "合同不存在")
    if row["status"] not in ("已签", "履行中", "待验收"):
        raise HTTPException(409, f"当前状态「{row['status']}」不能确认验收")
    db.execute(text("""UPDATE contracts SET status='已完成',
                       delivery_status='已签收', note=:n WHERE id=:i"""),
               {"n": body.note or "客户已确认验收", "i": cid})
    db.execute(text("INSERT INTO audit_logs(user_id,action,detail) VALUES (:u,'contract.confirm',:d)"),
               {"u": user.id, "d": f"contract#{cid} confirmed"[:300]})
    db.commit()
    return {"ok": True}


class DemandIn(BaseModel):
    title: str = Field(min_length=2, max_length=100)
    category: str = "其他"
    description: str | None = None
    budget: str | None = None
    monthly_qty: int | None = None
    unit: str | None = "件"
    deadline: date | None = None


@router.post("/demands", status_code=201)
def create_demand(body: DemandIn, user: User = Depends(current_user),
                  db: Session = Depends(get_db)):
    cid = _customer_company(user)
    co = db.execute(text("SELECT name,province,contact_name,contact_phone FROM companies WHERE id=:i"),
                    {"i": cid}).mappings().first()
    db.execute(text("""INSERT INTO demands(company_id,category,title,description,monthly_qty,unit,
                       budget,region,deadline,status) VALUES (:c,:cat,:t,:d,:q,:u,:b,:r,:dl,'待匹配')"""),
               {"c": cid, "cat": body.category, "t": body.title, "d": body.description,
                "q": body.monthly_qty, "u": body.unit, "b": body.budget,
                "r": (co or {}).get("province"), "dl": body.deadline})
    did = db.execute(text("SELECT LAST_INSERT_ID()")).scalar()
    # 同步到需求墙（公开广场）
    db.execute(text("""INSERT INTO posts(type,title,content,category,region,budget,company_id,
                       contact_name,contact_phone,status,created_by)
                       VALUES ('需求',:t,:d,:cat,:r,:b,:c,:cn,:cp,'已发布',:by)"""),
               {"t": body.title, "d": (body.description or "")[:2000], "cat": body.category,
                "r": (co or {}).get("province"), "b": body.budget, "c": cid,
                "cn": (co or {}).get("contact_name"), "cp": (co or {}).get("contact_phone"),
                "by": user.id})
    db.commit()
    return {"id": did, "ok": True}
