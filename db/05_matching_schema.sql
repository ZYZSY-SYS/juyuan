-- 撮合平台核心表（C 方案）
SET NAMES utf8mb4;

CREATE TABLE IF NOT EXISTS companies (
  id INT PRIMARY KEY AUTO_INCREMENT,
  name VARCHAR(100) NOT NULL,
  short_name VARCHAR(50) NULL,
  industry VARCHAR(50) NULL,
  province VARCHAR(30) NULL,
  city VARCHAR(30) NULL,
  scale VARCHAR(20) NULL,
  contact_name VARCHAR(30) NULL,
  contact_phone VARCHAR(20) NULL,
  owner_id INT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  KEY idx_comp_ind (industry),
  KEY idx_comp_prov (province)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS resources (
  id INT PRIMARY KEY AUTO_INCREMENT,
  company_id INT NOT NULL,
  category VARCHAR(30) NOT NULL,
  title VARCHAR(100) NOT NULL,
  description VARCHAR(500) NULL,
  capacity VARCHAR(60) NULL,
  monthly_qty INT NULL,
  unit VARCHAR(10) NULL,
  region VARCHAR(30) NULL,
  valid_until DATE NULL,
  status VARCHAR(20) NOT NULL DEFAULT '在供',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  KEY idx_res_cat (category),
  KEY idx_res_comp (company_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS demands (
  id INT PRIMARY KEY AUTO_INCREMENT,
  company_id INT NOT NULL,
  category VARCHAR(30) NOT NULL,
  title VARCHAR(100) NOT NULL,
  description VARCHAR(500) NULL,
  monthly_qty INT NULL,
  unit VARCHAR(10) NULL,
  budget VARCHAR(40) NULL,
  region VARCHAR(30) NULL,
  deadline DATE NULL,
  status VARCHAR(20) NOT NULL DEFAULT '待匹配',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  KEY idx_dem_cat (category),
  KEY idx_dem_comp (company_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS matches (
  id INT PRIMARY KEY AUTO_INCREMENT,
  demand_id INT NOT NULL,
  resource_id INT NOT NULL,
  score DECIMAL(5,2) NOT NULL,
  reason VARCHAR(500) NULL,
  breakdown VARCHAR(500) NULL,
  degraded TINYINT NOT NULL DEFAULT 0,
  status VARCHAR(20) NOT NULL DEFAULT '待确认',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY uk_match (demand_id, resource_id),
  KEY idx_match_dem (demand_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS match_logs (
  id INT PRIMARY KEY AUTO_INCREMENT,
  demand_id INT NOT NULL,
  matched INT NOT NULL DEFAULT 0,
  duration_ms INT NULL,
  degraded TINYINT NOT NULL DEFAULT 0,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;