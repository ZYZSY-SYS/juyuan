from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.orm import Session

from ..core.security import hash_password, verify_password
from ..models.models import User
from .deps import current_user, get_db

router = APIRouter(prefix="/api/profile", tags=["profile"])


# ---------------- 个人信息 ----------------
class ProfilePatch(BaseModel):
    real_name: str | None = Field(default=None, min_length=1, max_length=30)
    email: str | None = Field(default=None, max_length=100)
    position: str | None = Field(default=None, max_length=30)


@router.patch("/me")
def update_profile(body: ProfilePatch, user: User = Depends(current_user),
                   db: Session = Depends(get_db)):
    fields = {k: v for k, v in body.model_dump().items() if v is not None}
    if not fields:
        return {"ok": True, "changed": 0}
    sets = ", ".join(f"{k}=:{k}" for k in fields)
    db.execute(text(f"UPDATE users SET {sets} WHERE id=:uid"), {**fields, "uid": user.id})
    db.execute(text("INSERT INTO audit_logs(user_id, action, detail) VALUES (:u,'profile.update',:d)"),
               {"u": user.id, "d": f"uid#{user.id} {list(fields)}"[:300]})
    db.commit()
    return {"ok": True, "changed": len(fields)}


class PasswordIn(BaseModel):
    old_password: str = Field(min_length=1, max_length=64)
    new_password: str = Field(min_length=6, max_length=64)


@router.post("/password")
def change_password(body: PasswordIn, user: User = Depends(current_user),
                    db: Session = Depends(get_db)):
    if not verify_password(body.old_password, user.password_hash):
        raise HTTPException(400, "原密码不正确")
    if body.old_password == body.new_password:
        raise HTTPException(400, "新密码不能与原密码相同")
    db.execute(text("UPDATE users SET password_hash=:p WHERE id=:u"),
               {"p": hash_password(body.new_password), "u": user.id})
    db.execute(text("INSERT INTO audit_logs(user_id, action, detail) VALUES (:u,'profile.password',:d)"),
               {"u": user.id, "d": "changed"})
    db.commit()
    return {"ok": True, "hint": "密码已修改，下次登录请用新密码"}


# ---------------- 收藏 ----------------
@router.get("/favorites")
def list_favorites(user: User = Depends(current_user), db: Session = Depends(get_db)):
    rows = [dict(r) for r in db.execute(text("""
        SELECT f.company_id AS id, f.note, f.created_at,
               c.name, c.industry, c.city, c.province, c.scale, c.main_products,
               c.contact_phone, c.data_source
        FROM company_favorites f JOIN companies c ON c.id = f.company_id
        WHERE f.user_id = :u ORDER BY f.id DESC LIMIT 100"""), {"u": user.id}).mappings()]
    return {"total": len(rows), "items": rows}


@router.post("/favorites/{cid}", status_code=201)
def add_favorite(cid: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    if not db.execute(text("SELECT id FROM companies WHERE id=:i"), {"i": cid}).scalar():
        raise HTTPException(404, "企业不存在")
    db.execute(text("INSERT IGNORE INTO company_favorites(user_id, company_id) VALUES (:u,:c)"),
               {"u": user.id, "c": cid})
    db.commit()
    return {"ok": True, "favorited": True}


@router.delete("/favorites/{cid}")
def del_favorite(cid: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    db.execute(text("DELETE FROM company_favorites WHERE user_id=:u AND company_id=:c"),
               {"u": user.id, "c": cid})
    db.commit()
    return {"ok": True, "favorited": False}


@router.get("/favorites/{cid}")
def check_favorite(cid: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    hit = db.execute(text("SELECT 1 FROM company_favorites WHERE user_id=:u AND company_id=:c"),
                     {"u": user.id, "c": cid}).scalar()
    return {"favorited": bool(hit)}


# ---------------- 浏览历史 ----------------
def track_view(db: Session, user_id: int, cid: int) -> None:
    """同一企业 10 分钟内只记一次，避免刷新刷屏"""
    recent = db.execute(text("""SELECT 1 FROM company_views
        WHERE user_id=:u AND company_id=:c AND viewed_at > NOW() - INTERVAL 10 MINUTE
        LIMIT 1"""), {"u": user_id, "c": cid}).scalar()
    if not recent:
        db.execute(text("INSERT INTO company_views(user_id, company_id) VALUES (:u,:c)"),
                   {"u": user_id, "c": cid})


@router.get("/history")
def history(limit: int = Query(30, ge=1, le=100),
            user: User = Depends(current_user), db: Session = Depends(get_db)):
    rows = [dict(r) for r in db.execute(text("""
        SELECT v.company_id AS id, MAX(v.viewed_at) AS viewed_at,
               c.name, c.industry, c.city, c.province, c.scale, c.main_products
        FROM company_views v JOIN companies c ON c.id = v.company_id
        WHERE v.user_id = :u
        GROUP BY v.company_id, c.name, c.industry, c.city, c.province, c.scale, c.main_products
        ORDER BY viewed_at DESC LIMIT :lim"""), {"u": user.id, "lim": limit}).mappings()]
    return {"total": len(rows), "items": rows}


@router.delete("/history")
def clear_history(user: User = Depends(current_user), db: Session = Depends(get_db)):
    db.execute(text("DELETE FROM company_views WHERE user_id=:u"), {"u": user.id})
    db.commit()
    return {"ok": True}


@router.get("/summary")
def summary(user: User = Depends(current_user), db: Session = Depends(get_db)):
    fav = db.execute(text("SELECT COUNT(*) FROM company_favorites WHERE user_id=:u"),
                     {"u": user.id}).scalar()
    his = db.execute(text("SELECT COUNT(DISTINCT company_id) FROM company_views WHERE user_id=:u"),
                     {"u": user.id}).scalar()
    return {"favorites": fav, "history": his}

# ---------------- 意见反馈 ----------------
class FeedbackIn(BaseModel):
    content: str = Field(min_length=2, max_length=1000)
    category: str = Field(default="功能建议", max_length=20)
    contact: str | None = Field(default=None, max_length=60)


@router.post("/feedback", status_code=201)
def feedback(body: FeedbackIn, user: User = Depends(current_user),
             db: Session = Depends(get_db)):
    db.execute(text("""INSERT INTO feedback(user_id, company_id, category, content, contact)
                       VALUES (:u,:c,:cat,:m,:ct)"""),
               {"u": user.id, "c": user.company_id, "cat": body.category,
                "m": body.content, "ct": body.contact})
    fid = db.execute(text("SELECT LAST_INSERT_ID()")).scalar()
    db.execute(text("INSERT INTO audit_logs(user_id, action, detail) VALUES (:u,'feedback',:d)"),
               {"u": user.id, "d": f"feedback#{fid}"[:300]})
    db.commit()
    return {"id": fid, "ok": True, "hint": "已提交，感谢反馈"}


@router.get("/feedback")
def my_feedback(user: User = Depends(current_user), db: Session = Depends(get_db)):
    rows = [dict(r) for r in db.execute(text("""SELECT id, category, content, status, created_at
        FROM feedback WHERE user_id=:u ORDER BY id DESC LIMIT 20"""), {"u": user.id}).mappings()]
    return {"total": len(rows), "items": rows}