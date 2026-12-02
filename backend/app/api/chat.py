from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.orm import Session

from ..models.models import User
from .deps import current_user, get_db

router = APIRouter(prefix="/api/chat", tags=["chat"])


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


@router.get("/threads")
def threads(user: User = Depends(current_user), db: Session = Depends(get_db)):
    """我的会话列表：按对接单聚合，带最后一条消息与未读数"""
    if not user.company_id and user.role_code != "admin":
        return {"total": 0, "items": []}

    if user.role_code == "admin":
        cond, params = " 1=1 ", {}
    else:
        cond, params = " (d.buyer_company_id=:cid OR d.supplier_company_id=:cid) ", {"cid": user.company_id}

    rows = [dict(r) for r in db.execute(text(f"""
        SELECT d.id AS deal_id, d.deal_no, d.title, d.status, d.buyer_company_id, d.supplier_company_id,
               bc.name AS buyer_name, sc.name AS supplier_name,
               (SELECT m.body FROM messages m WHERE m.deal_id=d.id ORDER BY m.id DESC LIMIT 1) AS last_body,
               (SELECT m.created_at FROM messages m WHERE m.deal_id=d.id ORDER BY m.id DESC LIMIT 1) AS last_at,
               (SELECT COUNT(*) FROM messages m WHERE m.deal_id=d.id) AS msg_count,
               (SELECT COUNT(*) FROM messages m WHERE m.deal_id=d.id AND m.read_at IS NULL
                  AND m.from_user_id <> :uid) AS unread
        FROM deals d
        LEFT JOIN companies bc ON bc.id = d.buyer_company_id
        LEFT JOIN companies sc ON sc.id = d.supplier_company_id
        WHERE {cond}
        ORDER BY COALESCE(last_at, d.created_at) DESC LIMIT 50"""), {**params, "uid": user.id}).mappings()]
    total_unread = sum(r["unread"] or 0 for r in rows)
    return {"total": len(rows), "items": rows, "unread": total_unread}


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
    # 标记对方消息为已读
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
