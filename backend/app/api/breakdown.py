from __future__ import annotations

import json
import os

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.orm import Session

from ..models.models import User
from .deps import current_user, get_db

router = APIRouter(prefix="/api", tags=["breakdown"])

# 产品 -> 拆解模板（规则引擎；无 Key 时的降级路径）
TEMPLATES: dict[str, list[dict]] = {
    "充电宝": [
        ("电芯", "聚合物/圆柱电芯，10000mAh 规格", "电芯,电池"),
        ("电池PACK厂", "电芯组装 + BMS 保护板", "电池,储能"),
        ("代工厂/ODM", "整机组装、老化测试、出货", "代工,消费电子"),
        ("外壳结构件", "ABS/PC 外壳、注塑模具", "消费电子,硬件"),
        ("PCBA 主板", "主控芯片、升压电路、贴片", "消费电子,硬件"),
        ("接口与线材", "USB-C / Lightning 接口、数据线", "消费电子,硬件"),
        ("认证检测", "3C、CE、FCC、UN38.3 空运鉴定", "认证"),
        ("包装印刷", "彩盒、说明书、条形码", "包装"),
        ("跨境物流", "头程海运/空运 + 海外仓", "物流,跨境,仓储"),
        ("电商渠道", "天猫/京东/亚马逊店铺运营", "电商,零售,跨境"),
    ],
    "电动车": [
        ("动力电芯", "磷酸铁锂/三元电芯", "电芯,电池"),
        ("电机电控", "驱动电机 + 控制器", "汽车,整车,制造"),
        ("车架结构件", "车架、悬挂、冲压件", "制造,装备,工业"),
        ("整车代工", "整车组装与检测", "汽车,整车,代工"),
        ("充电模块", "车载充电机、充电桩", "新能源,电池"),
        ("认证检测", "3C、工信部公告", "认证"),
        ("物流仓储", "整车运输", "物流,运输"),
    ],
    "光伏": [
        ("硅片", "单晶硅片", "光伏,材料"),
        ("电池片", "PERC/TOPCon 电池片", "光伏,电池"),
        ("组件封装", "EVA、背板、边框", "光伏,材料,制造"),
        ("支架与逆变器", "跟踪支架、组串逆变器", "光伏,储能,新能源"),
        ("物流", "大件运输", "物流,运输"),
    ],
}

GENERIC = [
    ("原材料", "按产品品类确定主要原料", ""),
    ("代工厂", "整机/部件代工生产", "代工,制造"),
    ("包装", "彩盒与说明书", "制造,包装"),
    ("物流", "干线运输与仓储", "物流,供应链"),
    ("销售渠道", "线上/线下渠道", "电商,零售"),
]


def _detect_product(text: str) -> str:
    for k in TEMPLATES:
        if k in text:
            return k
    if "移动电源" in text or "充电" in text:
        return "充电宝"
    return "通用"


def _match_companies(db: Session, tags: list[str], limit: int = 3) -> list[dict]:
    """按标签匹配，越"稀有的标签"权重越高（避免"制造/工业"这种大标签把结果带偏）

    注意：tags 可能来自大模型输出，必须参数化，绝不能拼进 SQL。
    """
    if not tags:
        return []
    tags = [t for t in tags if isinstance(t, str)][:8]
    if not tags:
        return []
    freq = {r["tag"]: r["c"] for r in db.execute(text(
        "SELECT tag, COUNT(*) AS c FROM company_tags GROUP BY tag")).mappings()}
    rows = db.execute(text("""
        SELECT c.id, c.name, c.province, c.city, t.tag
        FROM companies c JOIN company_tags t ON t.company_id = c.id
        WHERE t.tag IN :tags
    """), {"tags": tuple(tags)}).mappings()
    agg: dict[int, dict] = {}
    for r in rows:
        w = 1.0 / (1.0 + (freq.get(r["tag"], 1) / 10.0))
        e = agg.setdefault(r["id"], {"id": r["id"], "name": r["name"],
                                     "province": r["province"], "city": r["city"],
                                     "hit": 0, "score": 0.0, "tags": []})
        e["hit"] += 1
        e["score"] += w
        e["tags"].append(r["tag"])
    out = sorted(agg.values(), key=lambda x: (-x["score"], -x["hit"], x["id"]))
    for e in out:
        e["score"] = round(e["score"], 2)
    return out[:limit]


def _tag_vocab(db: Session, limit: int = 40) -> list[str]:
    rows = db.execute(text(
        "SELECT tag, COUNT(*) c FROM company_tags GROUP BY tag ORDER BY c DESC LIMIT :l"),
        {"l": limit}).mappings()
    return [r["tag"] for r in rows]


def _ai_items(text: str, key: str, db: Session) -> list[dict] | None:
    try:
        from openai import OpenAI
        client = OpenAI(api_key=key, base_url=os.getenv("LLM_BASE_URL", "https://api.deepseek.com"))
        tags = _tag_vocab(db)
        prompt = (
            f"用户想做：{text}。请按 BOM / 供应链把它拆成 **5-6 个具体环节**，按重要性从高到低。\n"
            "环节名要具体（例如：电芯、电池PACK、外壳注塑、PCBA贴片、认证检测），"
            "**不要用「采购/生产/服务/销售」这类泛词**。\n"
            "只输出 JSON 数组，不要任何解释，每项形如：\n"
            '{"link":"具体环节名","item":"这个环节要解决什么","spec":"规格或要求","tags":["标签1"]}\n'
            f"tags 从下面词表里选 1-2 个与环节直接相关的品类词；没有合适的就输出 []，"
            f"不要用「供应链/品牌/科技/制造」这类泛词硬凑：{', '.join(tags)}"
        )
        r = client.chat.completions.create(model=os.getenv("LLM_MODEL", "deepseek-chat"),
                                           messages=[{"role": "user", "content": prompt}], timeout=25)
        content = r.choices[0].message.content.strip()
        start, end = content.find("["), content.rfind("]")
        data = json.loads(content[start:end + 1])
        # 过滤「采购/生产/服务」这类泛化环节；太少或太泛就退回规则模板
        generic = {"采购", "生产", "服务", "销售", "研发", "制造", "运营", "管理", "供应"}
        data = [d for d in data if (d.get("link") or "").strip() not in generic]
        if len(data) < 4:
            return None
        block_tags = {"供应链", "品牌", "数字化", "互联网", "科技", "工业", "自动化",
                      "出海", "管理", "平台", "零售", "制造"}
        out = []
        for d in data:
            tags = [t for t in (d.get("tags") or []) if t not in block_tags][:2]
            out.append({"link": d.get("link", ""), "item": d.get("item", ""),
                        "spec": d.get("spec", ""), "tags": tags})
        return out[:6]
    except Exception:
        return None


class ReqIn(BaseModel):
    text: str = Field(min_length=2, max_length=200)


@router.post("/breakdown")
def breakdown(body: ReqIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    product = _detect_product(body.text)
    degraded, provider = True, "rule-engine"
    items: list[dict] = []

    key = os.getenv("LLM_API_KEY", "").strip()
    if key:
        ai = _ai_items(body.text, key, db)
        if ai:
            items = ai
            degraded, provider = False, "deepseek"

    if not items:
        tpl = TEMPLATES.get(product, GENERIC)
        items = [{"link": a, "item": a, "spec": b, "tags": [t for t in c.split(",") if t]} for a, b, c in tpl]

    # 去重 + 控制条数（页面默认只展示前 6 项，其余折叠）
    seen, cleaned = set(), []
    for it in items:
        key = (it.get("link") or it.get("item") or "").strip()
        if not key or key in seen:
            continue
        seen.add(key)
        cleaned.append(it)
    items = cleaned[:6]
    for i, it in enumerate(items, 1):
        it["priority"] = "核心" if i <= 2 else ("重要" if i <= 4 else "一般")

    db.execute(text("INSERT INTO breakdowns(input_text,product,item_count,degraded,provider,created_by) "
                    "VALUES (:t,:p,:n,:d,:pv,:u)"),
               {"t": body.text, "p": product, "n": len(items),
                "d": 1 if degraded else 0, "pv": provider, "u": user.id})
    bid = db.execute(text("SELECT LAST_INSERT_ID()")).scalar()

    out, matched_total = [], 0
    for i, it in enumerate(items, 1):
        tags = it.get("tags") or []
        cands = _match_companies(db, tags, 2)
        if cands:
            matched_total += 1
        db.execute(text("""INSERT INTO breakdown_items
            (breakdown_id,seq,link,item_name,spec,required_tags,matched,candidate_ids,note)
            VALUES (:b,:s,:l,:i,:sp,:t,:m,:c,:n)"""),
            {"b": bid, "s": i, "l": it.get("link", "")[:50], "i": it.get("item", "")[:80],
             "sp": (it.get("spec") or "")[:200], "t": ",".join(tags)[:100],
             "m": 1 if cands else 0,
             "c": ",".join(str(c["id"]) for c in cands)[:200],
             "n": "" if cands else "库内暂无匹配供应商"})
        out.append({"seq": i, "link": it.get("link"), "item": it.get("item"),
                    "spec": it.get("spec"), "tags": tags, "priority": it.get("priority"),
                    "candidates": cands, "matched": bool(cands)})

    db.execute(text("UPDATE breakdowns SET matched_count=:m WHERE id=:id"),
               {"m": matched_total, "id": bid})
    db.commit()
    return {"id": bid, "input": body.text, "product": product,
            "degraded": degraded, "provider": provider,
            "item_count": len(out), "matched_count": matched_total,
            "summary": f"「{product}」拆成 {len(out)} 个环节，{matched_total} 个已找到可对接企业",
            "items": out}


@router.get("/breakdowns")
def history(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return [dict(r) for r in db.execute(text(
        "SELECT id, input_text, product, item_count, matched_count, degraded, created_at "
        "FROM breakdowns ORDER BY id DESC LIMIT 10")).mappings()]


@router.get("/breakdowns/{bid}")
def detail(bid: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    b = db.execute(text("SELECT * FROM breakdowns WHERE id=:id"), {"id": bid}).mappings().first()
    if not b:
        raise HTTPException(404, "拆解记录不存在")
    items = [dict(r) for r in db.execute(text(
        "SELECT * FROM breakdown_items WHERE breakdown_id=:id ORDER BY seq"), {"id": bid}).mappings()]
    for it in items:
        ids = [int(x) for x in (it["candidate_ids"] or "").split(",") if x.isdigit()]
        it["candidates"] = [dict(r) for r in db.execute(text(
            "SELECT id, name, province, city FROM companies WHERE id IN :ids"
        ), {"ids": tuple(ids)}).mappings()] if ids else []
    return {**dict(b), "items": items}