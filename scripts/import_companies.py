"""批量导入真实企业（公开工商信息）

CSV 表头（逗号分隔，UTF-8）：
企业名称,统一社会信用代码,法定代表人,行业,省,市,规模,成立年份,注册资本万元,员工数,主营,认证,地址,标签(分号分隔)

说明：
- 只导入公开可查字段；**不导入电话/微信**（属企业隐私，需授权）
- 同名企业默认跳过；可用 --update 覆盖更新
"""
from __future__ import annotations

import argparse
import csv
import pathlib
import sys

import pymysql

DB = "customer_enable"
COLS = ["企业名称", "统一社会信用代码", "法定代表人", "行业", "省", "市", "规模",
        "成立年份", "注册资本万元", "员工数", "主营", "认证", "地址", "标签"]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("csv_path")
    ap.add_argument("--update", action="store_true")
    args = ap.parse_args()

    path = pathlib.Path(args.csv_path)
    if not path.exists():
        print("CSV 不存在:", path)
        return 1

    conn = pymysql.connect(host="127.0.0.1", user="root", password="123456",
                           database=DB, charset="utf8mb4", autocommit=True)
    added = updated = skipped = 0
    with conn, conn.cursor() as cur, path.open(encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            name = (row.get("企业名称") or "").strip()
            if not name:
                continue
            cur.execute("SELECT id FROM companies WHERE name=%s", (name,))
            hit = cur.fetchone()
            vals = {
                "credit_code": row.get("统一社会信用代码") or None,
                "legal_person": row.get("法定代表人") or None,
                "industry": row.get("行业") or None,
                "province": row.get("省") or None,
                "city": row.get("市") or None,
                "scale": row.get("规模") or "未标注",
                "founded_year": int(row["成立年份"]) if (row.get("成立年份") or "").isdigit() else None,
                "reg_capital": float(row["注册资本万元"]) if (row.get("注册资本万元") or "").replace(".", "").isdigit() else None,
                "employees": int(row["员工数"]) if (row.get("员工数") or "").isdigit() else None,
                "main_products": row.get("主营") or None,
                "certifications": row.get("认证") or None,
                "address": row.get("地址") or None,
                "data_source": "公开信息(导入)",
            }
            if hit:
                if args.update:
                    sets = ", ".join(f"{k}=%s" for k in vals)
                    cur.execute(f"UPDATE companies SET {sets} WHERE id=%s", (*vals.values(), hit[0]))
                    updated += 1
                else:
                    skipped += 1
                cid = hit[0]
            else:
                cols = ", ".join(vals)
                ph = ", ".join(["%s"] * len(vals))
                cur.execute(f"INSERT INTO companies (name,{cols}) VALUES (%s,{ph})", (name, *vals.values()))
                cid = cur.lastrowid
                added += 1
            tags = [t.strip() for t in (row.get("标签") or "").split(";") if t.strip()]
            for t in tags:
                cur.execute("INSERT IGNORE INTO company_tags(company_id,tag,kind,weight) "
                            "VALUES (%s,%s,'imported',9)", (cid, t))
    print(f"[done] added={added} updated={updated} skipped={skipped}")
    return 0


if __name__ == "__main__":
    sys.exit(main())