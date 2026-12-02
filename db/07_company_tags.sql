-- 企业多标签（一家公司可有多个行业/能力标签）
SET NAMES utf8mb4;
CREATE TABLE IF NOT EXISTS company_tags (
  id INT PRIMARY KEY AUTO_INCREMENT,
  company_id INT NOT NULL,
  tag VARCHAR(30) NOT NULL,
  kind VARCHAR(20) NOT NULL DEFAULT 'industry',
  weight INT NOT NULL DEFAULT 10,
  UNIQUE KEY uk_ct (company_id, tag),
  KEY idx_ct_tag (tag),
  KEY idx_ct_company (company_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS search_synonyms (
  id INT PRIMARY KEY AUTO_INCREMENT,
  word VARCHAR(30) NOT NULL,
  synonym VARCHAR(30) NOT NULL,
  UNIQUE KEY uk_syn (word, synonym),
  KEY idx_syn_word (word)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;