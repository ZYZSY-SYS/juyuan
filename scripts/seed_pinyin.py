"""拼音字段 + 意图词典（语义近似）"""
from __future__ import annotations
import sys
import pymysql
from pypinyin import lazy_pinyin, Style

DB = "customer_enable"

# 意图词典：一句话 -> 标签集合（规则版"语义搜索"）
INTENTS = [
    ("充电宝", ["电池", "消费电子", "电芯"]),
    ("移动电源", ["电池", "消费电子"]),
    ("电动车", ["汽车", "新能源", "整车"]),
    ("造车", ["汽车", "整车"]),
    ("光伏", ["光伏", "新能源", "材料"]),
    ("储能", ["储能", "电池", "新能源"]),
    ("锂电", ["电池", "锂电", "电芯"]),
    ("正极", ["材料", "正极"]),
    ("出海", ["跨境", "外贸", "出海"]),
    ("跨境电商", ["跨境", "电商", "外贸"]),
    ("快递", ["物流", "快递"]),
    ("仓储", ["物流", "仓储"]),
    ("代工", ["消费电子", "代工", "制造"]),
    ("面板", ["显示", "制造"]),
    ("家电", ["家电", "制造"]),
    ("无人机", ["无人机", "消费电子"]),
    ("机器人", ["机器人", "自动化", "制造"]),
    ("工程机械", ["工程机械", "装备", "制造"]),
    ("服装", ["服装", "品牌", "电商"]),
    ("食品", ["食品", "消费", "零售"]),
]


def main() -> int:
    conn = pymysql.connect(host="127.0.0.1", user="root", password="123456",
                           database=DB, charset="utf8mb4", autocommit=True)
    with conn, conn.cursor() as cur:
        # 列
        for ddl in [
            "ALTER TABLE companies ADD COLUMN pinyin VARCHAR(120) NULL",
            "ALTER TABLE companies ADD COLUMN pinyin_abbr VARCHAR(40) NULL",
        ]:
            try:
                cur.execute(ddl)
            except Exception:
                pass
        # 意图表
        cur.execute("""CREATE TABLE IF NOT EXISTS search_intents (
            id INT PRIMARY KEY AUTO_INCREMENT,
            phrase VARCHAR(30) NOT NULL UNIQUE,
            tags VARCHAR(200) NOT NULL
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""")
        cur.execute("DELETE FROM search_intents")
        cur.executemany("INSERT INTO search_intents(phrase,tags) VALUES (%s,%s)",
                        [(p, ",".join(t)) for p, t in INTENTS])

        # 填拼音
        cur.execute("SELECT id, name, short_name FROM companies")
        rows = cur.fetchall()
        for cid, name, short in rows:
            full = "".join(lazy_pinyin(name))
            abbr = "".join(lazy_pinyin(name, style=Style.FIRST_LETTER))
            cur.execute("UPDATE companies SET pinyin=%s, pinyin_abbr=%s WHERE id=%s",
                        (full, abbr, cid))
        print(f"[ok] pinyin filled for {len(rows)} companies, intents={len(INTENTS)}")
        cur.execute("SELECT name, pinyin, pinyin_abbr FROM companies WHERE name LIKE %s LIMIT 3", ("%比亚迪%",))
        for r in cur.fetchall():
            print("  ", r)
    return 0


if __name__ == "__main__":
    sys.exit(main())
