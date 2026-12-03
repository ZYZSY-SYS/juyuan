# -*- coding: utf-8 -*-
"""沟通中心：客户会话 / 内部群 / 拉群 / 卡片消息

新接口（推荐，前端在用）：
  GET   /api/chat/threads                     我的会话列表（含群）
  POST  /api/chat/conversations               建会话（客户单聊 / 内部群 / 拉群）
  POST  /api/chat/conversations/{id}/members  拉人进群
  GET   /api/chat/conversations/{id}          会话详情 + 成员
  GET   /api/chat/conversations/{id}/messages 消息（并标记已读）
  POST  /api/chat/conversations/{id}/messages 发消息

旧接口（按 deal 聚合）保留，兼容历史数据与既有测试。
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.orm import Session

from ..models.models import User
from .deps import current_user, get_db

router = APIRouter(prefix="/api/chat", tags=["chat"])

MSG_TYPES = ("text", "quote", "contract", "progress", "file")


# ---------------------------------------------------------------- 新：会话
def _member(db: Session, conv_id: int, user: User):
    return db.execute(text("SELECT * FROM conversation_members WHERE conversation_id=:c AND user_id=:u"),
                      {"c": conv_id, "u": user.id}).mappings().first()


def _conv(db: Session, conv_id: int, user: User) -> dict:
    if not _member(db, conv_id, user):
        raise HTTPException(403, "你不在这个会话里")
    row = db.execute(text("""
        SELECT cv.*, cc.name AS customer_name, pc.name AS provider_name,
               p.name AS project_name, p.id AS project_id
        FROM conversations cv
        LEFT JOIN companies cc ON cc.id=cv.customer_company_id
        LEFT JOIN companies pc ON pc.id=cv.provider_company_id
        LEFT JOIN projects p ON p.id=cv.project_id
        WHERE cv.id=:i"""), {"i": conv_id}).mappings().first()
    if not row:
        raise HTTPException(404, "会话不存在")
    return dict(row)


@router.get("/threads")
def threads(user: User = Depends(current_user), db: Session = Depends(get_db)):
    rows = [dict(r) for r in db.execute(text("""
        SELECT cv.id, cv.type, cv.title, cv.deal_id, cv.project_id, cv.customer_company_id,
               cv.provider_company_id,
               cc.name AS customer_name, pc.name AS provider_name, p.name AS project_name,
               (SELECT m.body FROM messages m WHERE m.conversation_id=cv.id ORDER BY m.id DESC LIMIT 1) AS last_body,
               (SELECT m.created_at FROM messages m WHERE m.conversation_id=cv.id ORDER BY m.id DESC LIMIT 1) AS last_at,
               (SELECT COUNT(*) FROM messages m WHERE m.conversation_id=cv.id) AS msg_count,
               (SELECT COUNT(*) FROM messages m WHERE m.conversation_id=cv.id AND m.from_user_id<>:u
                  AND (cm.last_read_at IS NULL OR m.created_at>cm.last_read_at)) AS unread,
               (SELECT COUNT(*) FROM conversation_members x WHERE x.conversation_id=cv.id) AS member_count
        FROM conversations cv
        JOIN conversation_members cm ON cm.conversation_id=cv.id AND cm.user_id=:u
        LEFT JOIN companies cc ON cc.id=cv.customer_company_id
        LEFT JOIN companies pc ON pc.id=cv.provider_company_id
        LEFT JOIN projects p ON p.id=cv.project_id
        ORDER BY COALESCE(last_at, cv.created_at) DESC LIMIT 100"""), {"u": user.id}).mappings()]
    return {"total": len(rows), "items": rows, "unread": sum(r["unread"] or 0 for r in rows)}


class ConvIn(BaseModel):
    type: str = "customer"
    title: str = Field(min_length=1, max_length=80)
    customer_company_id: int | None = None
    project_id: int | None = None
    deal_id: int | None = None
    member_ids: list[int] = []


@router.post("/conversations", status_code=201)
def create_conversation(body: ConvIn, user: User = Depends(current_user),
                        db: Session = Depends(get_db)):
    if body.type not in ("customer", "internal"):
        raise HTTPException(422, "会话类型不合法")
    if not user.company_id:
        raise HTTPException(400, "请先加入企业")
    mid = user.company_id
    customer_cid = body.customer_company_id
    provider_cid = mid
    if body.type == "customer" and not customer_cid:
        raise HTTPException(422, "客户会话需要指定客户企业")
    # 内部群一般由服务商发起；客户发起的客户会话，客户企业就是自己
    if body.type == "customer" and customer_cid == mid:
        provider_cid = None
    db.execute(text("""INSERT INTO conversations(type,title,deal_id,project_id,customer_company_id,
                       provider_company_id,created_by)
                       VALUES (:t,:ti,:d,:p,:cc,:pc,:by)"""),
               {"t": body.type, "ti": body.title, "d": body.deal_id, "p": body.project_id,
                "cc": customer_cid, "pc": provider_cid if body.type == "customer" else None,
                "by": user.id})
    conv_id = db.execute(text("SELECT LAST_INSERT_ID()")).scalar()
    members = {user.id}
    members.update(body.member_ids or [])
    if body.type == "customer" and customer_cid:
        # 客户企业的对接人默认全部入群（客户企业成员通常不多）
        rows = db.execute(text("SELECT id FROM users WHERE company_id=:c AND is_active=1"),
                          {"c": customer_cid}).scalars().all()
        members.update(rows)
    if body.type == "internal":
        # 内部群只允许本公司成员
        for uid in list(members):
            u = db.get(User, uid)
            if not u or u.company_id != mid:
                members.discard(uid)
    for uid in members:
        db.execute(text("INSERT IGNORE INTO conversation_members(conversation_id,user_id) VALUES (:c,:u)"),
                   {"c": conv_id, "u": uid})
    db.execute(text("INSERT INTO audit_logs(user_id,action,detail) VALUES (:u,'chat.create',:d)"),
               {"u": user.id, "d": f"conv#{conv_id} {body.title}"[:300]})
    db.commit()
    return {"id": conv_id, "ok": True}


class MembersIn(BaseModel):
    user_ids: list[int]


@router.post("/conversations/{conv_id}/members")
def add_members(conv_id: int, body: MembersIn, user: User = Depends(current_user),
                db: Session = Depends(get_db)):
    conv = _conv(db, conv_id, user)
    added = []
    for uid in body.user_ids:
        u = db.get(User, uid)
        if not u or not u.is_active:
            continue
        if conv["type"] == "internal" and u.company_id != user.company_id:
            continue
        db.execute(text("INSERT IGNORE INTO conversation_members(conversation_id,user_id) VALUES (:c,:u)"),
                   {"c": conv_id, "u": uid})
        added.append(uid)
    db.commit()
    return {"ok": True, "added": added}


@router.get("/conversations/{conv_id}")
def conversation_detail(conv_id: int, user: User = Depends(current_user),
                        db: Session = Depends(get_db)):
    conv = _conv(db, conv_id, user)
    conv["members"] = [dict(r) for r in db.execute(text("""
        SELECT u.id, u.real_name, u.position, u.company_id, c.name AS company_name, cm.joined_at
        FROM conversation_members cm JOIN users u ON u.id=cm.user_id
        LEFT JOIN companies c ON c.id=u.company_id
        WHERE cm.conversation_id=:i ORDER BY cm.id"""), {"i": conv_id}).mappings()]
    return conv


@router.get("/conversations/{conv_id}/messages")
def conv_messages(conv_id: int, user: User = Depends(current_user),
                  db: Session = Depends(get_db)):
    _conv(db, conv_id, user)
    rows = [dict(r) for r in db.execute(text("""
        SELECT m.id, m.body, m.created_at, m.from_user_id, m.from_company_id, m.msg_type, m.ref_id,
               m.read_at, u.real_name AS sender_name, c.name AS sender_company
        FROM messages m
        LEFT JOIN users u ON u.id=m.from_user_id
        LEFT JOIN companies c ON c.id=m.from_company_id
        WHERE m.conversation_id=:c ORDER BY m.id ASC LIMIT 300"""), {"c": conv_id}).mappings()]
    db.execute(text("UPDATE conversation_members SET last_read_at=NOW() WHERE conversation_id=:c AND user_id=:u"),
               {"c": conv_id, "u": user.id})
    db.execute(text("UPDATE messages SET read_at=NOW() WHERE conversation_id=:c AND read_at IS NULL AND from_user_id<>:u"),
               {"c": conv_id, "u": user.id})
    db.commit()
    return {"total": len(rows), "items": rows, "me": user.id, "conversation_id": conv_id}


class MsgIn2(BaseModel):
    body: str = Field(min_length=1, max_length=1000)
    msg_type: str = "text"
    ref_id: int | None = None


@router.post("/conversations/{conv_id}/messages", status_code=201)
def conv_send(conv_id: int, body: MsgIn2, user: User = Depends(current_user),
              db: Session = Depends(get_db)):
    conv = _conv(db, conv_id, user)
    if body.msg_type not in MSG_TYPES:
        raise HTTPException(422, "消息类型不合法")
    db.execute(text("""INSERT INTO messages(conversation_id,deal_id,from_user_id,from_company_id,
                       to_company_id,body,msg_type,ref_id)
                       VALUES (:c,:d,:u,:fc,:tc,:b,:mt,:ri)"""),
               {"c": conv_id, "d": conv.get("deal_id"), "u": user.id, "fc": user.company_id,
                "tc": conv.get("customer_company_id") if user.company_id != conv.get("customer_company_id")
                else conv.get("provider_company_id"),
                "b": body.body, "mt": body.msg_type, "ri": body.ref_id})
    mid = db.execute(text("SELECT LAST_INSERT_ID()")).scalar()
    db.execute(text("UPDATE conversations SET updated_at=NOW() WHERE id=:c"), {"c": conv_id})
    db.execute(text("INSERT INTO audit_logs(user_id, action, detail) VALUES (:u,'chat.send',:d)"),
               {"u": user.id, "d": f"conv#{conv_id} msg#{mid}"[:300]})
    db.commit()
    return {"id": mid, "ok": True}


# ---------------------------------------------------------------- 旧：按 deal
def _deal_for_user(db: Session, deal_id: int, user: User) -> dict:
    d = db.execute(text("SELECT * FROM deals WHERE id=:i"), {"i": deal_id}).mappings().first()
    if not d:
        raise HTTPException(404, "对接不存在")
    d = dict(d)
    allowed = (user.role_code == "admin" or d["owner_id"] == user.id
               or (user.company_id and user.company_id in (d["buyer_company_id"], d["supplier_company_id"])))
    if not allowed:
        raise HTTPException(403, "无权查看该对话")
    return d


@router.get("/{deal_id}")
def messages(deal_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    _deal_for_user(db, deal_id, user)
    rows = [dict(r) for r in db.execute(text("""
        SELECT m.id, m.body, m.created_at, m.from_user_id, m.from_company_id,
               u.real_name AS sender_name, c.name AS sender_company
        FROM messages m
        LEFT JOIN users u ON u.id = m.from_user_id
        LEFT JOIN companies c ON c.id = m.from_company_id
        WHERE m.deal_id = :d ORDER BY m.id ASC LIMIT 300"""), {"d": deal_id}).mappings()]
    db.execute(text("""UPDATE messages SET read_at=NOW()
                       WHERE deal_id=:d AND read_at IS NULL AND from_user_id<>:u"""),
               {"d": deal_id, "u": user.id})
    db.commit()
    return {"total": len(rows), "items": rows, "me": user.id}


class MsgIn(BaseModel):
    body: str = Field(min_length=1, max_length=1000)


@router.post("/{deal_id}", status_code=201)
def send(deal_id: int, body: MsgIn, user: User = Depends(current_user),
         db: Session = Depends(get_db)):
    d = _deal_for_user(db, deal_id, user)
    to_company = d["supplier_company_id"] if user.company_id == d["buyer_company_id"] else d["buyer_company_id"]
    db.execute(text("""INSERT INTO messages(deal_id, from_user_id, from_company_id, to_company_id, body)
                       VALUES (:d,:u,:fc,:tc,:b)"""),
               {"d": deal_id, "u": user.id, "fc": user.company_id,
                "tc": to_company, "b": body.body})
    mid = db.execute(text("SELECT LAST_INSERT_ID()")).scalar()
    db.execute(text("INSERT INTO audit_logs(user_id, action, detail) VALUES (:u,'chat.send',:d)"),
               {"u": user.id, "d": f"deal#{deal_id} msg#{mid}"[:300]})
    db.commit()
    return {"id": mid, "ok": True}
