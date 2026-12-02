from __future__ import annotations

import re
from difflib import SequenceMatcher

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import text
from sqlalchemy.orm import Session

from ..models.models import User
from .deps import current_user, get_db

router = APIRouter(prefix="/api/companies", tags=["companies"])

_SPLIT = re.compile(r"[\s,，、;；/|]+")
_STOP = {"的", "了", "想", "要", "找", "做", "公司", "企业", "一家", "帮我", "我", "请", "有没有", "哪些"}
FUZZY_LONG = 0.62
FUZZY_SHORT = 0.5


def _tokens(q: str) -> list[str]:
    parts = [p.strip() for p in _SPLIT.split(q or "") if p.strip()]
    out: list[str] = []
    for p in parts:
        if p in _STOP:
            continue
        out.append(p)
        if len(p) >= 4 and re.fullmatch(r"[\u4e00-\u9fa5]+", p):
            out += [p[i:i + 2] for i in range(len(p) - 1)]
    seen, uniq = set(), []
    for t in out:
        if t not in seen and t not in _STOP:
            seen.add(t)
            uniq.append(t)
    return uniq


def _ratio(a: str, b: str) -> float:
    return SequenceMatcher(None, a, b).ratio()


def _score(token: str, co: dict, tags: list[str]) -> int:
    name = co["name"] or ""
    short = co["short_name"] or ""
    city, prov = co["city"] or "", co["province"] or ""
    py, abbr = (co.get("pinyin") or ""), (co.get("pinyin_abbr") or "")
    t = token.lower()
    best = 0

    if name == token:
        best = 60
    elif name.startswith(token):
        best = 45
    elif token in name:
        best = 35
    if short and token in short:
        best = max(best, 30)

    for tag in tags:
        if tag == token:
            best = max(best, 28)
        elif token in tag or tag in token:
            best = max(best, 20)

    if city and city == token:
        best = max(best, 22)
    if prov and prov == token:
        best = max(best, 15)

    # 拼音：全拼包含 / 首字母包含
    if len(t) >= 2 and py:
        if py == t:
            best = max(best, 34)
        elif py.startswith(t):
            best = max(best, 28)
        elif t in py:
            best = max(best, 26)
    if len(t) >= 2 and abbr:
        if abbr == t:
            best = max(best, 32)
        elif t in abbr:
            best = max(best, 24)

    if best == 0:
        cand = [_ratio(name, token)] + [_ratio(tag, token) for tag in tags[:8]]
        if city:
            cand.append(_ratio(city, token))
        r = max(cand)
        threshold = FUZZY_SHORT if len(token) <= 2 else FUZZY_LONG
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


@router.get("/suggest")
def suggest(q: str, user: User = Depends(current_user), db: Session = Depends(get_db)):
    """搜索联想：企业名 + 命中标签"""
    q = (q or "").strip()
    if len(q) < 1:
        return {"companies": [], "tags": []}
    tokens = _tokens(q)
    rows = [dict(r) for r in db.execute(text(
        "SELECT id, name, short_name, province, city, pinyin, pinyin_abbr FROM companies")).mappings()]
    tag_map: dict[int, list[str]] = {}
    for r in db.execute(text("SELECT company_id, tag FROM company_tags")).mappings():
        tag_map.setdefault(r["company_id"], []).append(r["tag"])

    scored = []
    for c in rows:
        s = sum(_score(t, c, tag_map.get(c["id"], [])) for t in tokens)
        if s:
            scored.append((s, c))
    scored.sort(key=lambda x: -x[0])
    companies = [{"id": c["id"], "name": c["name"], "city": c["city"], "score": s}
                 for s, c in scored[:8]]

    tag_hits = db.execute(text(
        "SELECT tag AS name, COUNT(*) AS c FROM company_tags WHERE tag LIKE :p "
        "GROUP BY tag ORDER BY c DESC LIMIT 6"), {"p": f"%{q}%"}).mappings()
    return {"companies": companies, "tags": [dict(r) for r in tag_hits]}


@router.get("/{cid}")
def detail(cid: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    co = db.execute(text("SELECT * FROM companies WHERE id=:id"), {"id": cid}).mappings().first()
    if not co:
        raise HTTPException(404, "企业不存在")
    co = dict(co)
    co["tags"] = [r["tag"] for r in db.execute(text(
        "SELECT tag FROM company_tags WHERE company_id=:id"), {"id": cid}).mappings()]
    co["resources"] = [dict(r) for r in db.execute(text(
        "SELECT id, category, title, capacity, region FROM resources WHERE company_id=:id"),
        {"id": cid}).mappings()]
    co["demands"] = [dict(r) for r in db.execute(text(
        "SELECT id, category, title, monthly_qty, budget FROM demands WHERE company_id=:id"),
        {"id": cid}).mappings()]
    co["deals"] = [dict(r) for r in db.execute(text(
        "SELECT id, deal_no, title, status, amount, created_at FROM deals "
        "WHERE buyer_company_id=:id OR supplier_company_id=:id ORDER BY id DESC"),
        {"id": cid}).mappings()]
    fin = db.execute(text("""
        SELECT COALESCE(SUM(r.amount_due),0) AS due, COALESCE(SUM(r.amount_paid),0) AS paid
        FROM receivables r
        JOIN contracts c ON c.id = r.contract_id
        JOIN deals d ON d.id = c.deal_id
        WHERE d.buyer_company_id = :id OR d.supplier_company_id = :id"""), {"id": cid}).mappings().first()
    co["finance"] = dict(fin)
    return co


@router.get("")
def search(q: str | None = None,
           industry: str | None = None,
           province: str | None = None,
           page: int = Query(1, ge=1),
           size: int = Query(24, ge=1, le=100),
           user: User = Depends(current_user),
           db: Session = Depends(get_db)):
    syn: dict[str, list[str]] = {}
    for r in db.execute(text("SELECT word, synonym FROM search_synonyms")).mappings():
        syn.setdefault(r["word"], []).append(r["synonym"])

    intents = [dict(r) for r in db.execute(text("SELECT phrase, tags FROM search_intents")).mappings()]

    companies = [dict(r) for r in db.execute(text(
        "SELECT id, name, short_name, province, city, scale, pinyin, pinyin_abbr "
        "FROM companies")).mappings()]

    tag_map: dict[int, list[str]] = {}
    for r in db.execute(text("SELECT company_id, tag FROM company_tags")).mappings():
        tag_map.setdefault(r["company_id"], []).append(r["tag"])

    pool = companies
    if province:
        pool = [c for c in pool if (c["province"] or "") == province]
    if industry:
        pool = [c for c in pool if industry in tag_map.get(c["id"], [])]

    tokens = _tokens(q) if q else []
    expanded: list[str] = []
    for t in tokens:
        expanded.append(t)
        expanded += syn.get(t, [])
    expanded = list(dict.fromkeys(expanded))

    # 意图扩展（规则版语义）：query 含某个短语 -> 追加其标签
    semantic_tags: list[str] = []
    for it in intents:
        if q and it["phrase"] in q:
            semantic_tags += [x for x in it["tags"].split(",") if x]
    semantic_tags = list(dict.fromkeys(semantic_tags))

    # 语义命中时先按标签收窄池子，再排序（否则"做充电宝的公司"会把全库都捞出来）
    if semantic_tags:
        narrowed = [c for c in pool if any(t in tag_map.get(c["id"], []) for t in semantic_tags)]
        if narrowed:
            pool = narrowed

    scored = []
    mode = "filter"
    if expanded or semantic_tags:
        def evaluate(and_mode: bool):
            res = []
            for c in pool:
                tags = tag_map.get(c["id"], [])
                total, hit_orig = 0, 0
                for t in expanded:
                    s = _score(t, c, tags)
                    if s:
                        total += s
                for orig in tokens:
                    if any(_score(v, c, tags) for v in [orig] + syn.get(orig, [])):
                        hit_orig += 1
                sem_hit = [t for t in semantic_tags if t in tags]
                if sem_hit:
                    total += 16 * len(sem_hit)
                if and_mode and tokens and hit_orig < len(tokens):
                    continue
                if not and_mode and not (hit_orig or sem_hit):
                    continue
                if not tokens and not sem_hit and not and_mode:
                    continue
                res.append({**c, "score": total, "tags": tags, "semantic": sem_hit})
            return res

        scored = evaluate(True) if tokens else []
        mode = "and"
        if not scored:
            scored = evaluate(False)
            mode = "or" if tokens else "semantic"
        scored.sort(key=lambda x: (-x["score"], x["id"]))
    else:
        scored = [{**c, "score": 0, "tags": tag_map.get(c["id"], []), "semantic": []} for c in pool]

    # 错字提示
    did_you_mean = None
    if q and len(scored) == 0:
        cands = []
        for tag in {t for ts in tag_map.values() for t in ts}:
            cands.append((_ratio(tag, q), tag))
        for c in companies:
            cands.append((_ratio(c["name"], q), c["name"]))
            # 前缀相似：抓"比压迪 → 比亚迪"这种同长度错字
            cands.append((_ratio(c["name"][:len(q)], q), c["name"]))
        cands.sort(reverse=True)
        thr = 0.5 if len(q) <= 3 else 0.7
        if cands and cands[0][0] >= thr and cands[0][1] != q:
            did_you_mean = cands[0][1]

    total = len(scored)
    start = (page - 1) * size
    items = scored[start:start + size]
    return {"total": total, "page": page, "size": size,
            "pages": (total + size - 1) // size if total else 1,
            "mode": mode, "tokens": tokens,
            "semantic_tags": semantic_tags,
            "did_you_mean": did_you_mean,
            "items": items}
