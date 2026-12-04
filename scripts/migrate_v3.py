# -*- coding: utf-8 -*-
"""v3 迁移：项目申请（员工主动申请加入项目，管理层审批）

幂等：可重复执行。
"""
from __future__ import annotations

import sys

import pymysql

DB = "customer_enable"

DDL = """CREATE TABLE IF NOT EXISTS `project_applications` (
  `id` int NOT NULL AUTO_INCREMENT,
  `project_id` int NOT NULL,
  `user_id` int NOT NULL,
  `reason` varchar(300) DEFAULT NULL,
  `status` varchar(10) NOT NULL DEFAULT '待审批' COMMENT '待审批/已通过/已拒绝',
  `reviewed_by` int DEFAULT NULL,
  `review_note` varchar(200) DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `reviewed_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_pa` (`project_id`,`user_id`),
  KEY `idx_pa_user` (`user_id`),
  KEY `idx_pa_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4"""


def main() -> int:
    c = pymysql.connect(host="127.0.0.1", user="root", password="123456",
                        database=DB, charset="utf8mb4", autocommit=True)
    with c.cursor() as cur:
        cur.execute(DDL)
        print("[ok] project_applications ready")
    c.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
