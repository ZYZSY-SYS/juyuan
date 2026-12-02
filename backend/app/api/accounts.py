from __future__ import annotations

import csv
import io
import re
import random
from datetime import datetime

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.orm import Session

from ..core.security import create_token, hash_password
from ..models.models import User
from .deps import current_user, get_db

router = APIRouter(prefix="/api/accounts", tags=["accounts"])

PERM_LABELS = {
    "view": "查看企业信息",
    "edit_company": "维护企业资料",
    "publish": "发布需求/广告",
    "view_finance": "查看财务",
    "manage_member": "管理员工",
}
ALL_PERMS = ",".join(PERM_LABELS.keys())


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
    if db.execute(text("SELECT id FROM users WHERE username=:u"), {"u": body.phone}).scalar():
        raise HTTPException(409, "该手机号已注册，请直接登录")
    if db.execute(text("SELECT id FROM companies WHERE name=:n"), {"n": body.company_name}).scalar():
        raise HTTPException(409, "该企业已存在，请认领后使用")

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

    db.execute(text("""INSERT INTO users(username,password_hash,real_name,role_code,company_id,
                       company_role,is_owner,perms)
                       VALUES (:u,:p,:rn,'sales',:c,'owner',1,:perms)"""),
               {"u": body.phone, "p": hash_password(body.password), "rn": body.contact_name,
                "c": cid, "perms": ALL_PERMS})
    uid = db.execute(text("SELECT LAST_INSERT_ID()")).scalar()
    db.execute(text("INSERT INTO audit_logs(user_id, action, detail) VALUES (:u,'account.register',:d)"),
               {"u": uid, "d": f"company#{cid} {body.company_name}"[:300]})
    db.commit()
    token = create_token(uid, "sales", None)
    return {"token": token, "company_id": cid, "username": body.phone,
            "user": {"id": uid, "name": body.contact_name, "role": "sales", "is_owner": True},
            "hint": "注册成功，登录后即可发布需求与广告"}


@router.get("/me")
def me(user: User = Depends(current_user), db: Session = Depends(get_db)):
    co = None
    if user.company_id:
        co = db.execute(text("SELECT id,name,industry,province,city,contact_phone,data_source "
                             "FROM companies WHERE id=:i"), {"i": user.company_id}).mappings().first()
    return {"id": user.id, "username": user.username, "name": user.real_name,
            "email": getattr(user, "email", None),
            "position": getattr(user, "position", None),
            "role": user.role_code, "company_id": user.company_id,
            "is_owner": bool(getattr(user, "is_owner", 0)),
            "company_role": getattr(user, "company_role", "member"),
            "perms": (getattr(user, "perms", "") or "").split(",") if getattr(user, "perms", None) else [],
            "company": dict(co) if co else None}


@router.get("/permissions")
def permissions(user: User = Depends(current_user)):
    return {"all": [{"key": k, "label": v} for k, v in PERM_LABELS.items()]}


# ---------------- 员工管理 ----------------
@router.get("/members")
def list_members(user: User = Depends(current_user), db: Session = Depends(get_db)):
    if not user.company_id:
        return {"total": 0, "items": [], "hint": "当前账号未绑定企业"}
    rows = [dict(r) for r in db.execute(text("""
        SELECT id, username, real_name, company_role, is_owner, is_active, perms, created_at
        FROM users WHERE company_id=:c ORDER BY is_owner DESC, id"""), {"c": user.company_id}).mappings()]
    for r in rows:
        r["perms"] = (r["perms"] or "").split(",") if r["perms"] else []
        r["perm_labels"] = [PERM_LABELS.get(p, p) for p in r["perms"]]
    return {"total": len(rows), "items": rows, "can_manage": bool(getattr(user, "is_owner", 0))}


class MemberIn(BaseModel):
    name: str = Field(min_length=1, max_length=30)
    phone: str = Field(pattern=r"^1\d{10}$")
    password: str = Field(min_length=6, max_length=64)
    perms: list[str] = Field(default_factory=lambda: ["view", "publish"])


@router.post("/members", status_code=201)
def add_member(body: MemberIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    if not user.company_id:
        raise HTTPException(422, "当前账号未绑定企业")
    if not getattr(user, "is_owner", 0):
        raise HTTPException(403, "只有企业负责人可以添加员工")
    if db.execute(text("SELECT id FROM users WHERE username=:u"), {"u": body.phone}).scalar():
        raise HTTPException(409, "该手机号已存在")
    bad = [p for p in body.perms if p not in PERM_LABELS]
    if bad:
        raise HTTPException(422, f"未知权限: {bad}")

    db.execute(text("""INSERT INTO users(username,password_hash,real_name,role_code,company_id,
                       company_role,is_owner,perms)
                       VALUES (:u,:p,:rn,'sales',:c,'member',0,:perms)"""),
               {"u": body.phone, "p": hash_password(body.password), "rn": body.name,
                "c": user.company_id, "perms": ",".join(body.perms)})
    uid = db.execute(text("SELECT LAST_INSERT_ID()")).scalar()
    db.execute(text("INSERT INTO audit_logs(user_id, action, detail) VALUES (:u,'member.add',:d)"),
               {"u": user.id, "d": f"uid#{uid} {body.name} perms={body.perms}"[:300]})
    db.commit()
    return {"id": uid, "username": body.phone, "hint": f"员工已添加，用 {body.phone} 登录即可"}


class MemberPatch(BaseModel):
    name: str | None = None
    perms: list[str] | None = None
    is_active: bool | None = None


@router.patch("/members/{uid}")
def patch_member(uid: int, body: MemberPatch,
                 user: User = Depends(current_user), db: Session = Depends(get_db)):
    if not getattr(user, "is_owner", 0):
        raise HTTPException(403, "只有企业负责人可以调整权限")
    target = db.execute(text("SELECT * FROM users WHERE id=:i"), {"i": uid}).mappings().first()
    if not target or target["company_id"] != user.company_id:
        raise HTTPException(404, "员工不存在或不属于本企业")
    if target["is_owner"]:
        raise HTTPException(403, "不能修改企业负责人的权限")

    sets, params = [], {}
    if body.name:
        sets.append("real_name=:n")
        params["n"] = body.name
    if body.perms is not None:
        bad = [p for p in body.perms if p not in PERM_LABELS]
        if bad:
            raise HTTPException(422, f"未知权限: {bad}")
        sets.append("perms=:p")
        params["p"] = ",".join(body.perms)
    if body.is_active is not None:
        sets.append("is_active=:a")
        params["a"] = 1 if body.is_active else 0
    if not sets:
        return {"ok": True, "changed": 0}
    params["uid"] = uid
    db.execute(text(f"UPDATE users SET {', '.join(sets)} WHERE id=:uid"), params)
    db.execute(text("INSERT INTO audit_logs(user_id, action, detail) VALUES (:u,'member.patch',:d)"),
               {"u": user.id, "d": f"uid#{uid} {list(params.keys())}"[:300]})
    db.commit()
    return {"ok": True, "changed": len(sets)}


@router.delete("/members/{uid}")
def remove_member(uid: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    if not getattr(user, "is_owner", 0):
        raise HTTPException(403, "只有企业负责人可以移除员工")
    target = db.execute(text("SELECT * FROM users WHERE id=:i"), {"i": uid}).mappings().first()
    if not target or target["company_id"] != user.company_id:
        raise HTTPException(404, "员工不存在或不属于本企业")
    if target["is_owner"]:
        raise HTTPException(403, "不能移除企业负责人")
    db.execute(text("UPDATE users SET is_active=0 WHERE id=:i"), {"i": uid})
    db.execute(text("INSERT INTO audit_logs(user_id, action, detail) VALUES (:u,'member.remove',:d)"),
               {"u": user.id, "d": f"uid#{uid} disabled"[:300]})
    db.commit()
    return {"ok": True, "hint": "已停用（数据保留）"}


# ---------------- 企业资料 ----------------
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
    # 基础
    industry: str | None = Field(default=None, max_length=60)
    main_products: str | None = Field(default=None, max_length=200)
    certifications: str | None = Field(default=None, max_length=200)
    export_markets: str | None = Field(default=None, max_length=100)
    # 商务合作（决定能不能接单）
    moq_qty: int | None = Field(default=None, ge=0, le=10000000)
    lead_days: int | None = Field(default=None, ge=0, le=3650)
    monthly_capacity: str | None = Field(default=None, max_length=60)
    oem_support: bool | None = None
    sample_support: bool | None = None
    payment_terms: str | None = Field(default=None, max_length=50)
    price_note: str | None = Field(default=None, max_length=100)
    # 联系
    contact_name: str | None = Field(default=None, max_length=30)
    contact_phone: str | None = Field(default=None, pattern=r"^1\d{10}$")
    contact_position: str | None = Field(default=None, max_length=30)
    contact_wechat: str | None = Field(default=None, max_length=50)
    email: str | None = Field(default=None, max_length=100)
    # 资质
    patent_count: int | None = Field(default=None, ge=0, le=100000)
    export_license: bool | None = None


@router.patch("/me/company")
def update_company(body: CompanyPatch, user: User = Depends(current_user),
                   db: Session = Depends(get_db)):
    if not user.company_id:
        raise HTTPException(422, "当前账号未绑定企业")
    perms = (getattr(user, "perms", "") or "").split(",")
    if not getattr(user, "is_owner", 0) and "edit_company" not in perms:
        raise HTTPException(403, "没有维护企业资料的权限")
    fields = {k: v for k, v in body.model_dump().items() if v is not None}
    for k in ("oem_support", "sample_support", "export_license"):
        if k in fields:
            fields[k] = 1 if fields[k] else 0
    if not fields:
        return {"ok": True, "changed": 0}
    sets = ", ".join(f"{k}=:{k}" for k in fields)
    db.execute(text(f"UPDATE companies SET {sets} WHERE id=:cid"), {**fields, "cid": user.company_id})
    db.execute(text("INSERT INTO audit_logs(user_id, action, detail) VALUES (:u,'company.update',:d)"),
               {"u": user.id, "d": f"company#{user.company_id} {list(fields)}"[:300]})
    db.commit()
    return {"ok": True, "changed": len(fields)}


# ---------------- 批量导入企业（Excel/CSV） ----------------
ALIAS = {
    "企业名称": ("企业名称", "name", "公司名称"),
    "统一社会信用代码": ("统一社会信用代码", "信用代码", "credit_code"),
    "法定代表人": ("法定代表人", "法人", "legal_person"),
    "行业": ("行业", "企查查行业", "industry"),
    "省": ("省", "省份", "province"),
    "市": ("市", "城市", "city"),
    "成立年份": ("成立年份", "成立日期", "founded_year"),
    "注册资本万元": ("注册资本万元", "注册资本", "注册资本(万元)", "reg_capital"),
    "员工数": ("员工数", "员工人数", "参保人数", "employees"),
    "主营": ("主营", "主营产品", "main_products"),
    "认证": ("认证", "资质", "certifications"),
    "地址": ("地址", "注册地址", "address"),
    "标签": ("标签", "tags"),
    "规模": ("规模", "企业规模", "scale"),
}


def _pick(row: dict, key: str) -> str:
    for alias in ALIAS.get(key, (key,)):
        v = row.get(alias)
        if v not in (None, ""):
            return str(v).strip()
    return ""


def _parse_csv(raw: bytes) -> list[dict]:
    for enc in ("utf-8-sig", "gbk", "utf-8"):
        try:
            text_data = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    else:
        raise HTTPException(422, "无法识别文件编码，请存为 UTF-8 或 GBK 的 CSV")

    rows = list(csv.DictReader(io.StringIO(text_data)))
    if not rows:
        raise HTTPException(422, "文件里没有数据行")
    return rows


@router.post("/import/companies")
async def import_companies(file: UploadFile = File(...),
                           user: User = Depends(current_user),
                           db: Session = Depends(get_db)):
    """导入企业公开信息（CSV/Excel 导出的 CSV）。平台管理员或企业负责人可用。"""
    if user.role_code != "admin" and not getattr(user, "is_owner", 0):
        raise HTTPException(403, "只有平台管理员或企业负责人可以导入")
    raw = await file.read()
    if len(raw) > 5 * 1024 * 1024:
        raise HTTPException(422, "文件过大（上限 5MB）")
    rows = _parse_csv(raw)

    added = updated = skipped = 0
    errors: list[str] = []
    for i, row in enumerate(rows, 2):
        name = _pick(row, "企业名称")
        if not name:
            continue
        vals = {
            "credit_code": _pick(row, "统一社会信用代码") or None,
            "legal_person": _pick(row, "法定代表人") or None,
            "industry": _pick(row, "行业") or None,
            "province": _pick(row, "省") or None,
            "city": _pick(row, "市") or None,
            "scale": _pick(row, "规模") or "未标注",
            "main_products": _pick(row, "主营") or None,
            "certifications": _pick(row, "认证") or None,
            "address": _pick(row, "地址") or None,
        }
        for k in ("founded_year", "employees"):
            v = _pick(row, "成立年份" if k == "founded_year" else "员工数")
            if k == "founded_year":
                m = re.search(r"(19|20)\d{2}", v or "")
                vals[k] = int(m.group(0)) if m else None
            else:
                m = re.search(r"\d+", (v or "").replace(",", ""))
                vals[k] = int(m.group(0)) if m else None
        cap = _pick(row, "注册资本万元")
        vals["reg_capital"] = float(cap) if cap.replace(".", "", 1).isdigit() else None

        hit = db.execute(text("SELECT id FROM companies WHERE name=:n"), {"n": name}).scalar()
        try:
            if hit:
                patch = {k: v for k, v in vals.items() if v is not None}
                if patch:
                    sets = ", ".join(f"{k}=:{k}" for k in patch)
                    db.execute(text(f"UPDATE companies SET {sets} WHERE id=:cid"),
                               {**patch, "cid": hit})
                updated += 1
                cid = hit
            else:
                cols = ", ".join(vals)
                ph = ", ".join(["%s"] * len(vals))
                db.execute(text(f"INSERT INTO companies (name,{cols},data_source) "
                                f"VALUES (%s,{ph},'公开信息(导入)')"), (name, *vals.values()))
                cid = db.execute(text("SELECT LAST_INSERT_ID()")).scalar()
                added += 1
            for t in [x.strip() for x in _pick(row, "标签").replace("；", ";").split(";") if x.strip()]:
                db.execute(text("INSERT IGNORE INTO company_tags(company_id,tag,kind,weight) "
                                "VALUES (:c,:t,'imported',9)"), {"c": cid, "t": t})
        except Exception as exc:
            skipped += 1
            if len(errors) < 5:
                errors.append(f"第 {i} 行：{str(exc)[:80]}")
    db.execute(text("INSERT INTO audit_logs(user_id, action, detail) VALUES (:u,'company.import',:d)"),
               {"u": user.id, "d": f"added={added} updated={updated} skipped={skipped}"})
    db.commit()
    return {"added": added, "updated": updated, "skipped": skipped,
            "total_rows": len(rows), "errors": errors}

@router.post("/members/import", status_code=201)
async def import_members(file: UploadFile = File(...), user: User = Depends(current_user),
                         db: Session = Depends(get_db)):
    """表格批量添加员工：CSV（表头：姓名,手机号,密码,权限）权限用分号分隔"""
    if not user.company_id:
        raise HTTPException(422, "当前账号未绑定企业")
    if not getattr(user, "is_owner", 0):
        raise HTTPException(403, "只有企业负责人可以批量添加员工")
    raw = await file.read()
    if len(raw) > 2 * 1024 * 1024:
        raise HTTPException(422, "文件过大（上限 2MB）")
    text_data = None
    for enc in ("utf-8-sig", "gbk", "utf-8"):
        try:
            text_data = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    if text_data is None:
        raise HTTPException(422, "无法识别编码，请存为 UTF-8/GBK 的 CSV")
    rows = list(csv.DictReader(io.StringIO(text_data)))
    if not rows:
        raise HTTPException(422, "表格里没有数据行")

    added, errors = [], []
    for i, row in enumerate(rows, 2):
        name = (row.get("姓名") or row.get("name") or "").strip()
        phone = (row.get("手机号") or row.get("phone") or "").strip()
        pwd = (row.get("密码") or row.get("password") or "").strip()
        perms_raw = (row.get("权限") or row.get("perms") or "view;publish").strip()
        if not name or not re.fullmatch(r"1\d{10}", phone):
            if len(errors) < 5:
                errors.append(f"第 {i} 行：姓名或手机号不合法")
            continue
        if len(pwd) < 6:
            pwd = phone[-6:]
        perms = [p.strip() for p in re.split(r"[;；,，\s]+", perms_raw) if p.strip()]
        perms = [p for p in perms if p in PERM_LABELS] or ["view", "publish"]
        if db.execute(text("SELECT id FROM users WHERE username=:u"), {"u": phone}).scalar():
            if len(errors) < 5:
                errors.append(f"第 {i} 行：手机号 {phone} 已存在")
            continue
        try:
            db.execute(text("""INSERT INTO users(username,password_hash,real_name,role_code,
                               company_id,company_role,is_owner,perms)
                               VALUES (:u,:p,:rn,'sales',:c,'member',0,:perms)"""),
                       {"u": phone, "p": hash_password(pwd), "rn": name,
                        "c": user.company_id, "perms": ",".join(perms)})
            added.append(phone)
        except Exception as exc:
            if len(errors) < 5:
                errors.append(f"第 {i} 行：{str(exc)[:60]}")
    db.execute(text("INSERT INTO audit_logs(user_id, action, detail) VALUES (:u,'member.import',:d)"),
               {"u": user.id, "d": f"import {len(added)} members"[:300]})
    db.commit()
    return {"count": len(added), "users": added, "errors": errors, "total_rows": len(rows)}

# ---------------- 企业认领 ----------------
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
    if db.execute(text("SELECT username FROM users WHERE company_id=:i"), {"i": cid}).scalar():
        raise HTTPException(409, "该企业已被认领，请用原账号登录或联系平台")
    if db.execute(text("SELECT id FROM users WHERE username=:u"), {"u": body.phone}).scalar():
        raise HTTPException(409, "该手机号已注册，请直接登录")

    db.execute(text("""INSERT INTO users(username,password_hash,real_name,role_code,company_id,
                       company_role,is_owner,perms,position)
                       VALUES (:u,:p,:rn,'sales',:c,'owner',1,:perms,:pos)"""),
               {"u": body.phone, "p": hash_password(body.password), "rn": body.contact_name,
                "c": cid, "perms": ALL_PERMS, "pos": None})
    uid = db.execute(text("SELECT LAST_INSERT_ID()")).scalar()
    db.execute(text("""UPDATE companies SET contact_name=:cn, contact_phone=:ph,
                       data_source=CONCAT(COALESCE(data_source,'公开信息'),'·企业认领')
                       WHERE id=:c"""), {"cn": body.contact_name, "ph": body.phone, "c": cid})
    db.execute(text("INSERT INTO audit_logs(user_id, action, detail) VALUES (:u,'company.claim',:d)"),
               {"u": uid, "d": f"company#{cid} {co['name']}"[:300]})
    db.commit()
    token = create_token(uid, "sales", None)
    return {"token": token, "company_id": cid, "username": body.phone,
            "user": {"id": uid, "name": body.contact_name, "role": "sales", "is_owner": True},
            "hint": "认领成功，你现在可以维护企业资料并发布需求"}