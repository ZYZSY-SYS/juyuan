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
FUZZY_LONG, FUZZY_SHORT = 0.62, 0.5


def _bigrams(s: str) -> list[str]:
    if len(s) >= 4 and re.fullmatch(r"[\u4e00-\u9fa5]+", s):
        return [s[i:i + 2] for i in range(len(s) - 1)]
    return []


def _word_groups(q: str, syn: dict[str, list[str]]) -> list[dict]:
    """每个"词"是一个组：组内是 OR（原词/同义词/二元组），组间是 AND。

    规则：
    - 原词能命中 → 算这个组命中；
    - 原词没命中 → 要求该词的二元组**至少一半**命中（"广州汽车"→广州+汽车 命中，
      只有"广州"一家公司不够），避免一个大词被碎片糊弄过去。
    """
    groups: list[dict] = []
    for part in [p.strip() for p in _SPLIT.split(q or "") if p.strip()]:
        if part in _STOP:
            continue
        primary = [part] + syn.get(part, [])
        fallback = _bigrams(part)
        prim, seen = [], set()
        for v in primary:
            if v and v not in _STOP and v not in seen:
                seen.add(v)
                prim.append(v)
        fbk, seen2 = [], set()
        for v in fallback:
            if v and v not in _STOP and v not in seen2:
                seen2.add(v)
                fbk.append(v)
        if prim:
            groups.append({"primary": prim, "fallback": fbk})
    return groups


def _ratio(a: str, b: str) -> float:
    return SequenceMatcher(None, a, b).ratio()


def _score(token: str, co: dict, tags: list[str], fuzzy: bool = True) -> int:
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
        elif token in tag:
            best = max(best, 20)
    if city and city == token:
        best = max(best, 22)
    if prov and prov == token:
        best = max(best, 15)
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
    if best == 0 and fuzzy:
        cand = [_ratio(name, token)] + [_ratio(tag, token) for tag in tags[:8] if tag not in token]
        if city:
            cand.append(_ratio(city, token))
        r = max(cand)
        if r >= (FUZZY_SHORT if len(token) <= 2 else FUZZY_LONG):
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
    scales = [dict(r) for r in db.execute(text(
        "SELECT COALESCE(scale,'未标') AS name, COUNT(*) AS count FROM companies "
        "GROUP BY scale ORDER BY count DESC")).mappings()]
    return {"total": total, "industries": industries, "provinces": provinces, "scales": scales}


@router.get("/suggest")
def suggest(q: str, user: User = Depends(current_user), db: Session = Depends(get_db)):
    q = (q or "").strip()
    if not q:
        return {"companies": [], "tags": []}
    syn: dict[str, list[str]] = {}
    for r in db.execute(text("SELECT word, synonym FROM search_synonyms")).mappings():
        syn.setdefault(r["word"], []).append(r["synonym"])
    groups = _word_groups(q, syn)

    rows = [dict(r) for r in db.execute(text(
        "SELECT id, name, short_name, province, city, pinyin, pinyin_abbr FROM companies")).mappings()]
    tag_map: dict[int, list[str]] = {}
    for r in db.execute(text("SELECT company_id, tag FROM company_tags")).mappings():
        tag_map.setdefault(r["company_id"], []).append(r["tag"])

    scored = []
    for c in rows:
        tags = tag_map.get(c["id"], [])
        s = 0
        for g in groups:
            best = max((_score(v, c, tags) for v in g["primary"]), default=0)
            if not best:
                best = max((_score(v, c, tags) for v in g["fallback"]), default=0)
            s += best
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
def detail(cid: int, track: bool = False, user: User = Depends(current_user),
           db: Session = Depends(get_db)):
    co = db.execute(text("SELECT * FROM companies WHERE id=:id"), {"id": cid}).mappings().first()
    if not co:
        raise HTTPException(404, "企业不存在")
    co = dict(co)
    co.pop("pinyin", None); co.pop("pinyin_abbr", None)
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
    if track:
        try:
            from .profile import track_view
            track_view(db, user.id, cid)
            db.commit()
        except Exception:
            db.rollback()
    co["claimed"] = bool(db.execute(text(
        "SELECT 1 FROM users WHERE company_id=:i LIMIT 1"), {"i": cid}).scalar())
    return co


@router.get("")
def search(q: str | None = None,
           industry: str | None = None,
           province: str | None = None,
           scale: str | None = None,
           oem: bool | None = None,
           sample: bool | None = None,
           max_lead: int | None = None,
           max_moq: int | None = None,
           page: int = Query(1, ge=1),
           size: int = Query(24, ge=1, le=100),
           user: User = Depends(current_user),
           db: Session = Depends(get_db)):
    syn: dict[str, list[str]] = {}
    for r in db.execute(text("SELECT word, synonym FROM search_synonyms")).mappings():
        syn.setdefault(r["word"], []).append(r["synonym"])

    companies = [dict(r) for r in db.execute(text(
        "SELECT id, name, short_name, industry, province, city, scale, pinyin, pinyin_abbr, "
        "main_products, employees, certifications, export_markets, data_source, "
        "credit_code, legal_person, founded_year, reg_capital, source_name, source_url, "
        "moq_qty, lead_days, oem_support, sample_support, monthly_capacity, payment_terms "
        "FROM companies")).mappings()]
    tag_map: dict[int, list[str]] = {}
    for r in db.execute(text("SELECT company_id, tag FROM company_tags")).mappings():
        tag_map.setdefault(r["company_id"], []).append(r["tag"])

    pool = companies
    if province:
        pool = [c for c in pool if (c["province"] or "") == province]
    if oem:
        pool = [c for c in pool if c.get("oem_support")]
    if sample:
        pool = [c for c in pool if c.get("sample_support")]
    if max_lead is not None:
        pool = [c for c in pool if (c.get("lead_days") or 99999) <= max_lead]
    if max_moq is not None:
        pool = [c for c in pool if (c.get("moq_qty") or 10**9) <= max_moq]
    if scale:
        if scale == "中小微":
            pool = [c for c in pool if (c["scale"] or "") in ("微型", "小型")]
        else:
            pool = [c for c in pool if (c["scale"] or "") == scale]
    if industry:
        pool = [c for c in pool if industry in tag_map.get(c["id"], [])]

    groups = _word_groups(q or "", syn)
    intents = [dict(r) for r in db.execute(text("SELECT phrase, tags FROM search_intents")).mappings()]
    semantic_tags: list[str] = []
    for it in intents:
        if q and it["phrase"] in q:
            semantic_tags += [x for x in it["tags"].split(",") if x]
    semantic_tags = list(dict.fromkeys(semantic_tags))

    if semantic_tags:
        narrowed = [c for c in pool if any(t in tag_map.get(c["id"], []) for t in semantic_tags)]
        if narrowed:
            pool = narrowed

    scored: list[dict] = []
    mode = "filter"
    if groups:
        def collect(and_mode: bool):
            res = []
            for c in pool:
                tags = tag_map.get(c["id"], [])
                total, hits = 0, 0
                for g in groups:
                    prim = max((_score(v, c, tags) for v in g["primary"]), default=0)
                    if prim:
                        hits += 1
                        total += prim
                        continue
                    hits_ng = 0
                    ng_score = 0
                    for v in g["fallback"]:
                        s = _score(v, c, tags, fuzzy=False)
                        if s:
                            hits_ng += 1
                            ng_score += s
                    need = 1 if len(g["fallback"]) <= 1 else max(2, (len(g["fallback"]) + 1) // 2)
                    if hits_ng >= need:
                        hits += 1
                        total += int(ng_score * 0.6)
                sem_hit = [t for t in semantic_tags if t in tags]
                if sem_hit:
                    total += 16 * len(sem_hit)
                if and_mode and hits < len(groups):
                    continue
                if not and_mode and hits == 0 and not sem_hit:
                    continue
                res.append({**c, "score": total, "tags": tags,
                            "semantic": sem_hit, "hit_groups": hits})
            return res

        scored = collect(True)
        mode = "and"
        if not scored:
            scored = collect(False)
            mode = "or"
        scored.sort(key=lambda x: (-x["score"], x["id"]))
    else:
        scored = [{**c, "score": 0, "tags": tag_map.get(c["id"], []),
                   "semantic": [], "hit_groups": 0} for c in pool]

    did_you_mean = None
    if q and not scored:
        cands = []
        for tag in {t for ts in tag_map.values() for t in ts}:
            cands.append((_ratio(tag, q), tag))
        for c in companies:
            cands.append((_ratio(c["name"], q), c["name"]))
            cands.append((_ratio(c["name"][:len(q)], q), c["name"]))
        cands.sort(reverse=True)
        thr = 0.5 if len(q) <= 3 else 0.7
        if cands and cands[0][0] >= thr and cands[0][1] != q:
            did_you_mean = cands[0][1]

    total = len(scored)
    start = (page - 1) * size
    return {"total": total, "page": page, "size": size,
            "pages": (total + size - 1) // size if total else 1,
            "mode": mode,
            "tokens": [g["primary"][0] for g in groups],
            "semantic_tags": semantic_tags,
            "did_you_mean": did_you_mean,
            "items": scored[start:start + size]}
