from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.orm import Session

from ..models.models import User
from ..core.security import decode_token
from .deps import current_user, get_db

router = APIRouter(prefix="/api/posts", tags=["posts"])
bearer = HTTPBearer(auto_error=False)


def optional_user(cred: HTTPAuthorizationCredentials | None = Depends(bearer),
                  db: Session = Depends(get_db)) -> User | None:
    if not cred:
        return None
    data = decode_token(cred.credentials)
    if not data:
        return None
    return db.get(User, data["uid"])


def _row(r) -> dict:
    return dict(r)


@router.get("")
def list_posts(type: str | None = None, q: str | None = None,
               category: str | None = None, region: str | None = None,
               limit: int = Query(30, ge=1, le=100),
               user: User | None = Depends(optional_user),
               db: Session = Depends(get_db)):
    sql = """SELECT p.id, p.type, p.title, p.content, p.category, p.region, p.budget,
                    p.status, p.views, p.contacts, p.created_at, p.expire_at,
                    c.name AS company_name, c.city, c.scale
             FROM posts p LEFT JOIN companies c ON c.id = p.company_id
             WHERE p.status = '已发布'"""
    params: dict = {}
    if type:
        sql += " AND p.type = :t"
        params["t"] = type
    if category:
        sql += " AND p.category = :c"
        params["c"] = category
    if region:
        sql += " AND p.region = :r"
        params["r"] = region
    if q:
        sql += " AND (p.title LIKE :q OR p.content LIKE :q)"
        params["q"] = f"%{q}%"
    sql += " ORDER BY p.id DESC LIMIT :lim"
    params["lim"] = limit
    rows = [_row(r) for r in db.execute(text(sql), params).mappings()]

    # 联系方式只给登录用户
    if user:
        ids = [r["id"] for r in rows]
        if ids:
            detail = {d["id"]: d for d in db.execute(text(
                "SELECT id, contact_name, contact_phone, contact_wechat FROM posts WHERE id IN :ids"),
                {"ids": tuple(ids)}).mappings()}
            for r in rows:
                r.update(detail.get(r["id"], {}))
    return {"total": len(rows), "items": rows, "logged_in": bool(user)}


@router.get("/{pid}")
def post_detail(pid: int, user: User | None = Depends(optional_user),
                db: Session = Depends(get_db)):
    p = db.execute(text("""SELECT p.*, c.name AS company_name, c.city, c.scale,
                                  c.main_products, c.certifications
                           FROM posts p LEFT JOIN companies c ON c.id = p.company_id
                           WHERE p.id = :i"""), {"i": pid}).mappings().first()
    if not p:
        raise HTTPException(404, "帖子不存在")
    db.execute(text("UPDATE posts SET views = views + 1 WHERE id = :i"), {"i": pid})
    db.execute(text("INSERT INTO post_views(post_id, user_id) VALUES (:p, :u)"),
               {"p": pid, "u": user.id if user else None})
    db.commit()
    out = _row(p)
    out["views"] = (out["views"] or 0) + 1
    if not user:
        for k in ("contact_name", "contact_phone", "contact_wechat"):
            out.pop(k, None)
        out["login_required"] = True
    return out


class PostIn(BaseModel):
    type: str = Field(default="需求", pattern="^(需求|广告)$")
    title: str = Field(min_length=4, max_length=120)
    content: str | None = Field(default=None, max_length=2000)
    category: str | None = None
    region: str | None = None
    budget: str | None = None
    contact_name: str | None = None
    contact_phone: str | None = None
    contact_wechat: str | None = None


@router.post("", status_code=201)
def create_post(body: PostIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    status = "已发布" if user.role_code == "admin" else "待审核"
    db.execute(text("""INSERT INTO posts(type,title,content,category,region,budget,company_id,
                       contact_name,contact_phone,contact_wechat,status,created_by)
                       VALUES (:t,:ti,:c,:cat,:r,:b,:co,:cn,:cp,:cw,:s,:u)"""),
               {"t": body.type, "ti": body.title, "c": body.content, "cat": body.category,
                "r": body.region, "b": body.budget, "co": user.company_id,
                "cn": body.contact_name or user.real_name, "cp": body.contact_phone,
                "cw": body.contact_wechat, "s": status, "u": user.id})
    pid = db.execute(text("SELECT LAST_INSERT_ID()")).scalar()
    db.execute(text("INSERT INTO audit_logs(user_id, action, detail) VALUES (:u,'post.create',:d)"),
               {"u": user.id, "d": f"post#{pid} {body.title}"[:300]})
    db.commit()
    return {"id": pid, "status": status,
            "hint": "管理员发布即上线；其他角色需管理员审核后展示" if status == "待审核" else "已发布"}


@router.post("/{pid}/contact")
def contact(pid: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    p = db.execute(text("SELECT * FROM posts WHERE id=:i"), {"i": pid}).mappings().first()
    if not p:
        raise HTTPException(404, "帖子不存在")
    if not user.company_id:
        raise HTTPException(422, "当前账号未绑定企业，无法发起对接")
    if p["company_id"] == user.company_id:
        raise HTTPException(422, "不能联系自己发布的需求")
    # 需求方 = 发帖企业；供给方 = 当前用户企业
    buyer, supplier = p["company_id"], user.company_id
    no = f"D{__import__('datetime').datetime.now().strftime('%Y%m%d%H%M%S')}{__import__('random').randint(100,999)}"
    db.execute(text("""INSERT INTO deals(deal_no,title,buyer_company_id,supplier_company_id,
                       owner_id,status,amount)
                       VALUES (:no,:t,:b,:s,:o,'待联系',NULL)"""),
               {"no": no, "t": f"[需求墙] {p['title'][:60]}", "b": buyer, "s": supplier, "o": user.id})
    did = db.execute(text("SELECT LAST_INSERT_ID()")).scalar()
    db.execute(text("""INSERT INTO deal_events(deal_id,from_status,to_status,note,operator_id)
                       VALUES (:d,NULL,'待联系','来自需求墙的主动联系',:u)"""),
               {"d": did, "u": user.id})
    db.execute(text("UPDATE posts SET contacts = contacts + 1 WHERE id=:i"), {"i": pid})
    db.execute(text("INSERT INTO audit_logs(user_id, action, detail) VALUES (:u,'post.contact',:d)"),
               {"u": user.id, "d": f"post#{pid} -> deal#{did}"})
    db.commit()
    return {"deal_id": did, "deal_no": no,
            "contact": {"name": p["contact_name"], "phone": p["contact_phone"],
                        "wechat": p["contact_wechat"]}}


@router.get("/mine/list")
def my_posts(user: User = Depends(current_user), db: Session = Depends(get_db)):
    rows = [dict(r) for r in db.execute(text("""
        SELECT id, type, title, category, region, budget, status, views, contacts, created_at
        FROM posts WHERE created_by=:u ORDER BY id DESC"""), {"u": user.id}).mappings()]
    return {"total": len(rows), "items": rows}


class PostPatch(BaseModel):
    title: str | None = Field(default=None, min_length=4, max_length=120)
    content: str | None = Field(default=None, max_length=2000)
    category: str | None = None
    region: str | None = None
    budget: str | None = None
    contact_phone: str | None = None
    status: str | None = Field(default=None, pattern="^(已关闭|待审核)$")


@router.patch("/{pid}")
def patch_post(pid: int, body: PostPatch, user: User = Depends(current_user),
               db: Session = Depends(get_db)):
    p = db.execute(text("SELECT * FROM posts WHERE id=:i"), {"i": pid}).mappings().first()
    if not p:
        raise HTTPException(404, "帖子不存在")
    if p["created_by"] != user.id and user.role_code != "admin":
        raise HTTPException(403, "只能修改自己发布的内容")
    fields = {k: v for k, v in body.model_dump().items() if v is not None}
    if not fields:
        return {"ok": True, "changed": 0}
    if "status" in fields and user.role_code != "admin" and fields["status"] != "已关闭":
        raise HTTPException(403, "非管理员只能下架自己的内容")
    sets = ", ".join(f"{k}=:{k}" for k in fields)
    db.execute(text(f"UPDATE posts SET {sets} WHERE id=:pid"), {**fields, "pid": pid})
    db.execute(text("INSERT INTO audit_logs(user_id, action, detail) VALUES (:u,'post.patch',:d)"),
               {"u": user.id, "d": f"post#{pid} {list(fields)}"[:300]})
    db.commit()
    return {"ok": True, "changed": len(fields)}


@router.get("/admin/pending")
def pending(user: User = Depends(current_user), db: Session = Depends(get_db)):
    if user.role_code != "admin":
        raise HTTPException(403, "仅管理员可查看")
    rows = [dict(r) for r in db.execute(text("""
        SELECT p.id, p.type, p.title, p.status, p.created_at, u.real_name AS author,
               c.name AS company_name
        FROM posts p LEFT JOIN users u ON u.id = p.created_by
        LEFT JOIN companies c ON c.id = p.company_id
        WHERE p.status <> '已发布' ORDER BY p.id DESC""")).mappings()]
    return {"total": len(rows), "items": rows}


class StatusIn(BaseModel):
    status: str = Field(pattern="^(待审核|已发布|已关闭)$")


@router.patch("/{pid}/status")
def set_status(pid: int, body: StatusIn, user: User = Depends(current_user),
               db: Session = Depends(get_db)):
    if user.role_code != "admin":
        raise HTTPException(403, "仅管理员可审核")
    db.execute(text("UPDATE posts SET status=:s WHERE id=:i"), {"s": body.status, "i": pid})
    db.execute(text("INSERT INTO audit_logs(user_id, action, detail) VALUES (:u,'post.status',:d)"),
               {"u": user.id, "d": f"post#{pid} -> {body.status}"})
    db.commit()
    return {"ok": True, "status": body.status}
