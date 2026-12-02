-- 对接 / 业务 / 财务（V2 P2-P3）
SET NAMES utf8mb4;

CREATE TABLE IF NOT EXISTS deals (
  id INT PRIMARY KEY AUTO_INCREMENT,
  deal_no VARCHAR(30) NOT NULL UNIQUE,
  title VARCHAR(120) NOT NULL,
  demand_id INT NULL,
  resource_id INT NULL,
  buyer_company_id INT NOT NULL,
  supplier_company_id INT NOT NULL,
  owner_id INT NULL,
  status VARCHAR(20) NOT NULL DEFAULT '待联系',
  next_action VARCHAR(200) NULL,
  next_at DATE NULL,
  amount DECIMAL(12,2) NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  KEY idx_deal_buyer (buyer_company_id),
  KEY idx_deal_supplier (supplier_company_id),
  KEY idx_deal_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS deal_events (
  id INT PRIMARY KEY AUTO_INCREMENT,
  deal_id INT NOT NULL,
  from_status VARCHAR(20) NULL,
  to_status VARCHAR(20) NOT NULL,
  note VARCHAR(300) NULL,
  operator_id INT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  KEY idx_dev_deal (deal_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS contracts (
  id INT PRIMARY KEY AUTO_INCREMENT,
  contract_no VARCHAR(30) NOT NULL UNIQUE,
  deal_id INT NULL,
  title VARCHAR(120) NOT NULL,
  amount DECIMAL(12,2) NOT NULL,
  status VARCHAR(20) NOT NULL DEFAULT '草稿',
  signed_at DATE NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  KEY idx_ct_deal (deal_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS receivables (
  id INT PRIMARY KEY AUTO_INCREMENT,
  contract_id INT NOT NULL,
  amount_due DECIMAL(12,2) NOT NULL,
  amount_paid DECIMAL(12,2) NOT NULL DEFAULT 0,
  due_date DATE NULL,
  status VARCHAR(20) NOT NULL DEFAULT '未收',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  KEY idx_rcv_contract (contract_id),
  KEY idx_rcv_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS payments_in (
  id INT PRIMARY KEY AUTO_INCREMENT,
  receivable_id INT NOT NULL,
  amount DECIMAL(12,2) NOT NULL,
  paid_at DATE NULL,
  note VARCHAR(200) NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  KEY idx_pay_rcv (receivable_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;