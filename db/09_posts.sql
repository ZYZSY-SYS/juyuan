-- 需求墙 / 广告位（资源整合）
SET NAMES utf8mb4;

CREATE TABLE IF NOT EXISTS posts (
  id INT PRIMARY KEY AUTO_INCREMENT,
  type VARCHAR(10) NOT NULL DEFAULT '需求',
  title VARCHAR(120) NOT NULL,
  content VARCHAR(2000) NULL,
  category VARCHAR(30) NULL,
  region VARCHAR(30) NULL,
  budget VARCHAR(40) NULL,
  company_id INT NULL,
  contact_name VARCHAR(30) NULL,
  contact_phone VARCHAR(30) NULL,
  contact_wechat VARCHAR(50) NULL,
  status VARCHAR(10) NOT NULL DEFAULT '待审核',
  views INT NOT NULL DEFAULT 0,
  contacts INT NOT NULL DEFAULT 0,
  created_by INT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  expire_at DATE NULL,
  KEY idx_post_type (type),
  KEY idx_post_status (status),
  KEY idx_post_cat (category)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS post_views (
  id INT PRIMARY KEY AUTO_INCREMENT,
  post_id INT NOT NULL,
  user_id INT NULL,
  ip VARCHAR(45) NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  KEY idx_pv_post (post_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;