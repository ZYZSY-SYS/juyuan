"""修改密码前的身分验证：手机号 / 邮箱验证码、企业信息验证"""
from __future__ import annotations

import random
import secrets
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.orm import Session

from ..core.security import hash_password
from ..models.models import User
from .deps import current_user, get_db

router = APIRouter(prefix="/api/security", tags=["security"])

CODE_TTL_MIN = 10
TICKET_TTL_MIN = 15


def _mask_phone(p: str | None) -> str:
    if not p or len(p) < 7:
        return "未绑定手机号"
    return p[:3] + "****" + p[-4:]


def _mask_email(e: str | None) -> str:
    if not e or "@" not in e:
        return "未绑定邮箱"
    name, domain = e.split("@", 1)
    return (name[:2] + "***@" + domain) if len(name) > 2 else ("***@" + domain)


@router.get("/methods")
def methods(user: User = Depends(current_user), db: Session = Depends(get_db)):
    """返回当前账号可用的验证方式（手机号 / 企业信息 / 邮箱）"""
    co = None
    if user.company_id:
        co = db.execute(text("SELECT name, contact_name, contact_phone FROM companies WHERE id=:i"),
                        {"i": user.company_id}).mappings().first()
    phone = user.username if (user.username or "").isdigit() else (co["contact_phone"] if co else None)
    out = [{"key": "phone", "label": "手机号验证",
            "target": _mask_phone(phone), "available": bool(phone)}]
    if co:
        out.append({"key": "company", "label": "企业验证",
                    "target": co["name"], "available": True})
    out.append({"key": "email", "label": "邮箱验证",
                "target": _mask_email(getattr(user, "email", None)),
                "available": bool(getattr(user, "email", None))})
    return {"methods": out}


class SendIn(BaseModel):
    method: str = Field(pattern="^(phone|email)$")


@router.post("/send-code")
def send_code(body: SendIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    code = f"{random.randint(0, 999999):06d}"
    expires = datetime.now() + timedelta(minutes=CODE_TTL_MIN)
    db.execute(text("""INSERT INTO verify_codes(user_id, method, code, expires_at)
                       VALUES (:u,:m,:c,:e)"""),
               {"u": user.id, "m": body.method, "c": code, "e": expires})
    db.execute(text("INSERT INTO audit_logs(user_id, action, detail) VALUES (:u,'security.send_code',:d)"),
               {"u": user.id, "d": f"method={body.method}"})
    db.commit()
    # 演示环境没有接短信/邮件网关，直接返回验证码；生产应改为网关下发
    return {"ok": True, "demo_code": code,
            "hint": f"演示环境验证码为 {code}（正式环境将通过短信/邮件下发）",
            "expires_in": CODE_TTL_MIN * 60}


class CodeIn(BaseModel):
    method: str = Field(pattern="^(phone|email)$")
    code: str = Field(min_length=4, max_length=8)


@router.post("/verify-code")
def verify_code(body: CodeIn, user: User = Depends(current_user),
                db: Session = Depends(get_db)):
    row = db.execute(text("""SELECT id, code, expires_at FROM verify_codes
        WHERE user_id=:u AND method=:m AND used=0 ORDER BY id DESC LIMIT 1"""),
        {"u": user.id, "m": body.method}).mappings().first()
    if not row:
        raise HTTPException(422, "请先获取验证码")
    if row["expires_at"] < datetime.now():
        raise HTTPException(422, "验证码已过期，请重新获取")
    if str(row["code"]) != body.code.strip():
        raise HTTPException(400, "验证码不正确")
    db.execute(text("UPDATE verify_codes SET used=1 WHERE id=:i"), {"i": row["id"]})
    ticket = _issue_ticket(db, user.id, body.method)
    db.commit()
    return {"ok": True, "ticket": ticket, "hint": "验证通过，请设置新密码"}


class CompanyIn(BaseModel):
    company_name: str = Field(min_length=2, max_length=100)
    phone_tail: str = Field(min_length=4, max_length=4, pattern=r"^\d{4}$")


@router.post("/verify-company")
def verify_company(body: CompanyIn, user: User = Depends(current_user),
                   db: Session = Depends(get_db)):
    if not user.company_id:
        raise HTTPException(422, "当前账号未绑定企业，无法使用企业验证")
    co = db.execute(text("SELECT name, contact_phone FROM companies WHERE id=:i"),
                    {"i": user.company_id}).mappings().first()
    if not co:
        raise HTTPException(422, "企业信息不存在")
    if body.company_name.strip() != co["name"]:
        raise HTTPException(400, "企业名称不匹配")
    phone = (co["contact_phone"] or "").strip()
    if not phone or phone[-4:] != body.phone_tail:
        raise HTTPException(400, "手机号后四位不匹配")
    ticket = _issue_ticket(db, user.id, "company")
    db.commit()
    return {"ok": True, "ticket": ticket, "hint": "企业信息核验通过"}


def _issue_ticket(db: Session, user_id: int, method: str) -> str:
    ticket = secrets.token_urlsafe(24)
    db.execute(text("""INSERT INTO verify_tickets(user_id, ticket, method, expires_at)
                       VALUES (:u,:t,:m,:e)"""),
               {"u": user_id, "t": ticket, "m": method,
                "e": datetime.now() + timedelta(minutes=TICKET_TTL_MIN)})
    return ticket


class ChangeIn(BaseModel):
    ticket: str = Field(min_length=10, max_length=80)
    new_password: str = Field(min_length=6, max_length=64)


@router.post("/change-password")
def change_password(body: ChangeIn, user: User = Depends(current_user),
                    db: Session = Depends(get_db)):
    row = db.execute(text("""SELECT id, expires_at, used FROM verify_tickets
        WHERE user_id=:u AND ticket=:t ORDER BY id DESC LIMIT 1"""),
        {"u": user.id, "t": body.ticket}).mappings().first()
    if not row:
        raise HTTPException(422, "请先完成身份验证")
    if row["used"]:
        raise HTTPException(422, "该验证已使用，请重新验证")
    if row["expires_at"] < datetime.now():
        raise HTTPException(422, "验证已过期，请重新验证")
    db.execute(text("UPDATE users SET password_hash=:p WHERE id=:u"),
               {"p": hash_password(body.new_password), "u": user.id})
    db.execute(text("UPDATE verify_tickets SET used=1 WHERE id=:i"), {"i": row["id"]})
    db.execute(text("INSERT INTO audit_logs(user_id, action, detail) VALUES (:u,'security.change_pwd',:d)"),
               {"u": user.id, "d": "password changed after verification"})
    db.commit()
    return {"ok": True, "hint": "密码已修改，请用新密码登录"}
