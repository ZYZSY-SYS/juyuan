from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..models.models import Customer, FollowUp, User
from .deps import current_user, get_db

router = APIRouter(prefix="/api/customers", tags=["customers"])


def scope_filter(stmt, user: User):
    """数据范围：admin 全量 / manager 本部门 / sales 仅本人"""
    if user.role_code == "admin":
        return stmt
    if user.role_code == "manager":
        return stmt.where(Customer.department_id == user.department_id)
    return stmt.where(Customer.owner_id == user.id)


@router.get("")
def list_customers(page: int = Query(1, ge=1), size: int = Query(10, ge=1, le=100),
                   keyword: str | None = None,
                   user: User = Depends(current_user), db: Session = Depends(get_db)):
    stmt = scope_filter(select(Customer), user)
    if keyword:
        stmt = stmt.where(Customer.name.like(f"%{keyword}%") | Customer.company.like(f"%{keyword}%"))
    total = db.scalar(select(func.count()).select_from(stmt.subquery()))
    rows = db.scalars(stmt.order_by(Customer.id).offset((page - 1) * size).limit(size)).all()
    return {"total": total, "page": page, "size": size,
            "items": [{"id": c.id, "name": c.name, "company": c.company, "phone": c.phone,
                       "level": c.level, "owner_id": c.owner_id} for c in rows]}


@router.get("/{cid}")
def customer_detail(cid: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    stmt = scope_filter(select(Customer).where(Customer.id == cid), user)
    c = db.scalar(stmt)
    if not c:
        # 存在但越权 -> 403；不存在 -> 404
        exists = db.get(Customer, cid)
        raise HTTPException(status.HTTP_403_FORBIDDEN if exists else status.HTTP_404_NOT_FOUND,
                            "无权访问该客户" if exists else "客户不存在")
    follows = db.scalars(select(FollowUp).where(FollowUp.customer_id == cid).order_by(FollowUp.id.desc())).all()
    return {"id": c.id, "name": c.name, "company": c.company, "phone": c.phone,
            "industry": c.industry, "source": c.source, "level": c.level,
            "owner_id": c.owner_id, "department_id": c.department_id,
            "follow_ups": [{"id": f.id, "content": f.content,
                            "next_follow_at": str(f.next_follow_at)} for f in follows]}


class CustomerIn(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    company: str | None = None
    phone: str = Field(pattern=r"^1\d{10}$", description="11 位手机号")
    industry: str | None = None
    source: str | None = None
    level: str = "C"


@router.post("", status_code=201)
def create_customer(body: CustomerIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    c = Customer(**body.model_dump(), owner_id=user.id, department_id=user.department_id)
    db.add(c)
    db.commit()
    db.refresh(c)
    return {"id": c.id, "name": c.name}