# -*- coding: utf-8 -*-
"""v4 迁移：项目申报（员工发现客户机会 → 上报管理层 → 批复后立项）"""
from __future__ import annotations

import sys

import pymysql

DB = "customer_enable"

DDL = """CREATE TABLE IF NOT EXISTS `project_proposals` (
  `id` int NOT NULL AUTO_INCREMENT,
  `company_id` int NOT NULL COMMENT '申报人所属服务商',
  `customer_company_id` int NOT NULL COMMENT '客户企业',
  `user_id` int NOT NULL COMMENT '申报人',
  `name` varchar(120) NOT NULL,
  `description` varchar(500) DEFAULT NULL,
  `expected_amount` decimal(12,2) DEFAULT NULL,
  `expected_due_date` date DEFAULT NULL,
  `status` varchar(10) NOT NULL DEFAULT '待审批' COMMENT '待审批/已批准/已驳回/已撤回',
  `project_id` int DEFAULT NULL COMMENT '批准后生成的项目',
  `reviewed_by` int DEFAULT NULL,
  `review_note` varchar(300) DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `reviewed_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_pp_company` (`company_id`),
  KEY `idx_pp_user` (`user_id`),
  KEY `idx_pp_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4"""


def main() -> int:
    c = pymysql.connect(host="127.0.0.1", user="root", password="123456",
                        database=DB, charset="utf8mb4", autocommit=True)
    with c.cursor() as cur:
        cur.execute(DDL)
        print("[ok] project_proposals ready")
    c.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
