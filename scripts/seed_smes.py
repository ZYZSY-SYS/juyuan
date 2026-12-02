"""扩充企业库：产业带中小微企业（演示数据，名称虚构）+ 字段加深"""
from __future__ import annotations
import random
import sys
import pymysql

DB = "customer_enable"
random.seed(20261202)

# 产业带：(省, 市, 主行业, 数量, 主营产品, 标签, 规模偏好)
CLUSTERS = [
    ("广东", "深圳", "消费电子", 60, ["PCB 贴片", "连接器", "充电器", "蓝牙模组"],
     ["消费电子", "PCBA", "组装", "贴片"], ["微型", "小型", "小型", "中型"]),
    ("广东", "东莞", "制造工业", 60, ["注塑模具", "精密结构件", "五金冲压", "硅胶件"],
     ["模具", "注塑", "制造", "五金"], ["微型", "小型", "小型", "中型"]),
    ("广东", "佛山", "制造工业", 40, ["小家电", "五金配件", "LED 驱动", "不锈钢制品"],
     ["家电", "制造", "五金", "照明"], ["微型", "小型", "中型"]),
    ("广东", "中山", "制造工业", 30, ["LED 灯饰", "灯具配件", "驱动电源"],
     ["照明", "灯饰", "制造"], ["微型", "小型", "小型"]),
    ("广东", "汕头", "制造工业", 30, ["塑料玩具", "毛绒玩具", "玩具包装"],
     ["玩具", "注塑", "包装"], ["微型", "小型", "小型"]),
    ("福建", "泉州", "电商零售", 40, ["运动鞋", "服装代工", "箱包", "面料"],
     ["鞋", "服装", "代工", "品牌"], ["小型", "中型", "中型"]),
    ("浙江", "金华", "电商零售", 40, ["小商品", "饰品", "家居用品", "节庆用品"],
     ["小商品", "饰品", "电商", "跨境"], ["微型", "小型", "小型"]),
    ("浙江", "金华", "制造工业", 30, ["保温杯", "五金工具", "健身器材"],
     ["五金", "杯壶", "制造"], ["小型", "中型"]),
    ("浙江", "宁波", "汽车新能源", 40, ["汽车零部件", "模具", "压铸件", "线束"],
     ["汽配", "模具", "汽车", "压铸"], ["小型", "中型", "中型"]),
    ("浙江", "温州", "电商零售", 30, ["眼镜", "打火机", "鞋类", "剃须刀"],
     ["眼镜", "小商品", "鞋", "制造"], ["微型", "小型"]),
    ("江苏", "苏州", "制造工业", 40, ["精密机加工", "自动化设备", "治具夹具"],
     ["精密", "自动化", "制造", "装备"], ["小型", "中型", "中型"]),
    ("江苏", "常州", "电池储能", 20, ["光伏接线盒", "储能结构件", "电池托盘"],
     ["光伏", "储能", "材料", "制造"], ["小型", "中型"]),
    ("福建", "宁德", "材料化工", 20, ["正极材料", "电解液", "电池壳体"],
     ["材料", "电池", "电芯", "化工"], ["小型", "中型"]),
    ("山东", "青岛", "制造工业", 20, ["食品包装", "纸箱", "冷链设备"],
     ["包装", "食品", "制造"], ["微型", "小型"]),
    ("广东", "广州", "外贸跨境", 30, ["跨境代运营", "海外仓服务", "报关代理"],
     ["跨境", "电商", "报关", "物流"], ["微型", "小型"]),
    ("广东", "深圳", "科技互联网", 30, ["SaaS 工具", "小程序开发", "数据服务"],
     ["科技", "软件", "数字化"], ["微型", "小型"]),
]

# 名称用字
A = "华鑫盛宏泰恒联创嘉瑞昌隆源正泰达信立新广利"
B = "辉腾飞越达通远诚品优特美佳高科"
SUFFIX = ["有限公司", "实业有限公司", "科技有限公司"]

PRODUCT_TAIL = {
    "深圳": ["电子", "精密", "光电"],
    "东莞": ["精密", "模具", "五金"],
    "佛山": ["电器", "五金", "照明"],
    "中山": ["照明", "灯饰"],
    "汕头": ["玩具", "塑胶"],
    "泉州": ["鞋业", "服饰", "箱包"],
    "金华": ["饰品", "日用品", "工贸"],
    "宁波": ["汽配", "压铸", "模塑"],
    "温州": ["眼镜", "轻工"],
    "苏州": ["精密", "自动化"],
    "常州": ["新能源", "结构件"],
    "宁德": ["材料", "新能源"],
    "青岛": ["包装", "食品机械"],
    "广州": ["跨境", "供应链"],
}

CERT_POOL = ["ISO9001", "ISO14001", "CE", "RoHS", "3C", "BSCI", "IATF16949", "REACH"]
MARKET_POOL = ["内销", "内销", "欧美", "东南亚", "中东", "日韩", "全球"]


def gen_name(city: str) -> str:
    tail = random.choice(PRODUCT_TAIL.get(city, ["实业", "工贸"]))
    core = random.choice(A) + random.choice(B)
    return f"{city}{core}{tail}{random.choice(SUFFIX)}"


def main() -> int:
    conn = pymysql.connect(host="127.0.0.1", user="root", password="123456",
                           database=DB, charset="utf8mb4", autocommit=True)
    with conn, conn.cursor() as cur:
        # 1) 加深字段
        for ddl in [
            "ALTER TABLE companies ADD COLUMN scale VARCHAR(10) NULL",
            "ALTER TABLE companies ADD COLUMN founded_year SMALLINT NULL",
            "ALTER TABLE companies ADD COLUMN reg_capital DECIMAL(10,2) NULL",
            "ALTER TABLE companies ADD COLUMN employees SMALLINT NULL",
            "ALTER TABLE companies ADD COLUMN main_products VARCHAR(200) NULL",
            "ALTER TABLE companies ADD COLUMN certifications VARCHAR(200) NULL",
            "ALTER TABLE companies ADD COLUMN export_markets VARCHAR(100) NULL",
            "ALTER TABLE companies ADD COLUMN data_source VARCHAR(20) DEFAULT '公开信息'",
        ]:
            try:
                cur.execute(ddl)
            except Exception:
                pass

        # 2) 已有的 210 家标注来源与规模
        cur.execute("UPDATE companies SET data_source='公开信息' WHERE data_source IS NULL OR data_source=''")
        cur.execute("UPDATE companies SET scale='大型' WHERE scale IS NULL OR scale=''")

        cur.execute("SELECT name FROM companies")
        exist = {r[0] for r in cur.fetchall()}

        added, tag_rows = 0, []
        for prov, city, ind, cnt, products, tags, scales in CLUSTERS:
            for _ in range(cnt):
                for _try in range(6):
                    name = gen_name(city)
                    if name not in exist:
                        break
                else:
                    continue
                exist.add(name)
                scale = random.choice(scales)
                emp = {"微型": random.randint(3, 15), "小型": random.randint(16, 120),
                       "中型": random.randint(121, 600)}[scale]
                cur.execute("""INSERT INTO companies
                    (name, short_name, industry, province, city, scale, founded_year,
                     reg_capital, employees, main_products, certifications, export_markets,
                     contact_name, contact_phone, data_source)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,'演示')""",
                    (name, name[:14], ind, prov, city, scale,
                     random.randint(2003, 2023), round(random.uniform(50, 3000), 2), emp,
                     "、".join(random.sample(products, min(2, len(products)))),
                     "、".join(random.sample(CERT_POOL, random.randint(1, 3))),
                     random.choice(MARKET_POOL),
                     f"{random.choice('赵钱孙李周吴郑王')}经理",
                     f"1{random.choice('3578')}{random.randint(10,99)}{random.randint(1000,9999)}"))
                cid = cur.lastrowid
                added += 1
                for t in set(tags):
                    tag_rows.append((cid, t, "cluster", 10))
                if scale in ("微型", "小型"):
                    tag_rows.append((cid, "中小微", "scale", 5))
                if random.random() < 0.5:
                    tag_rows.append((cid, "接小单", "capability", 5))

        cur.executemany("INSERT IGNORE INTO company_tags(company_id,tag,kind,weight) VALUES (%s,%s,%s,%s)", tag_rows)

        # 3) 给"中小微"打标（已有的也标）
        cur.execute("""INSERT IGNORE INTO company_tags(company_id, tag, kind, weight)
                       SELECT id, '中小微', 'scale', 5 FROM companies WHERE scale IN ('微型','小型')""")

        cur.execute("SELECT COUNT(*), SUM(scale='微型'), SUM(scale='小型'), SUM(scale='中型'), SUM(scale='大型') FROM companies")
        total, micro, small, mid, big = cur.fetchone()
        cur.execute("SELECT COUNT(*) FROM company_tags")
        tags_total = cur.fetchone()[0]
    print(f"[ok] added={added} total={total} (微型{micro} 小型{small} 中型{mid} 大型{big}) tags={tags_total}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
