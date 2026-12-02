"""给 210 家企业打多标签 + 建同义词表"""
from __future__ import annotations
import sys
import pymysql

DB = "customer_enable"

# 行业 -> 默认标签
IND_TAGS = {
    "汽车新能源": ["汽车", "新能源", "整车", "出行"],
    "电池储能": ["电池", "储能", "锂电", "电芯", "新能源"],
    "科技互联网": ["科技", "互联网", "软件", "数字化"],
    "电商零售": ["电商", "零售", "品牌", "消费"],
    "外贸跨境": ["外贸", "跨境", "出海", "供应链"],
    "物流供应链": ["物流", "供应链", "仓储", "运输"],
    "材料化工": ["材料", "化工", "正极", "锂电"],
    "消费电子": ["消费电子", "硬件", "3C", "智能硬件"],
    "制造工业": ["制造", "工业", "装备", "自动化"],
    "电池": ["电池", "新能源"],
    "材料": ["材料"],
    "物流": ["物流"],
}

# 重点企业人工覆盖（关键词匹配公司名）
OVERRIDE = {
    "比亚迪": ["汽车", "电池", "新能源", "科技", "整车", "储能"],
    "宁德时代": ["电池", "储能", "锂电", "新能源"],
    "华为": ["科技", "通信", "手机", "芯片", "云"],
    "小米": ["科技", "手机", "汽车", "智能家居", "硬件"],
    "美的": ["家电", "制造", "智能家居"],
    "格力": ["家电", "制造", "空调"],
    "海尔": ["家电", "制造", "智能家居"],
    "SHEIN": ["电商", "跨境", "服装", "出海"],
    "希音": ["电商", "跨境", "服装", "出海"],
    "顺丰": ["物流", "快递", "供应链"],
    "福耀": ["汽车", "玻璃", "零部件"],
    "华友钴业": ["材料", "电池", "钴", "前驱体"],
    "大疆": ["无人机", "消费电子", "科技", "硬件"],
    "欣旺达": ["电池", "电芯", "消费电子", "储能"],
    "ATL": ["电池", "电芯", "消费电子"],
    "亿纬锂能": ["电池", "储能", "锂电"],
    "隆基": ["光伏", "新能源", "材料"],
    "阳光电源": ["光伏", "储能", "新能源"],
    "京东方": ["显示", "面板", "制造", "科技"],
    "立讯": ["消费电子", "代工", "硬件"],
    "歌尔": ["消费电子", "声学", "硬件"],
    "三一": ["制造", "工程机械", "装备"],
    "中联重科": ["制造", "工程机械", "装备"],
    "阿里": ["电商", "科技", "云", "互联网"],
    "腾讯": ["科技", "互联网", "游戏", "社交"],
    "字节": ["科技", "互联网", "内容", "短视频"],
    "京东": ["电商", "物流", "零售"],
    "拼多多": ["电商", "零售"],
    "美团": ["互联网", "本地生活", "配送"],
    "蔚来": ["汽车", "新能源", "整车"],
    "小鹏": ["汽车", "新能源", "智能驾驶"],
    "理想": ["汽车", "新能源", "整车"],
    "广汽": ["汽车", "新能源", "整车", "广州"],
    "上汽": ["汽车", "新能源", "整车"],
    "东风": ["汽车", "新能源", "整车"],
    "长城": ["汽车", "新能源", "整车"],
    "奇瑞": ["汽车", "出口", "整车"],
}

SYNONYMS = [
    ("汽车", "整车"), ("整车", "汽车"), ("新能源汽车", "新能源"),
    ("电池", "电芯"), ("电芯", "电池"), ("锂电", "电池"), ("锂电池", "电池"),
    ("储能", "电池"), ("新能源", "光伏"), ("光伏", "新能源"),
    ("电商", "网购"), ("网购", "电商"), ("电商", "零售"), ("零售", "电商"),
    ("外贸", "跨境"), ("跨境", "外贸"), ("出海", "跨境"),
    ("物流", "快递"), ("快递", "物流"), ("仓储", "物流"),
    ("科技", "技术"), ("技术", "科技"), ("互联网", "科技"),
    ("手机", "消费电子"), ("3C", "消费电子"),
    ("制造", "工业"), ("工业", "制造"),
    ("广州", "广汽"), ("深圳", "比亚迪"),
]


def main() -> int:
    conn = pymysql.connect(host="127.0.0.1", user="root", password="123456",
                           database=DB, charset="utf8mb4", autocommit=True)
    with conn, conn.cursor() as cur:
        cur.execute("SELECT id, name, industry FROM companies")
        rows = cur.fetchall()
        cur.execute("DELETE FROM company_tags")
        batch = []
        for cid, name, ind in rows:
            tags = set(IND_TAGS.get(ind or "", []))
            for kw, extra in OVERRIDE.items():
                if kw in name:
                    tags |= set(extra)
            for t in tags:
                batch.append((cid, t, "industry" if t in IND_TAGS.get(ind or "", []) else "capability", 10))
        cur.executemany("INSERT IGNORE INTO company_tags(company_id,tag,kind,weight) VALUES (%s,%s,%s,%s)", batch)

        cur.execute("DELETE FROM search_synonyms")
        cur.executemany("INSERT IGNORE INTO search_synonyms(word,synonym) VALUES (%s,%s)", SYNONYMS)

        cur.execute("SELECT COUNT(*) FROM company_tags"); tc = cur.fetchone()[0]
        cur.execute("SELECT COUNT(DISTINCT tag) FROM company_tags"); tt = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM search_synonyms"); sc = cur.fetchone()[0]
    print(f"[ok] tags={tc} distinct={tt} synonyms={sc}")
    return 0


if __name__ == "__main__":
    sys.exit(main())