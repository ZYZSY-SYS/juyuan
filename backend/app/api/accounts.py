from __future__ import annotations

import random
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.orm import Session

from ..core.security import create_token, hash_password
from ..models.models import User
from .deps import current_user, get_db

router = APIRouter(prefix="/api/accounts", tags=["accounts"])


class RegisterIn(BaseModel):
    company_name: str = Field(min_length=2, max_length=100)
    city: str = Field(min_length=2, max_length=30)
    province: str | None = None
    industry: str | None = None
    contact_name: str = Field(min_length=1, max_length=30)
    phone: str = Field(pattern=r"^1\d{10}$")
    password: str = Field(min_length=6, max_length=64)
    main_products: str | None = Field(default=None, max_length=200)


@router.post("/register", status_code=201)
def register(body: RegisterIn, db: Session = Depends(get_db)):
    """企业自助入驻：建企业 + 建账号（角色 sales，绑定该企业）"""
    exists = db.execute(text("SELECT id FROM users WHERE username=:u"), {"u": body.phone}).scalar()
    if exists:
        raise HTTPException(409, "该手机号已注册，请直接登录")

    dup = db.execute(text("SELECT id FROM companies WHERE name=:n"), {"n": body.company_name}).scalar()
    if dup:
        raise HTTPException(409, "该企业已存在，请联系平台认领账号")

    db.execute(text("""INSERT INTO companies
        (name, short_name, industry, province, city, main_products, scale,
         contact_name, contact_phone, data_source)
        VALUES (:n,:s,:ind,:prov,:city,:mp,'未标注',:cn,:ph,'企业自填')"""),
        {"n": body.company_name, "s": body.company_name[:12], "ind": body.industry,
         "prov": body.province, "city": body.city, "mp": body.main_products,
         "cn": body.contact_name, "ph": body.phone})
    cid = db.execute(text("SELECT LAST_INSERT_ID()")).scalar()

    if body.industry:
        db.execute(text("INSERT IGNORE INTO company_tags(company_id,tag,kind,weight) "
                        "VALUES (:c,:t,'self',8)"), {"c": cid, "t": body.industry})

    db.execute(text("""INSERT INTO users(username,password_hash,real_name,role_code,company_id)
                       VALUES (:u,:p,:rn,'sales',:c)"""),
               {"u": body.phone, "p": hash_password(body.password),
                "rn": body.contact_name, "c": cid})
    uid = db.execute(text("SELECT LAST_INSERT_ID()")).scalar()
    db.execute(text("INSERT INTO audit_logs(user_id, action, detail) VALUES (:u,'account.register',:d)"),
               {"u": uid, "d": f"company#{cid} {body.company_name}"[:300]})
    db.commit()

    token = create_token(uid, "sales", None)
    return {"token": token, "company_id": cid, "username": body.phone,
            "user": {"id": uid, "name": body.contact_name, "role": "sales"},
            "hint": "注册成功，登录后即可发布需求与广告"}


@router.get("/me/company")
def my_company(user: User = Depends(current_user), db: Session = Depends(get_db)):
    if not user.company_id:
        return {"bound": False}
    co = db.execute(text("SELECT * FROM companies WHERE id=:i"),
                    {"i": user.company_id}).mappings().first()
    if not co:
        return {"bound": False}
    co = dict(co)
    co.pop("pinyin", None)
    co.pop("pinyin_abbr", None)
    co["bound"] = True
    return co


class CompanyPatch(BaseModel):
    industry: str | None = None
    main_products: str | None = Field(default=None, max_length=200)
    contact_name: str | None = None
    contact_phone: str | None = Field(default=None, pattern=r"^1\d{10}$")
    certifications: str | None = Field(default=None, max_length=200)
    export_markets: str | None = Field(default=None, max_length=100)


@router.patch("/me/company")
def update_company(body: CompanyPatch, user: User = Depends(current_user),
                   db: Session = Depends(get_db)):
    """企业维护自己的资料（联系方式由企业自己填，真实性由企业担保）"""
    if not user.company_id:
        raise HTTPException(422, "当前账号未绑定企业")
    fields = {k: v for k, v in body.model_dump().items() if v is not None}
    if not fields:
        return {"ok": True, "changed": 0}
    sets = ", ".join(f"{k}=:{k}" for k in fields)
    db.execute(text(f"UPDATE companies SET {sets} WHERE id=:cid"), {**fields, "cid": user.company_id})
    db.execute(text("INSERT INTO audit_logs(user_id, action, detail) VALUES (:u,'company.update',:d)"),
               {"u": user.id, "d": f"company#{user.company_id} {list(fields)}"[:300]})
    db.commit()
    return {"ok": True, "changed": len(fields)}

class ClaimIn(BaseModel):
    contact_name: str = Field(min_length=1, max_length=30)
    phone: str = Field(pattern=r"^1\d{10}$")
    password: str = Field(min_length=6, max_length=64)


@router.post("/claim/{cid}")
def claim(cid: int, body: ClaimIn, db: Session = Depends(get_db)):
    """企业认领：公开信息已入库，由企业本人认领后才补联系方式"""
    co = db.execute(text("SELECT * FROM companies WHERE id=:i"), {"i": cid}).mappings().first()
    if not co:
        raise HTTPException(404, "企业不存在")
    already = db.execute(text("SELECT username FROM users WHERE company_id=:i"), {"i": cid}).scalar()
    if already:
        raise HTTPException(409, "该企业已被认领，请用原账号登录或联系平台")
    if db.execute(text("SELECT id FROM users WHERE username=:u"), {"u": body.phone}).scalar():
        raise HTTPException(409, "该手机号已注册，请直接登录")

    db.execute(text("""INSERT INTO users(username,password_hash,real_name,role_code,company_id)
                       VALUES (:u,:p,:rn,'sales',:c)"""),
               {"u": body.phone, "p": hash_password(body.password),
                "rn": body.contact_name, "c": cid})
    uid = db.execute(text("SELECT LAST_INSERT_ID()")).scalar()
    db.execute(text("""UPDATE companies SET contact_name=:cn, contact_phone=:ph,
                       data_source=CONCAT(COALESCE(data_source,'公开信息'),'·企业认领')
                       WHERE id=:c"""), {"cn": body.contact_name, "ph": body.phone, "c": cid})
    db.execute(text("INSERT INTO audit_logs(user_id, action, detail) VALUES (:u,'company.claim',:d)"),
               {"u": uid, "d": f"company#{cid} {co['name']}"[:300]})
    db.commit()
    token = create_token(uid, "sales", None)
    return {"token": token, "company_id": cid, "username": body.phone,
            "user": {"id": uid, "name": body.contact_name, "role": "sales"},
            "hint": "认领成功，你现在可以维护企业资料并发布需求"}