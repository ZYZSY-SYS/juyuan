# -*- coding: utf-8 -*-
"""v2 迁移：双视角（顾客/工作者）所需的表与字段。

幂等：可重复执行。只加不删，不动已有数据。
用法：.venv\\Scripts\\python.exe scripts\\migrate_v2.py
"""
from __future__ import annotations

import pathlib
import sys

import pymysql

ROOT = pathlib.Path(__file__).resolve().parents[1]
DB = "customer_enable"

DDL_TABLES = [
    """CREATE TABLE IF NOT EXISTS `projects` (
      `id` int NOT NULL AUTO_INCREMENT,
      `company_id` int NOT NULL COMMENT '服务商企业',
      `customer_company_id` int NOT NULL COMMENT '客户企业',
      `contract_id` int DEFAULT NULL,
      `name` varchar(120) NOT NULL,
      `stage` varchar(20) NOT NULL DEFAULT '需求确认',
      `status` varchar(10) NOT NULL DEFAULT '进行中',
      `owner_id` int DEFAULT NULL,
      `start_date` date DEFAULT NULL,
      `due_date` date DEFAULT NULL,
      `progress` int NOT NULL DEFAULT '0',
      `health` varchar(6) NOT NULL DEFAULT '正常',
      `description` varchar(500) DEFAULT NULL,
      `created_by` int DEFAULT NULL,
      `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
      `updated_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
      PRIMARY KEY (`id`),
      KEY `idx_proj_co` (`company_id`),
      KEY `idx_proj_cust` (`customer_company_id`),
      KEY `idx_proj_owner` (`owner_id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""",
    """CREATE TABLE IF NOT EXISTS `project_members` (
      `id` int NOT NULL AUTO_INCREMENT,
      `project_id` int NOT NULL,
      `user_id` int NOT NULL,
      `role` varchar(20) NOT NULL DEFAULT '成员',
      `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
      PRIMARY KEY (`id`),
      UNIQUE KEY `uk_pm` (`project_id`,`user_id`),
      KEY `idx_pm_user` (`user_id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""",
    """CREATE TABLE IF NOT EXISTS `tasks` (
      `id` int NOT NULL AUTO_INCREMENT,
      `project_id` int NOT NULL,
      `title` varchar(120) NOT NULL,
      `description` varchar(500) DEFAULT NULL,
      `assignee_id` int DEFAULT NULL,
      `creator_id` int DEFAULT NULL,
      `status` varchar(10) NOT NULL DEFAULT '待开始',
      `priority` varchar(4) NOT NULL DEFAULT '中',
      `due_date` date DEFAULT NULL,
      `progress` int NOT NULL DEFAULT '0',
      `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
      `done_at` datetime DEFAULT NULL,
      PRIMARY KEY (`id`),
      KEY `idx_task_proj` (`project_id`),
      KEY `idx_task_assignee` (`assignee_id`),
      KEY `idx_task_status` (`status`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""",
    """CREATE TABLE IF NOT EXISTS `reports` (
      `id` int NOT NULL AUTO_INCREMENT,
      `user_id` int NOT NULL,
      `project_id` int DEFAULT NULL,
      `type` varchar(10) NOT NULL DEFAULT '日报',
      `content` varchar(1000) NOT NULL,
      `progress` int DEFAULT NULL,
      `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
      `reviewed_by` int DEFAULT NULL,
      `review_note` varchar(300) DEFAULT NULL,
      `reviewed_at` datetime DEFAULT NULL,
      PRIMARY KEY (`id`),
      KEY `idx_rep_user` (`user_id`),
      KEY `idx_rep_proj` (`project_id`),
      KEY `idx_rep_type` (`type`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""",
    """CREATE TABLE IF NOT EXISTS `company_followups` (
      `id` int NOT NULL AUTO_INCREMENT,
      `company_id` int NOT NULL COMMENT '客户企业',
      `user_id` int NOT NULL,
      `type` varchar(10) NOT NULL DEFAULT '电话',
      `content` varchar(500) NOT NULL,
      `next_at` date DEFAULT NULL,
      `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
      PRIMARY KEY (`id`),
      KEY `idx_cfu_co` (`company_id`),
      KEY `idx_cfu_user` (`user_id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""",
    """CREATE TABLE IF NOT EXISTS `conversations` (
      `id` int NOT NULL AUTO_INCREMENT,
      `type` varchar(10) NOT NULL DEFAULT 'customer' COMMENT 'customer/internal',
      `title` varchar(80) NOT NULL,
      `deal_id` int DEFAULT NULL,
      `project_id` int DEFAULT NULL,
      `customer_company_id` int DEFAULT NULL,
      `provider_company_id` int DEFAULT NULL,
      `created_by` int DEFAULT NULL,
      `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
      `updated_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
      PRIMARY KEY (`id`),
      KEY `idx_conv_deal` (`deal_id`),
      KEY `idx_conv_proj` (`project_id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""",
    """CREATE TABLE IF NOT EXISTS `conversation_members` (
      `id` int NOT NULL AUTO_INCREMENT,
      `conversation_id` int NOT NULL,
      `user_id` int NOT NULL,
      `last_read_at` datetime DEFAULT NULL,
      `joined_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
      PRIMARY KEY (`id`),
      UNIQUE KEY `uk_cm` (`conversation_id`,`user_id`),
      KEY `idx_cm_user` (`user_id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""",
]

DDL_COLUMNS = [
    ("users", "account_type", "varchar(10) NOT NULL DEFAULT 'worker' COMMENT 'worker/customer'"),
    ("users", "supervisor_id", "int DEFAULT NULL COMMENT '上级用户 id'"),
    ("users", "dept_name", "varchar(50) DEFAULT NULL"),
    ("users", "ui_prefs", "varchar(500) DEFAULT NULL"),
    ("companies", "company_role_type", "varchar(20) NOT NULL DEFAULT 'provider' COMMENT 'customer/provider/both'"),
    ("companies", "rating", "decimal(3,1) DEFAULT NULL"),
    ("contracts", "customer_company_id", "int DEFAULT NULL"),
    ("contracts", "provider_company_id", "int DEFAULT NULL"),
    ("contracts", "project_id", "int DEFAULT NULL"),
    ("contracts", "owner_id", "int DEFAULT NULL"),
    ("contracts", "parent_id", "int DEFAULT NULL"),
    ("contracts", "contract_type", "varchar(10) NOT NULL DEFAULT '订单' COMMENT '框架/订单'"),
    ("contracts", "due_date", "date DEFAULT NULL"),
    ("contracts", "note", "varchar(500) DEFAULT NULL"),
    ("messages", "conversation_id", "int DEFAULT NULL"),
    ("messages", "msg_type", "varchar(12) NOT NULL DEFAULT 'text'"),
    ("messages", "ref_id", "int DEFAULT NULL"),
]

DDL_INDEXES = [
    ("contracts", "idx_ct_customer", "customer_company_id"),
    ("contracts", "idx_ct_provider", "provider_company_id"),
    ("contracts", "idx_ct_project", "project_id"),
    ("contracts", "idx_ct_due", "due_date"),
    ("messages", "idx_msg_conv", "conversation_id"),
    ("users", "idx_users_super", "supervisor_id"),
]


def col_exists(cur, table: str, col: str) -> bool:
    cur.execute("""SELECT COUNT(*) FROM information_schema.columns
                   WHERE table_schema=%s AND table_name=%s AND column_name=%s""", (DB, table, col))
    return cur.fetchone()[0] > 0


def idx_exists(cur, table: str, idx: str) -> bool:
    cur.execute("""SELECT COUNT(*) FROM information_schema.statistics
                   WHERE table_schema=%s AND table_name=%s AND index_name=%s""", (DB, table, idx))
    return cur.fetchone()[0] > 0


def backfill_deal_conversations(cur) -> int:
    """把旧的按 deal 的会话迁成 conversation，老消息不丢。"""
    cur.execute("SELECT COUNT(*) FROM conversations WHERE deal_id IS NOT NULL")
    if cur.fetchone()[0]:
        return 0
    cur.execute("""SELECT d.id, d.title, d.buyer_company_id, d.supplier_company_id
                   FROM deals d WHERE EXISTS (SELECT 1 FROM messages m WHERE m.deal_id=d.id)""")
    deals = cur.fetchall()
    for deal_id, title, buyer, supplier in deals:
        cur.execute("""INSERT INTO conversations(type,title,deal_id,customer_company_id,provider_company_id,created_by)
                       VALUES ('customer',%s,%s,%s,%s,NULL)""",
                    ((title or '对接会话')[:80], deal_id, buyer, supplier))
        conv = cur.lastrowid
        cur.execute("""INSERT IGNORE INTO conversation_members(conversation_id,user_id)
                       SELECT %s,id FROM users WHERE is_active=1 AND company_id IN (%s,%s)""",
                    (conv, buyer, supplier))
        cur.execute("UPDATE messages SET conversation_id=%s WHERE deal_id=%s AND conversation_id IS NULL",
                    (conv, deal_id))
    return len(deals)


def main() -> int:
    c = pymysql.connect(host="127.0.0.1", user="root", password="123456",
                        database=DB, charset="utf8mb4", autocommit=True)
    added = 0
    with c.cursor() as cur:
        for ddl in DDL_TABLES:
            cur.execute(ddl)
        for table, col, ddl in DDL_COLUMNS:
            if not col_exists(cur, table, col):
                cur.execute(f"ALTER TABLE `{table}` ADD COLUMN `{col}` {ddl}")
                added += 1
                print(f"[add] {table}.{col}")
        for table, idx, cols in DDL_INDEXES:
            if not idx_exists(cur, table, idx):
                cur.execute(f"ALTER TABLE `{table}` ADD INDEX `{idx}` ({cols})")
                print(f"[add] index {table}.{idx}")
        n = backfill_deal_conversations(cur)
        if n:
            print(f"[backfill] {n} conversations from deals")
    print(f"[ok] columns added={added}")
    c.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
