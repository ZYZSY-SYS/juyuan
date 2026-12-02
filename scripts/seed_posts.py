"""需求墙 / 广告位 演示数据"""
from __future__ import annotations
import sys
import pymysql

DB = "customer_enable"

POSTS = [
    # (type, title, content, category, region, budget, 企业名关键字, 联系人, 电话, 微信)
    ("需求", "求购 10000mAh 聚合物电芯，月需 30 万只",
     "做磁吸充电宝，需要稳定供货的聚合物电芯，要求循环 500 次以上，支持打样。长期合作，可预付 30%。",
     "电芯", "广东", "8-12 元/只", "倍思", "刘经理", "13800000004", "beisi-liu"),
    ("需求", "寻找注塑模具厂，做充电宝外壳（月 5 万套）",
     "需要开模 + 注塑，ABS/PC 材质，表面处理哑光。希望是东莞/深圳本地厂，能配合改模。",
     "模具", "广东", "面议", "绿联", "孙经理", "13800000006", "ugreen-sun"),
    ("需求", "跨境物流：深圳→东南亚，双清包税",
     "月出货 300 方，需要东南亚专线，海运 + 尾程派送，能提供清关资料。",
     "物流", "广东", "8-15 万/月", "安克创新", "赵经理", "13800000005", "anker-zhao"),
    ("需求", "求代工厂：小批量试产 500 台",
     "新产品试产，500 台起，后续可能放量到 5000 台/月。需要能配合小单的工厂。",
     "代工", "广东", "面议", "深圳市倍思科技有限公司", "刘经理", "13800000004", "beisi-liu"),
    ("需求", "找包装厂：彩盒 + 说明书，月 2 万套",
     "彩盒四色印刷，带烫金，配中英文说明书。需要能开版打样的。",
     "包装", "广东", "3-5 元/套", "深圳市绿联科技股份有限公司", "孙经理", "13800000006", "ugreen-sun"),
    ("需求", "寻光伏接线盒供应商（月 10 万套）",
     "用于分布式光伏组件，需要 TUV 认证，IP68。",
     "光伏", "江苏", "面议", "天合光能", "周经理", "13800000007", "trina-zhou"),
    ("需求", "找汽配压铸厂：铝合金支架，年 50 万件",
     "需要 IATF16949，能提供材质报告。宁波/台州优先。",
     "汽配", "浙江", "15-20 元/件", "宁波均胜电子股份有限公司", "吴经理", "13800000008", "joyson-wu"),
    ("需求", "小程序开发商：门店预约系统",
     "10 家门店，需要预约 + 会员 + 储值，预算 5 万内，2 个月内交付。",
     "软件", "广东", "3-5 万", "广州逸仙电子商务有限公司（完美日记）", "陈经理", "13800000011", "yixian-chen"),
    ("广告", "深圳华强北 · 电子元器件一站式配单",
     "电阻电容、连接器、MCU 现货，支持小批量配单，当天发货。档口直供，价格可谈。",
     "电子", "广东", "", "深圳市倍思科技有限公司", "刘经理", "13800000004", "beisi-liu"),
    ("广告", "东莞注塑模具厂 · 接小单快反",
     "50 台注塑机，最快 7 天出模。支持 500 件起订，免费打样。",
     "模具", "广东", "", "东莞新能源科技有限公司（ATL）", "王经理", "13800000003", "atl-wang"),
    ("广告", "义乌小商品 · 饰品批发一件代发",
     "耳饰、项链、发饰，3000+ SKU，支持一件代发，跨境小包 48 小时出仓。",
     "小商品", "浙江", "", "北京泡泡玛特文化创意有限公司", "李经理", "13800000012", "popmart-li"),
    ("广告", "跨境物流 · 东南亚专线 首重 9.9",
     "深圳仓直发，马来西亚/泰国/越南 5-7 天，双清包税，可代贴标。",
     "物流", "广东", "", "顺丰控股股份有限公司", "郑经理", "13800000009", "sf-zheng"),
]


def main() -> int:
    conn = pymysql.connect(host="127.0.0.1", user="root", password="123456",
                           database=DB, charset="utf8mb4", autocommit=True)
    with conn, conn.cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM posts")
        if cur.fetchone()[0] > 0:
            print("[skip] posts already seeded")
            return 0
        # 给用户挂公司，便于"联系我"时生成对接
        for ddl in ["ALTER TABLE users ADD COLUMN company_id INT NULL"]:
            try:
                cur.execute(ddl)
            except Exception:
                pass
        cur.execute("UPDATE users SET company_id=1 WHERE username='admin' AND company_id IS NULL")
        cur.execute("UPDATE users SET company_id=2 WHERE username='manager01' AND company_id IS NULL")
        cur.execute("UPDATE users SET company_id=4 WHERE username='sales01' AND company_id IS NULL")
        cur.execute("UPDATE users SET company_id=5 WHERE username='sales02' AND company_id IS NULL")

        n = 0
        for (typ, title, content, cat, region, budget, comp_kw, cname, phone, wechat) in POSTS:
            cur.execute("SELECT id FROM companies WHERE name LIKE %s LIMIT 1", (f"%{comp_kw}%",))
            row = cur.fetchone()
            cid = row[0] if row else None
            cur.execute("""INSERT INTO posts
                (type,title,content,category,region,budget,company_id,contact_name,
                 contact_phone,contact_wechat,status,views,contacts)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,'已发布',%s,%s)""",
                (typ, title, content, cat, region, budget, cid, cname, phone, wechat,
                 __import__("random").randint(12, 260), __import__("random").randint(0, 9)))
            n += 1
        cur.execute("SELECT type, COUNT(*) FROM posts GROUP BY type")
        print("[ok] posts:", dict(cur.fetchall()), "added:", n)
    return 0


if __name__ == "__main__":
    sys.exit(main())