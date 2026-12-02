"""建库 + 建表 + 种子数据（步骤 7）"""
from __future__ import annotations
import pathlib, sys
import pymysql
from passlib.context import CryptContext

ROOT = pathlib.Path(__file__).resolve().parents[1]
DB = "customer_enable"
pwd = CryptContext(schemes=["bcrypt"], deprecated="auto")


def conn(with_db=True):
    return pymysql.connect(host="127.0.0.1", user="root", password="123456",
                           database=DB if with_db else None, charset="utf8mb4",
                           autocommit=True)


def run_sql(c, text):
    with c.cursor() as cur:
        for stmt in [s.strip() for s in text.split(";") if s.strip()]:
            cur.execute(stmt)


def main():
    with conn(False) as c, c.cursor() as cur:
        cur.execute(f"CREATE DATABASE IF NOT EXISTS `{DB}` DEFAULT CHARACTER SET utf8mb4")
    print("[ok] database customer_enable")

    with conn() as c:
        run_sql(c, (ROOT / "db" / "01_schema.sql").read_text(encoding="utf-8"))
        print("[ok] 16 tables")

        with c.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM users")
            if cur.fetchone()[0] == 0:
                cur.executemany("INSERT INTO departments(id,name) VALUES (%s,%s)",
                                [(1, "华南一部"), (2, "华南二部")])
                cur.executemany("INSERT INTO roles(code,name) VALUES (%s,%s)",
                                [("admin", "超级管理员"), ("manager", "部门经理"), ("sales", "销售专员")])
                users = [
                    ("admin", "Admin@123", "系统管理员", "admin", None),
                    ("manager01", "Manager01@123", "李经理", "manager", 1),
                    ("manager02", "Manager02@123", "王经理", "manager", 2),
                    ("sales01", "Sales01@123", "张三", "sales", 1),
                    ("sales02", "Sales02@123", "李四", "sales", 1),
                ]
                for u, p, n, r, d in users:
                    cur.execute("INSERT INTO users(username,password_hash,real_name,role_code,department_id) VALUES (%s,%s,%s,%s,%s)",
                                (u, pwd.hash(p), n, r, d))
                print("[ok] 5 accounts")

                cur.executemany("INSERT INTO tags(name) VALUES (%s)",
                                [("高价值",), ("活跃",), ("待激活",), ("流失预警",), ("新客户",)])
                inds = ["制造业", "零售", "教育", "医疗", "物流"]
                srcs = ["官网", "转介绍", "展会", "电话"]
                # 数据范围演示：sales01 12 条（一部）/ sales02 6 条（二部）/ manager01 自己 2 条
                rows = []
                for i in range(20):
                    if i < 12: oid, dept = 4, 1
                    elif i < 18: oid, dept = 5, 2
                    else: oid, dept = 2, 1
                    rows.append((f"客户{i+1:02d}", f"公司{i+1:02d}", f"1380000{i:04d}",
                                 inds[i % 5], srcs[i % 4], ["A", "B", "C"][i % 3], oid, dept))
                cur.executemany("INSERT INTO customers(name,company,phone,industry,source,level,owner_id,department_id) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)", rows)
                print("[ok] 20 customers")

                cur.execute("SELECT id, owner_id FROM customers")
                cust = cur.fetchall()
                fus = []
                for cid, owner in cust:
                    for k in range(2):
                        fus.append((cid, owner, f"第{k+1}次回访：客户关注价格与交付周期", "2026-12-05"))
                cur.executemany("INSERT INTO follow_ups(customer_id,user_id,content,next_follow_at) VALUES (%s,%s,%s,%s)", fus)
                print(f"[ok] {len(fus)} follow-ups")

                stages = ["初次接触", "需求确认", "方案报价", "合同签订", "成交"]
                opps = []
                for i in range(12):
                    cid, owner = cust[i]
                    opps.append((cid, f"{cust[i][0]}商机", stages[i % 5], 50000 + i * 10000, owner))
                cur.executemany("INSERT INTO opportunities(customer_id,title,stage,amount,owner_id) VALUES (%s,%s,%s,%s,%s)", opps)
                print("[ok] 12 opportunities")

                cur.executemany("INSERT INTO products(name,price,stock,category) VALUES (%s,%s,%s,%s)", [
                    ("标准版授权", 9800, 1000, "软件"), ("专业版授权", 29800, 500, "软件"),
                    ("实施服务包", 15000, 100, "服务"), ("年度运维", 12000, 300, "服务"),
                    ("培训课程", 5000, 200, "培训"), ("定制开发", 50000, 50, "服务")])
                orders = []
                for i in range(10):
                    cid, owner = cust[i]
                    orders.append((f"SO2026120{i+1:02d}", cid, owner, 9800 * (i % 3 + 1), "待付款" if i % 4 == 0 else "已付款"))
                cur.executemany("INSERT INTO orders(order_no,customer_id,user_id,total_amount,status) VALUES (%s,%s,%s,%s,%s)", orders)
                print("[ok] 10 orders")
            else:
                print("[skip] seed already present")

    # verify
    with conn() as c, c.cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM information_schema.tables WHERE table_schema=%s", (DB,))
        print(f"[verify] tables={cur.fetchone()[0]}")
        for t in ("users", "customers", "follow_ups", "opportunities", "orders"):
            cur.execute(f"SELECT COUNT(*) FROM {t}")
            print(f"[verify] {t}={cur.fetchone()[0]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())