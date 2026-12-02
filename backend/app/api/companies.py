from __future__ import annotations

import re
from difflib import SequenceMatcher

from fastapi import APIRouter, Depends, Query
from sqlalchemy import text
from sqlalchemy.orm import Session

from ..models.models import User
from .deps import current_user, get_db

router = APIRouter(prefix="/api/companies", tags=["companies"])

_SPLIT = re.compile(r"[\s,，、;；/|]+")
FUZZY_MIN = 0.62


def _tokens(q: str) -> list[str]:
    parts = [p.strip() for p in _SPLIT.split(q or "") if p.strip()]
    out = []
    for p in parts:
        out.append(p)
        # 中文长词再按 2 字切一份，提升"广州汽车"这类连写的召回
        if len(p) >= 4 and re.fullmatch(r"[\u4e00-\u9fa5]+", p):
            out += [p[i:i + 2] for i in range(len(p) - 1)]
    seen, uniq = set(), []
    for t in out:
        if t not in seen:
            seen.add(t)
            uniq.append(t)
    return uniq


def _ratio(a: str, b: str) -> float:
    return SequenceMatcher(None, a, b).ratio()


def _token_score(token: str, co: dict, tags: list[str]) -> int:
    name, short = co["name"], co["short_name"] or ""
    city, prov = co["city"] or "", co["province"] or ""
    best = 0
    if name == token:
        best = 60
    elif name.startswith(token):
        best = 45
    elif token in name:
        best = 35
    if short and token in short:
        best = max(best, 30)
    for t in tags:
        if t == token:
            best = max(best, 28)
        elif token in t or t in token:
            best = max(best, 20)
    if city and city == token:
        best = max(best, 22)
    if prov and prov == token:
        best = max(best, 15)
    if best == 0:
        cand = [_ratio(name, token)] + [_ratio(t, token) for t in tags[:8]]
        if city:
            cand.append(_ratio(city, token))
        r = max(cand)
        # 短词（1-2 字）容错阈值放低，否则"广洲/广州"这类错字搜不到
        threshold = 0.5 if len(token) <= 2 else FUZZY_MIN
        if r >= threshold:
            best = int(25 * r)
    return best


@router.get("/facets")
def facets(db: Session = Depends(get_db)):
    industries = [dict(r) for r in db.execute(text(
        "SELECT tag AS name, COUNT(*) AS count FROM company_tags "
        "GROUP BY tag ORDER BY count DESC, tag")).mappings()]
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
           user: User = Depends(current_user),
           db: Session = Depends(get_db)):
    # 同义词表
    syn: dict[str, list[str]] = {}
    for r in db.execute(text("SELECT word, synonym FROM search_synonyms")).mappings():
        syn.setdefault(r["word"], []).append(r["synonym"])

    companies = [dict(r) for r in db.execute(text(
        "SELECT id, name, short_name, industry, province, city, scale FROM companies")).mappings()]

    tag_map: dict[int, list[str]] = {}
    for r in db.execute(text("SELECT company_id, tag FROM company_tags")).mappings():
        tag_map.setdefault(r["company_id"], []).append(r["tag"])

    # 结构化筛选（行业按“标签”命中，一家多标签也能被筛到）
    pool = companies
    if province:
        pool = [c for c in pool if (c["province"] or "") == province]
    if industry:
        pool = [c for c in pool if industry in tag_map.get(c["id"], [])]

    tokens = _tokens(q) if q else []
    expanded = []
    for t in tokens:
        expanded.append(t)
        expanded += syn.get(t, [])
    expanded = list(dict.fromkeys(expanded))

    scored = []
    if expanded:
        # AND：每个原始词都要命中；若一个都搜不到，退回 OR
        def evaluate(and_mode: bool):
            res = []
            for c in pool:
                tags = tag_map.get(c["id"], [])
                total, hit_orig, detail = 0, 0, {}
                for t in expanded:
                    s = _token_score(t, c, tags)
                    if s:
                        total += s
                        detail[t] = s
                for orig in tokens:
                    variants = [orig] + syn.get(orig, [])
                    if any(_token_score(v, c, tags) for v in variants):
                        hit_orig += 1
                if and_mode and hit_orig < len(tokens):
                    continue
                if not and_mode and hit_orig == 0:
                    continue
                res.append({**c, "score": total, "tags": tags,
                            "matched": [k for k in detail.keys()]})
            return res

        scored = evaluate(True)
        mode = "and"
        if not scored:
            scored = evaluate(False)
            mode = "or"
        scored.sort(key=lambda x: (-x["score"], x["id"]))
    else:
        scored = [{**c, "score": 0, "tags": tag_map.get(c["id"], []), "matched": []} for c in pool]
        mode = "filter"

    total = len(scored)
    start = (page - 1) * size
    items = scored[start:start + size]
    for it in items:
        it.pop("industry", None)
    return {"total": total, "page": page, "size": size,
            "pages": (total + size - 1) // size if total else 1,
            "mode": mode, "tokens": tokens,
            "items": items}
