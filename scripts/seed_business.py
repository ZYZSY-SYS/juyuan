"""对接/合同/财务演示数据"""
from __future__ import annotations
import sys
import pymysql

DB = "customer_enable"


def main() -> int:
    conn = pymysql.connect(host="127.0.0.1", user="root", password="123456",
                           database=DB, charset="utf8mb4", autocommit=True)
    with conn, conn.cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM deals")
        if cur.fetchone()[0] > 0:
            print("[skip] deals already seeded")
            return 0

        # 3 条对接：倍思→欣旺达、Anker→ATL、绿联→鹏辉
        rows = [
            ("D20261201001", "充电宝电芯采购对接", 1, 3, 4, 2, 1, "沟通中",
             "等对方提供电芯规格书", "2026-12-05", 15000000),
            ("D20261201002", "移动电源电芯补充产能", 2, 4, 5, 3, 1, "已报价",
             "对方报价 0.42 元/只，待确认", "2026-12-06", 8000000),
            ("D20261201003", "低价位充电宝电芯", 3, 10, 6, 11, 1, "待联系",
             "先电话确认需求量", "2026-12-04", 3000000),
        ]
        cur.executemany(
            "INSERT INTO deals(deal_no,title,demand_id,resource_id,buyer_company_id,"
            "supplier_company_id,owner_id,status,next_action,next_at,amount) "
            "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)", rows)

        cur.execute("SELECT id, status FROM deals ORDER BY id")
        deals = cur.fetchall()
        events = []
        for did, status in deals:
            events.append((did, None, "待联系", "新建对接", 1))
            if status in ("沟通中", "已报价"):
                events.append((did, "待联系", "沟通中", "已电话沟通，对方有兴趣", 1))
            if status == "已报价":
                events.append((did, "沟通中", "已报价", "已发出正式报价单", 1))
        cur.executemany("INSERT INTO deal_events(deal_id,from_status,to_status,note,operator_id) "
                        "VALUES (%s,%s,%s,%s,%s)", events)

        cur.executemany(
            "INSERT INTO contracts(contract_no,deal_id,title,amount,status,signed_at) "
            "VALUES (%s,%s,%s,%s,%s,%s)",
            [("C20261201001", 2, "移动电源电芯年度框架合同", 8000000, "执行中", "2026-12-01"),
             ("C20261201002", 1, "充电宝电芯首批采购合同", 3000000, "已签", "2026-12-02")])

        cur.executemany(
            "INSERT INTO receivables(contract_id,amount_due,amount_paid,due_date,status) "
            "VALUES (%s,%s,%s,%s,%s)",
            [(1, 8000000, 3000000, "2027-01-15", "部分"),
             (2, 3000000, 0, "2026-12-20", "未收")])

        cur.execute("SELECT id FROM receivables ORDER BY id")
        rids = [r[0] for r in cur.fetchall()]
        cur.executemany("INSERT INTO payments_in(receivable_id,amount,paid_at,note) VALUES (%s,%s,%s,%s)",
                        [(rids[0], 3000000, "2026-12-02", "首款 30%")])

        cur.execute("SELECT COUNT(*) FROM deals"); d = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM contracts"); c = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM receivables"); r = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM deal_events"); e = cur.fetchone()[0]
    print(f"[ok] deals={d} contracts={c} receivables={r} events={e}")
    return 0


if __name__ == "__main__":
    sys.exit(main())