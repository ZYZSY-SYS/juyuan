"""建库 + 建表 + 灌种子数据（步骤 7 填充具体内容）

顺序要点：
1) 先用“服务器级”连接（不指定 database）建库 customer_enable
2) 再连到该库执行 01_schema.sql / 02_seed.sql / 03_verify.sql
"""
from __future__ import annotations

import os
import pathlib
import sys

import pymysql

ROOT = pathlib.Path(__file__).resolve().parents[1]
DB_NAME = "customer_enable"


def server_conn() -> pymysql.connections.Connection:
    return pymysql.connect(host="127.0.0.1", user="root", password=os.getenv("DB_PASSWORD", "123456"),
                           charset="utf8mb4", autocommit=True)


def run_file(conn, path: pathlib.Path) -> None:
    sql = path.read_text(encoding="utf-8")
    with conn.cursor() as cur:
        for stmt in [s.strip() for s in sql.split(";") if s.strip()]:
            cur.execute(stmt)


def main() -> int:
    with server_conn() as conn, conn.cursor() as cur:
        cur.execute(f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}` DEFAULT CHARACTER SET utf8mb4")
    print(f"[ok] database ready: {DB_NAME}")

    conn = pymysql.connect(host="127.0.0.1", user="root", password=os.getenv("DB_PASSWORD", "123456"),
                           database=DB_NAME, charset="utf8mb4", autocommit=True)
    for name in ("01_schema.sql", "02_seed.sql", "03_verify.sql"):
        f = ROOT / "db" / name
        if f.exists():
            run_file(conn, f)
            print(f"[ok] ran {name}")
        else:
            print(f"[skip] {name} not found")
    conn.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())