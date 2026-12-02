from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy import text
from sqlalchemy.orm import Session

from .deps import get_db

router = APIRouter(prefix="/api/companies", tags=["companies"])


@router.get("/facets")
def facets(db: Session = Depends(get_db)):
    industries = [dict(r) for r in db.execute(text(
        "SELECT industry AS name, COUNT(*) AS count FROM companies "
        "WHERE industry IS NOT NULL AND industry <> '' "
        "GROUP BY industry ORDER BY count DESC")).mappings()]
    provinces = [dict(r) for r in db.execute(text(
        "SELECT province AS name, COUNT(*) AS count FROM companies "
        "WHERE province IS NOT NULL AND province <> '' "
        "GROUP BY province ORDER BY count DESC")).mappings()]
    total = db.execute(text("SELECT COUNT(*) FROM companies")).scalar()
    return {"total": total, "industries": industries, "provinces": provinces}


@router.get("")
def search(q: str | None = None,
           industry: str | None = None,
           province: str | None = None,
           page: int = Query(1, ge=1),
           size: int = Query(24, ge=1, le=100),
           db: Session = Depends(get_db)):
    where = ["1=1"]
    params: dict = {}
    if q:
        where.append("(name LIKE :q OR short_name LIKE :q OR city LIKE :q)")
        params["q"] = f"%{q}%"
    if industry:
        where.append("industry = :ind")
        params["ind"] = industry
    if province:
        where.append("province = :prov")
        params["prov"] = province
    cond = " AND ".join(where)

    total = db.execute(text(f"SELECT COUNT(*) FROM companies WHERE {cond}"), params).scalar()
    rows = db.execute(text(
        f"SELECT id, name, short_name, industry, province, city, scale "
        f"FROM companies WHERE {cond} ORDER BY id LIMIT :lim OFFSET :off"),
        {**params, "lim": size, "off": (page - 1) * size}).mappings()

    return {"total": total, "page": page, "size": size,
            "pages": (total + size - 1) // size,
            "items": [dict(r) for r in rows]}
