-- MySQL dump 10.13  Distrib 8.0.25, for Win64 (x86_64)
--
-- Host: 127.0.0.1    Database: customer_enable
-- ------------------------------------------------------
-- Server version	8.0.25

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Current Database: `customer_enable`
--

CREATE DATABASE /*!32312 IF NOT EXISTS*/ `customer_enable` /*!40100 DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci */ /*!80016 DEFAULT ENCRYPTION='N' */;

USE `customer_enable`;

--
-- Table structure for table `ai_call_log`
--

DROP TABLE IF EXISTS `ai_call_log`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ai_call_log` (
  `id` int NOT NULL AUTO_INCREMENT,
  `scene` varchar(30) NOT NULL,
  `customer_id` int DEFAULT NULL,
  `provider` varchar(30) DEFAULT NULL,
  `duration_ms` int DEFAULT NULL,
  `degraded` tinyint NOT NULL DEFAULT '0',
  `error_code` varchar(50) DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ai_call_log`
--

/*!40000 ALTER TABLE `ai_call_log` DISABLE KEYS */;
INSERT INTO `ai_call_log` VALUES (1,'company_profile',1,'rule-engine',0,1,NULL,'2026-12-02 10:26:39'),(2,'company_profile',2,'rule-engine',0,1,NULL,'2026-12-02 10:27:48'),(3,'company_profile',2,'deepseek',0,0,NULL,'2026-12-02 10:48:37'),(4,'company_profile',2,'deepseek',0,0,NULL,'2026-12-02 10:50:02');
/*!40000 ALTER TABLE `ai_call_log` ENABLE KEYS */;

--
-- Table structure for table `ai_customer_profile`
--

DROP TABLE IF EXISTS `ai_customer_profile`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ai_customer_profile` (
  `id` int NOT NULL AUTO_INCREMENT,
  `customer_id` int NOT NULL,
  `tags` varchar(200) DEFAULT NULL,
  `level` varchar(20) DEFAULT NULL,
  `summary` varchar(500) DEFAULT NULL,
  `confidence` decimal(4,2) DEFAULT NULL,
  `degraded` tinyint NOT NULL DEFAULT '0',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_aip_cust` (`customer_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ai_customer_profile`
--

/*!40000 ALTER TABLE `ai_customer_profile` DISABLE KEYS */;
/*!40000 ALTER TABLE `ai_customer_profile` ENABLE KEYS */;

--
-- Table structure for table `audit_logs`
--

DROP TABLE IF EXISTS `audit_logs`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `audit_logs` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int DEFAULT NULL,
  `action` varchar(50) NOT NULL,
  `detail` varchar(300) DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=59 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `audit_logs`
--

/*!40000 ALTER TABLE `audit_logs` DISABLE KEYS */;
INSERT INTO `audit_logs` VALUES (1,1,'finance.pay','receivable#3 +100000.0 -> 部分','2026-12-02 10:47:52'),(2,4,'post.create','post#13 求购充电宝外壳，月需 5 万套，可小批试产','2026-12-02 10:53:57'),(3,1,'post.status','post#13 -> 已发布','2026-12-02 10:53:57'),(4,1,'post.contact','post#1 -> deal#5','2026-12-02 10:54:11'),(5,6,'account.register','company#771 佛山市南海区精诚五金制品厂','2026-12-02 10:58:12'),(6,6,'post.create','post#14 佛山五金冲压厂接小单，3 天出样','2026-12-02 10:58:12'),(7,6,'post.patch','post#14 [\'status\']','2026-12-02 10:58:35'),(8,7,'company.claim','company#772 深圳市联创至盈电子有限公司','2026-12-02 11:08:24'),(9,7,'member.add','uid#8 王小虎 perms=[\'view\', \'publish\']','2026-12-02 11:17:56'),(10,7,'company.update','company#772 [\'main_products\', \'certifications\', \'export_markets\', \'moq_qty\', \'lead_days\', \'monthly_capacity\', \'oem_support\', \'sample_support\', \'payment_terms\', \'price_note\', \'contact_name\', \'contact_phone\', \'contact_position\', \'contact_wechat\', \'email\', \'patent_count\', \'export_license\']','2026-12-02 11:30:15'),(11,8,'profile.password','changed','2026-12-02 11:32:15'),(12,8,'profile.password','changed','2026-12-02 11:32:15'),(13,8,'profile.update','uid#8 [\'real_name\', \'email\']','2026-12-02 11:32:33'),(14,1,'company.import','added=0 updated=1 skipped=0','2026-12-02 11:34:24'),(15,1,'company.import','added=0 updated=1 skipped=0','2026-12-02 11:34:47'),(16,1,'profile.update','uid#1 [\'real_name\']','2026-12-02 11:36:36'),(17,1,'deal.status','deal#4 待联系 -> 待联系','2026-12-02 11:38:54'),(18,1,'deal.status','deal#4 待联系 -> 沟通中','2026-12-02 11:38:55'),(19,1,'quote.submit','quote#1 demand#9 2.8','2026-12-02 11:41:22'),(20,6,'quote.submit','quote#2 demand#9 2.2','2026-12-02 11:41:22'),(21,1,'quote.submit','quote#1 demand#9 2.8','2026-12-02 11:41:44'),(22,6,'quote.submit','quote#2 demand#9 2.2','2026-12-02 11:41:44'),(23,7,'quote.select','quote#1 -> deal#7 contract#4','2026-12-02 11:42:10'),(24,7,'delivery.create','contract#4 B01 qty=500','2026-12-02 11:42:10'),(25,7,'delivery.create','contract#4 B02 qty=300','2026-12-02 11:42:10'),(26,7,'delivery.sign','delivery#1 +300 -> 部分签收','2026-12-02 11:42:10'),(27,1,'post.contact','post#11 -> deal#8','2026-12-02 17:29:50'),(28,1,'post.contact','post#11 -> deal#9','2026-12-02 17:29:58'),(29,1,'post.contact','post#13 -> deal#10','2026-12-02 17:32:44'),(30,1,'chat.send','deal#10 msg#1','2026-12-02 17:32:59'),(31,1,'chat.send','deal#7 msg#2','2026-12-02 17:33:05'),(32,7,'chat.send','deal#7 msg#3','2026-12-02 17:33:05'),(33,1,'chat.send','deal#7 msg#4','2026-12-02 17:33:54'),(34,1,'deal.create','deal#11 对接：福建南平南孚电池有限公司 → 深圳市倍思科技有限公司','2026-12-02 17:34:21'),(35,1,'post.contact','post#8 -> deal#12','2026-12-02 17:36:00'),(36,1,'post.contact','post#8 -> deal#13','2026-12-02 17:36:01'),(37,1,'post.contact','post#8 -> deal#14','2026-12-02 17:36:01'),(38,1,'deal.create','deal#15 对接：福建南平南孚电池有限公司 → 深圳市联创至盈电子有限公司','2026-12-02 17:43:01'),(39,1,'chat.send','deal#14 msg#5','2026-12-02 17:43:05'),(40,1,'chat.send','deal#14 msg#6','2026-12-02 17:43:14'),(41,1,'chat.send','deal#7 msg#7','2026-12-02 17:43:20'),(42,1,'chat.send','deal#7 msg#8','2026-12-02 17:43:25'),(43,1,'chat.send','deal#7 msg#9','2026-12-02 17:43:43'),(44,1,'deal.create','deal#16 对接：福建南平南孚电池有限公司 → 深圳市联创至盈电子有限公司','2026-12-02 17:43:46'),(45,1,'post.contact','post#13 -> deal#17','2026-12-02 17:46:36'),(46,1,'post.contact','post#13 -> deal#18','2026-12-02 17:46:52'),(47,1,'post.contact','post#13 -> deal#19','2026-12-02 17:47:00'),(48,1,'post.bulk','bulk 2 posts, status=已发布','2026-12-02 17:56:08'),(49,1,'post.import','import 3 posts','2026-12-02 17:56:08'),(50,1,'feedback','feedback#1','2026-12-02 17:59:45'),(51,7,'security.send_code','method=phone','2026-12-02 18:16:55'),(52,7,'security.change_pwd','password changed after verification','2026-12-02 18:16:55'),(53,7,'security.send_code','method=phone','2026-12-02 18:16:56'),(54,7,'security.change_pwd','password changed after verification','2026-12-02 18:16:56'),(55,7,'security.send_code','method=phone','2026-12-02 18:17:38'),(56,1,'chat.send','deal#19 msg#10','2026-12-03 15:28:39'),(57,9,'chat.create','conv#8 测试内部群·验收','2026-12-03 16:38:39'),(58,11,'contract.confirm','contract#7 confirmed','2026-12-03 16:39:02');
/*!40000 ALTER TABLE `audit_logs` ENABLE KEYS */;

--
-- Table structure for table `breakdown_items`
--

DROP TABLE IF EXISTS `breakdown_items`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `breakdown_items` (
  `id` int NOT NULL AUTO_INCREMENT,
  `breakdown_id` int NOT NULL,
  `seq` int NOT NULL,
  `link` varchar(50) NOT NULL,
  `item_name` varchar(80) NOT NULL,
  `spec` varchar(200) DEFAULT NULL,
  `required_tags` varchar(100) DEFAULT NULL,
  `matched` int NOT NULL DEFAULT '0',
  `candidate_ids` varchar(200) DEFAULT NULL,
  `note` varchar(200) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_bi_bd` (`breakdown_id`)
) ENGINE=InnoDB AUTO_INCREMENT=84 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `breakdown_items`
--

/*!40000 ALTER TABLE `breakdown_items` DISABLE KEYS */;
INSERT INTO `breakdown_items` VALUES (1,1,1,'电芯','电芯','聚合物/圆柱电芯，10000mAh 规格','电芯,电池',1,'1,2,3',''),(2,1,2,'电池PACK厂','电池PACK厂','电芯组装 + BMS 保护板','电池,储能',1,'1,2,3',''),(3,1,3,'代工厂/ODM','代工厂/ODM','整机组装、老化测试、出货','代工,消费电子,制造',1,'167,2,4',''),(4,1,4,'外壳结构件','外壳结构件','ABS/PC 外壳、注塑模具','制造,工业,装备',1,'186,187,188',''),(5,1,5,'PCBA 主板','PCBA 主板','主控芯片、升压电路、贴片','消费电子,硬件,制造',1,'4,5,6',''),(6,1,6,'接口与线材','接口与线材','USB-C / Lightning 接口、数据线','消费电子,硬件',1,'4,5,6',''),(7,1,7,'认证检测','认证检测','3C、CE、FCC、UN38.3 空运鉴定','认证',0,'','库内暂无匹配供应商'),(8,1,8,'包装印刷','包装印刷','彩盒、说明书、条形码','制造,包装',1,'186,187,188',''),(9,1,9,'跨境物流','跨境物流','头程海运/空运 + 海外仓','物流,跨境,仓储',1,'9,10,129',''),(10,1,10,'电商渠道','电商渠道','天猫/京东/亚马逊店铺运营','电商,零售,跨境',1,'19,23,38',''),(11,2,1,'电芯','电芯','聚合物/圆柱电芯，10000mAh 规格','电芯,电池',1,'1,2,3',''),(12,2,2,'电池PACK厂','电池PACK厂','电芯组装 + BMS 保护板','电池,储能',1,'1,2,3',''),(13,2,3,'代工厂/ODM','代工厂/ODM','整机组装、老化测试、出货','代工,消费电子',1,'167,2,4',''),(14,2,4,'外壳结构件','外壳结构件','ABS/PC 外壳、注塑模具','消费电子,硬件',1,'4,5,6',''),(15,2,5,'PCBA 主板','PCBA 主板','主控芯片、升压电路、贴片','消费电子,硬件',1,'4,5,6',''),(16,2,6,'接口与线材','接口与线材','USB-C / Lightning 接口、数据线','消费电子,硬件',1,'4,5,6',''),(17,2,7,'认证检测','认证检测','3C、CE、FCC、UN38.3 空运鉴定','认证',0,'','库内暂无匹配供应商'),(18,2,8,'包装印刷','包装印刷','彩盒、说明书、条形码','包装',0,'','库内暂无匹配供应商'),(19,2,9,'跨境物流','跨境物流','头程海运/空运 + 海外仓','物流,跨境,仓储',1,'9,10,129',''),(20,2,10,'电商渠道','电商渠道','天猫/京东/亚马逊店铺运营','电商,零售,跨境',1,'63,19,23',''),(21,3,1,'原材料','原材料','按产品品类确定主要原料','',0,'','库内暂无匹配供应商'),(22,3,2,'代工厂','代工厂','整机/部件代工生产','代工,制造',1,'167,186,187',''),(23,3,3,'包装','包装','彩盒与说明书','制造,包装',1,'186,187,188',''),(24,3,4,'物流','物流','干线运输与仓储','物流,供应链',1,'9,10,129',''),(25,3,5,'销售渠道','销售渠道','线上/线下渠道','电商,零售',1,'19,23,38',''),(26,4,1,'电芯','电芯','聚合物/圆柱电芯，10000mAh 规格','电芯,电池',1,'1,2,3',''),(27,4,2,'电池PACK厂','电池PACK厂','电芯组装 + BMS 保护板','电池,储能',1,'1,2,3',''),(28,4,3,'代工厂/ODM','代工厂/ODM','整机组装、老化测试、出货','代工,消费电子',1,'167,2,4',''),(29,4,4,'外壳结构件','外壳结构件','ABS/PC 外壳、注塑模具','消费电子,硬件',1,'4,5,6',''),(30,4,5,'PCBA 主板','PCBA 主板','主控芯片、升压电路、贴片','消费电子,硬件',1,'4,5,6',''),(31,4,6,'接口与线材','接口与线材','USB-C / Lightning 接口、数据线','消费电子,硬件',1,'4,5,6',''),(32,4,7,'认证检测','认证检测','3C、CE、FCC、UN38.3 空运鉴定','认证',0,'','库内暂无匹配供应商'),(33,4,8,'包装印刷','包装印刷','彩盒、说明书、条形码','包装',0,'','库内暂无匹配供应商'),(34,4,9,'跨境物流','跨境物流','头程海运/空运 + 海外仓','物流,跨境,仓储',1,'9,10,129',''),(35,4,10,'电商渠道','电商渠道','天猫/京东/亚马逊店铺运营','电商,零售,跨境',1,'63,19,23',''),(36,5,1,'电芯采购','锂聚合物电芯','5000-10000mAh，3.7V，高能量密度，支持1C以上放电，通过UN38.3、IEC62133、CE认证','电池,电芯,材料',1,'125,7,1',''),(37,5,2,'无线充电模组采购','Qi2/MagSafe磁吸无线充电模组','支持15W磁吸无线充电，兼容Qi2协议，含磁铁阵列与对齐结构，FOD异物检测','电池,材料,消费电子',1,'7,125,2',''),(38,5,3,'外壳与磁吸结构件采购','磁吸对位外壳及N52磁铁组件','PC/ABS或铝合金外壳，内置N52钕磁铁环形阵列，吸力≥8N，支持手机磁吸对位','材料,消费电子',1,'7,8,125',''),(39,5,4,'PCBA与快充方案采购','主板PCBA及PD快充协议芯片','支持USB-C PD 20W/22.5W输出，双向快充，含电量显示与过温过流保护','消费电子,电池',1,'2,128,1',''),(40,5,5,'整机代工组装','磁吸无线充电宝整机组装代工','OEM/ODM，月产能≥5万台，具备老化测试、跌落测试与出货全检能力，符合ISO9001','代工,制造,消费电子',1,'167,2,4',''),(41,5,6,'认证与合规服务','跨境市场认证办理','CE、FCC、RoHS、UN38.3、MSDS、空运鉴定报告，适配欧美日市场准入','跨境,电商,消费电子',1,'63,2,4',''),(42,5,7,'包装与说明书制作','跨境零售包装及多语言说明书','彩盒+FSC环保材料，含英/德/法/日多语言说明书，符合亚马逊FBA包装要求','材料,跨境,电商',1,'63,7,8',''),(43,5,8,'跨境物流与仓储','头程物流及海外仓备货','含电池产品空运/海运合规运输，FBA头程+海外仓一件代发，投保货运险','物流,跨境,电商',1,'19,63,130',''),(44,6,1,'电芯采购','采购高能量密度锂聚合物电芯','容量5000-10000mAh，支持PD快充，循环寿命≥500次，通过UN38.3、IEC62133认证','电芯,锂电',1,'1,2,3',''),(45,6,2,'磁吸模组采购','采购MagSafe兼容磁吸环与无线充电线圈模组','支持Qi2/MagSafe标准，15W无线输出，磁吸力≥800g，含隔磁片','消费电子,硬件',1,'4,5,6',''),(46,6,3,'外壳与结构件生产','生产磁吸充电宝外壳及内部结构件','PC+ABS阻燃材料，UL94 V-0，CNC/注塑工艺，适配跨境外观设计','材料,制造',1,'7,8,125',''),(47,6,4,'PCBA与组装','SMT贴片及整机组装、老化测试','支持无线+有线双输出，过充过放过温保护，100%老化测试，良率≥98%','制造,自动化',1,'186,187,188',''),(48,6,5,'认证合规','办理跨境市场准入认证','CE、FCC、RoHS、UN38.3、MSDS、PSE（日本）等，含空运鉴定报告','跨境,外贸',1,'63,64,65',''),(49,6,6,'跨境物流与仓储','头程运输与海外仓备货','带电产品空运/海运合规包装，海外仓（美/欧）一件代发，含电池标签','物流,跨境',1,'9,10,19',''),(50,6,7,'电商渠道运营','亚马逊/独立站/TikTok Shop上架与广告投放','Listing本地化、A+页面、评论管理、站内外广告，目标ROI可控','电商,出海',1,'63,64,65',''),(51,6,8,'售后与质保服务','建立跨境售后与质保体系','12个月质保，退换货海外处理，多语言客服，客诉响应≤24小时','零售,品牌',1,'38,39,40',''),(52,7,1,'采购','电芯采购','高能量密度锂聚合物电芯，容量5000-10000mAh，支持PD快充，通过UN38.3、IEC62133、CE、UL认证','锂电,电芯',1,'1,2,3',''),(53,7,2,'采购','无线充电模组采购','Qi2/MagSafe兼容磁吸无线充电模组，支持15W，符合WPC认证','消费电子,硬件',1,'4,5,6',''),(54,7,3,'采购','外壳与磁吸结构件采购','铝合金/PC+ABS外壳，N52钕磁铁磁吸环，满足RoHS/REACH','材料,3C',1,'7,8,125',''),(55,7,4,'生产','PCBA贴片与组装','PCBA SMT贴片、无线充电控制板与电池保护板组装，产线符合ISO9001','PCBA,组装',1,'167,168,169',''),(56,7,5,'生产','整机组装与老化测试','磁吸充电宝整机组装、充放电老化测试、跌落及温升测试，良率≥98%','制造,自动化',1,'186,187,188',''),(57,7,6,'服务','跨境认证与合规','FCC、CE、RoHS、UN38.3、MSDS、空运/海运鉴定报告，适配欧美日市场','跨境,报关',1,'86,141,142',''),(58,7,7,'服务','跨境物流与仓储','头程海运/空运含电池专线，海外仓备货，FBA入仓与尾程派送','跨境,物流',1,'9,10,19',''),(59,7,8,'服务','品牌与电商运营','亚马逊/独立站店铺运营、Listing本地化、售后与退换货服务','出海,电商',1,'63,64,65',''),(60,8,1,'采购','传感器与微动开关采购','高精度光学传感器、欧姆龙级微动开关，符合ROHS标准','供应链,消费电子',1,'2,4,5',''),(61,8,2,'采购','PCBA与芯片采购','无线2.4G/蓝牙双模芯片、主控MCU，PCBA贴片良率≥99%','PCBA,硬件',1,'167,168,169',''),(62,8,3,'生产','外壳注塑与组装','ABS/PC外壳模具开发、自动化组装线，月产能10万只','制造,自动化',1,'186,187,188',''),(63,8,4,'生产','成品测试与质检','按键寿命≥500万次、DPI精度测试、老化测试','制造,消费电子',1,'2,4,5',''),(64,8,5,'服务','跨境物流与仓储','头程海运/空运、海外仓备货、FBA入仓配送','物流,仓储',1,'9,10,129',''),(65,8,6,'服务','报关与合规认证','CE/FCC/RoHS认证、出口报关单证、原产地证办理','报关,外贸',1,'86,141,142',''),(66,8,7,'服务','跨境电商平台运营','Amazon/Shopee/TikTok Shop店铺运营、Listing优化、广告投放','电商,跨境',1,'63,64,65',''),(67,8,8,'服务','售后与品牌建设','海外退换货处理、品牌商标注册、独立站搭建','品牌,出海',1,'63,64,65',''),(68,9,1,'采购','机芯采购','石英/机械机芯，日误差±15秒内，支持批量供货','供应链,硬件',1,'4,5,6',''),(69,9,2,'采购','表壳与表带材料采购','316L不锈钢/钛合金，表面拉丝或抛光处理，环保表带材质','材料,供应链',1,'7,8,125',''),(70,9,3,'采购','显示屏与触控模组采购','1.2-1.4英寸AMOLED，分辨率≥390×390，支持触控','消费电子,硬件',1,'4,5,6',''),(71,9,4,'生产','PCBA贴片与主板组装','SMT贴片，含主控芯片、蓝牙模块、传感器焊接与测试','PCBA,制造',1,'167,168,169',''),(72,9,5,'生产','整机装配与防水测试','5ATM防水等级，组装后进行气密性与功能全检','组装,制造',1,'167,168,173',''),(73,9,6,'生产','软件与固件烧录','烧录固件、蓝牙配对、App联调及出厂参数校准','软件,智能硬件',1,'4,5,6',''),(74,9,7,'服务','包装与仓储物流','彩盒包装，防静电防潮，入仓分拣并支持电商发货','仓储,物流',1,'9,10,129',''),(75,9,8,'服务','售后维修与品牌运营','质保一年，提供换电池、表带更换及线上线下零售渠道支持','零售,品牌',1,'38,39,40',''),(76,10,1,'采购','键盘轴体采购','机械轴/静电容轴，按手感与寿命分档','供应链,消费电子',1,'2,4,5',''),(77,10,2,'采购','键帽与外壳材料采购','PBT/ABS键帽、铝合金/塑料外壳','材料,供应链',1,'7,8,125',''),(78,10,3,'采购','PCB与主控芯片采购','支持有线/蓝牙/2.4G多模，低功耗主控','PCBA,硬件',1,'167,168,169',''),(79,10,4,'生产','PCBA贴片与焊接','SMT贴片、轴座焊接、固件烧录','PCBA,制造',1,'167,168,169',''),(80,10,5,'生产','整机组装与测试','轴体安装、键帽装配、功能与老化测试','组装,制造',1,'167,168,173',''),(81,10,6,'服务','售后维修与质保','按键失灵/轴体更换/固件升级服务','消费电子',1,'2,4,5',''),(82,10,7,'服务','电商销售与物流配送','线上店铺运营、仓储发货、跨境出口报关','电商,物流',1,'19,130,195',''),(83,10,8,'服务','固件与驱动软件支持','键位自定义、宏设置、OTA升级','软件,数字化',1,'13,14,15','');
/*!40000 ALTER TABLE `breakdown_items` ENABLE KEYS */;

--
-- Table structure for table `breakdowns`
--

DROP TABLE IF EXISTS `breakdowns`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `breakdowns` (
  `id` int NOT NULL AUTO_INCREMENT,
  `input_text` varchar(200) NOT NULL,
  `product` varchar(50) DEFAULT NULL,
  `item_count` int NOT NULL DEFAULT '0',
  `matched_count` int NOT NULL DEFAULT '0',
  `degraded` tinyint NOT NULL DEFAULT '0',
  `provider` varchar(30) DEFAULT NULL,
  `created_by` int DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `breakdowns`
--

/*!40000 ALTER TABLE `breakdowns` DISABLE KEYS */;
INSERT INTO `breakdowns` VALUES (1,'我要做一款充电宝，月产 10 万台','充电宝',10,9,1,'rule-engine',1,'2026-12-02 10:36:06'),(2,'我要做一款充电宝，月产 10 万台','充电宝',10,8,1,'rule-engine',1,'2026-12-02 10:36:50'),(3,'我需要定制汽车轮毂','通用',5,4,1,'rule-engine',1,'2026-12-02 10:40:54'),(4,'我要做一款充电宝','充电宝',10,8,1,'rule-engine',1,'2026-12-02 10:47:44'),(5,'我要做一款带无线充电的磁吸充电宝，主打跨境市场','充电宝',8,8,0,'deepseek',1,'2026-12-02 10:48:41'),(6,'我要做一款带无线充电的磁吸充电宝，主打跨境市场','充电宝',8,8,0,'deepseek',1,'2026-12-02 10:49:11'),(7,'我要做一款带无线充电的磁吸充电宝，主打跨境市场','充电宝',8,8,0,'deepseek',1,'2026-12-02 10:50:01'),(8,'鼠标 跨境','通用',8,8,0,'deepseek',1,'2026-12-02 11:03:34'),(9,'手表','通用',8,8,0,'deepseek',1,'2026-12-02 17:42:26'),(10,'键盘','通用',8,8,0,'deepseek',1,'2026-12-03 15:29:40');
/*!40000 ALTER TABLE `breakdowns` ENABLE KEYS */;

--
-- Table structure for table `companies`
--

DROP TABLE IF EXISTS `companies`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `companies` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(100) NOT NULL,
  `short_name` varchar(50) DEFAULT NULL,
  `industry` varchar(50) DEFAULT NULL,
  `province` varchar(30) DEFAULT NULL,
  `city` varchar(30) DEFAULT NULL,
  `scale` varchar(20) DEFAULT NULL,
  `contact_name` varchar(30) DEFAULT NULL,
  `contact_phone` varchar(20) DEFAULT NULL,
  `owner_id` int DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `pinyin` varchar(120) DEFAULT NULL,
  `pinyin_abbr` varchar(40) DEFAULT NULL,
  `founded_year` smallint DEFAULT NULL,
  `reg_capital` decimal(10,2) DEFAULT NULL,
  `employees` smallint DEFAULT NULL,
  `main_products` varchar(200) DEFAULT NULL,
  `certifications` varchar(200) DEFAULT NULL,
  `export_markets` varchar(100) DEFAULT NULL,
  `data_source` varchar(20) DEFAULT '公开信息',
  `credit_code` varchar(30) DEFAULT NULL,
  `legal_person` varchar(40) DEFAULT NULL,
  `address` varchar(200) DEFAULT NULL,
  `business_scope` varchar(500) DEFAULT NULL,
  `company_type` varchar(50) DEFAULT NULL,
  `source_url` varchar(300) DEFAULT NULL,
  `source_name` varchar(30) DEFAULT NULL,
  `moq_qty` int DEFAULT NULL COMMENT '最小起订量',
  `lead_days` int DEFAULT NULL COMMENT '交期(天)',
  `monthly_capacity` varchar(60) DEFAULT NULL COMMENT '月产能描述',
  `oem_support` tinyint NOT NULL DEFAULT '0' COMMENT '可代工',
  `sample_support` tinyint NOT NULL DEFAULT '0' COMMENT '可打样',
  `payment_terms` varchar(50) DEFAULT NULL COMMENT '账期',
  `price_note` varchar(100) DEFAULT NULL COMMENT '价格区间',
  `contact_position` varchar(30) DEFAULT NULL COMMENT '职位',
  `contact_wechat` varchar(50) DEFAULT NULL COMMENT '微信',
  `email` varchar(100) DEFAULT NULL COMMENT '邮箱',
  `patent_count` int DEFAULT NULL COMMENT '专利数',
  `export_license` tinyint NOT NULL DEFAULT '0' COMMENT '有出口资质',
  `company_role_type` varchar(20) NOT NULL DEFAULT 'provider' COMMENT 'customer/provider/both',
  `rating` decimal(3,1) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_comp_ind` (`industry`),
  KEY `idx_comp_prov` (`province`)
) ENGINE=InnoDB AUTO_INCREMENT=773 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `companies`
--

/*!40000 ALTER TABLE `companies` DISABLE KEYS */;
INSERT INTO `companies` VALUES (1,'福建南平南孚电池有限公司','南孚','电池储能','福建','南平','未标注',NULL,NULL,NULL,'2026-12-02 09:45:17','fujiannanpingnanfudianchiyouxiangongsi','fjnpnfdcyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'customer',NULL),(2,'欣旺达电子股份有限公司','欣旺达','电池储能','广东','深圳','未标注',NULL,NULL,NULL,'2026-12-02 09:45:17','xinwangdadianzigufenyouxiangongsi','xwddzgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(3,'东莞新能源科技有限公司','ATL','电池储能','广东','东莞','未标注',NULL,NULL,NULL,'2026-12-02 09:45:17','dongguanxinnengyuankejiyouxiangongsi','dgxnykjyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(4,'深圳市倍思科技有限公司','倍思','消费电子','广东','深圳','未标注',NULL,NULL,NULL,'2026-12-02 09:45:17','shenzhenshibeisikejiyouxiangongsi','szsbskjyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'customer',NULL),(5,'安克创新科技股份有限公司','Anker','消费电子','湖南','长沙','未标注',NULL,NULL,NULL,'2026-12-02 09:45:17','ankechuangxinkejigufenyouxiangongsi','akcxkjgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(6,'绿联科技股份有限公司','绿联','消费电子','广东','深圳','未标注',NULL,NULL,NULL,'2026-12-02 09:45:17','lvliankejigufenyouxiangongsi','llkjgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(7,'浙江华友钴业股份有限公司','华友钴业','材料化工','浙江','嘉兴','未标注',NULL,NULL,NULL,'2026-12-02 09:45:17','zhejianghuayouguyegufenyouxiangongsi','zjhygygfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(8,'厦门钨业股份有限公司','厦门钨业','材料化工','福建','厦门','未标注',NULL,NULL,NULL,'2026-12-02 09:45:17','xiamenwuyegufenyouxiangongsi','xmwygfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(9,'顺丰供应链有限公司','顺丰','物流供应链','广东','深圳','未标注',NULL,NULL,NULL,'2026-12-02 09:45:17','shunfenggongyinglianyouxiangongsi','sfgylyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(10,'宁波舟山港股份有限公司','宁波港','物流供应链','浙江','宁波','未标注',NULL,NULL,NULL,'2026-12-02 09:45:17','ningbozhoushanganggufenyouxiangongsi','nbzsggfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(11,'广州鹏辉能源科技股份有限公司','鹏辉能源','电池储能','广东','广州','未标注',NULL,NULL,NULL,'2026-12-02 09:45:17','guangzhoupenghuinengyuankejigufenyouxiangongsi','gzphnykjgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(12,'深圳市德赛电池科技股份有限公司','德赛电池','电池储能','广东','深圳','未标注',NULL,NULL,NULL,'2026-12-02 09:45:17','shenzhenshidesaidianchikejigufenyouxiangongsi','szsdsdckjgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(13,'华为技术有限公司','华为技术有限公司','科技互联网','广东','深圳','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','huaweijishuyouxiangongsi','hwjsyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(14,'腾讯科技（深圳）有限公司','腾讯科技（深圳）有限公司','科技互联网','广东','深圳','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','tengxunkeji（shenzhen）youxiangongsi','txkj（sz）yxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(15,'阿里巴巴（中国）有限公司','阿里巴巴（中国）有限公司','科技互联网','浙江','杭州','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','alibaba（zhongguo）youxiangongsi','albb（zg）yxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(16,'北京百度网讯科技有限公司','北京百度网讯科技有限公司','科技互联网','北京','北京','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','beijingbaiduwangxunkejiyouxiangongsi','bjbdwxkjyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(17,'北京字节跳动科技有限公司','北京字节跳动科技有限公司','科技互联网','北京','北京','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','beijingzijietiaodongkejiyouxiangongsi','bjzjtdkjyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(18,'小米科技有限责任公司','小米科技有限责任公司','科技互联网','北京','北京','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','xiaomikejiyouxianzerengongsi','xmkjyxzrgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(19,'京东集团','京东集团','科技互联网','北京','北京','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','jingdongjituan','jdjt',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(20,'美团','美团','科技互联网','北京','北京','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','meituan','mt',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(21,'网易（杭州）网络有限公司','网易（杭州）网络有限公司','科技互联网','浙江','杭州','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','wangyi（hangzhou）wangluoyouxiangongsi','wy（hz）wlyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(22,'北京快手科技有限公司','北京快手科技有限公司','科技互联网','北京','北京','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','beijingkuaishoukejiyouxiangongsi','bjkskjyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(23,'上海寻梦信息技术有限公司（拼多多）','上海寻梦信息技术有限公司','科技互联网','上海','上海','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','shanghaixunmengxinxijishuyouxiangongsi（pinduoduo）','shxmxxjsyxgs（pdd）',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(24,'携程旅行网','携程旅行网','科技互联网','上海','上海','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','xiechenglvxingwang','xclxw',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(25,'上海哔哩哔哩科技有限公司','上海哔哩哔哩科技有限公司','科技互联网','上海','上海','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','shanghaibilibilikejiyouxiangongsi','shblblkjyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(26,'三六零安全科技股份有限公司','三六零安全科技股份有限公','科技互联网','北京','北京','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','sanliulinganquankejigufenyouxiangongsi','sllaqkjgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(27,'科大讯飞股份有限公司','科大讯飞股份有限公司','科技互联网','安徽','合肥','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','kedaxunfeigufenyouxiangongsi','kdxfgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(28,'商汤科技','商汤科技','科技互联网','上海','上海','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','shangtangkeji','stkj',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(29,'北京旷视科技有限公司','北京旷视科技有限公司','科技互联网','北京','北京','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','beijingkuangshikejiyouxiangongsi','bjkskjyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(30,'中科寒武纪科技股份有限公司','中科寒武纪科技股份有限公','科技互联网','北京','北京','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','zhongkehanwujikejigufenyouxiangongsi','zkhwjkjgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(31,'杭州海康威视数字技术股份有限公司','杭州海康威视数字技术股份','科技互联网','浙江','杭州','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','hangzhouhaikangweishishuzijishugufenyouxiangongsi','hzhkwsszjsgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(32,'浙江大华技术股份有限公司','浙江大华技术股份有限公司','科技互联网','浙江','杭州','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','zhejiangdahuajishugufenyouxiangongsi','zjdhjsgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(33,'用友网络科技股份有限公司','用友网络科技股份有限公司','科技互联网','北京','北京','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','yongyouwangluokejigufenyouxiangongsi','yywlkjgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(34,'金蝶国际软件集团','金蝶国际软件集团','科技互联网','广东','深圳','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','jindieguojiruanjianjituan','jdgjrjjt',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(35,'浪潮电子信息产业股份有限公司','浪潮电子信息产业股份有限','科技互联网','山东','济南','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','langchaodianzixinxichanyegufenyouxiangongsi','lcdzxxcygfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(36,'中兴通讯股份有限公司','中兴通讯股份有限公司','科技互联网','广东','深圳','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','zhongxingtongxungufenyouxiangongsi','zxtxgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(37,'新华三技术有限公司','新华三技术有限公司','科技互联网','浙江','杭州','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','xinhuasanjishuyouxiangongsi','xhsjsyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(38,'唯品会（中国）有限公司','唯品会（中国）有限公司','电商零售','广东','广州','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','weipinhui（zhongguo）youxiangongsi','wph（zg）yxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(39,'苏宁易购集团股份有限公司','苏宁易购集团股份有限公司','电商零售','江苏','南京','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','suningyigoujituangufenyouxiangongsi','snygjtgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(40,'国美零售控股有限公司','国美零售控股有限公司','电商零售','北京','北京','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','guomeilingshoukongguyouxiangongsi','gmlskgyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(41,'行吟信息科技（上海）有限公司（小红书）','行吟信息科技（上海）有限','电商零售','上海','上海','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','xingyinxinxikeji（shanghai）youxiangongsi（xiaohongshu）','xyxxkj（sh）yxgs（xhs）',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(42,'上海识装信息科技有限公司（得物）','上海识装信息科技有限公司','电商零售','上海','上海','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','shanghaishizhuangxinxikejiyouxiangongsi（dewu）','shszxxkjyxgs（dw）',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(43,'叮咚买菜','叮咚买菜','电商零售','上海','上海','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','dingdongmaicai','ddmc',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(44,'每日优鲜','每日优鲜','电商零售','北京','北京','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','meiriyouxian','mryx',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(45,'盒马（中国）有限公司','盒马（中国）有限公司','电商零售','上海','上海','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','hema（zhongguo）youxiangongsi','hm（zg）yxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(46,'永辉超市股份有限公司','永辉超市股份有限公司','电商零售','福建','福州','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','yonghuichaoshigufenyouxiangongsi','yhcsgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(47,'大润发','大润发','电商零售','上海','上海','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','darunfa','drf',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(48,'沃尔玛（中国）投资有限公司','沃尔玛（中国）投资有限公','电商零售','广东','深圳','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','woerma（zhongguo）touziyouxiangongsi','wem（zg）tzyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(49,'孩子王儿童用品股份有限公司','孩子王儿童用品股份有限公','电商零售','江苏','南京','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','haiziwangertongyongpingufenyouxiangongsi','hzwetypgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(50,'三只松鼠股份有限公司','三只松鼠股份有限公司','电商零售','安徽','芜湖','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','sanzhisongshugufenyouxiangongsi','szssgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(51,'良品铺子股份有限公司','良品铺子股份有限公司','电商零售','湖北','武汉','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','liangpinpuzigufenyouxiangongsi','lppzgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(52,'杭州郝姆斯食品有限公司（百草味）','杭州郝姆斯食品有限公司（','电商零售','浙江','杭州','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','hangzhouhaomusishipinyouxiangongsi（baicaowei）','hzhmsspyxgs（bcw）',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(53,'认养一头牛控股集团股份有限公司','认养一头牛控股集团股份有','电商零售','浙江','杭州','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','renyangyitouniukonggujituangufenyouxiangongsi','ryytnkgjtgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(54,'广州逸仙电子商务有限公司（完美日记）','广州逸仙电子商务有限公司','电商零售','广东','广州','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','guangzhouyixiandianzishangwuyouxiangongsi（wanmeiriji）','gzyxdzswyxgs（wmrj）',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(55,'浙江宜格企业管理集团有限公司（花西子）','浙江宜格企业管理集团有限','电商零售','浙江','杭州','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','zhejiangyigeqiyeguanlijituanyouxiangongsi（huaxizi）','zjygqygljtyxgs（hxz）',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(56,'北京泡泡玛特文化创意有限公司','北京泡泡玛特文化创意有限','电商零售','北京','北京','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','beijingpaopaomatewenhuachuangyiyouxiangongsi','bjppmtwhcyyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(57,'名创优品（广州）有限责任公司','名创优品（广州）有限责任','电商零售','广东','广州','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','mingchuangyoupin（guangzhou）youxianzerengongsi','mcyp（gz）yxzrgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(58,'安踏体育用品有限公司','安踏体育用品有限公司','电商零售','福建','泉州','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','antatiyuyongpinyouxiangongsi','attyypyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(59,'李宁（中国）体育用品有限公司','李宁（中国）体育用品有限','电商零售','北京','北京','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','lining（zhongguo）tiyuyongpinyouxiangongsi','ln（zg）tyypyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(60,'波司登羽绒服装有限公司','波司登羽绒服装有限公司','电商零售','江苏','常熟','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','bosidengyurongfuzhuangyouxiangongsi','bsdyrfzyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(61,'海澜之家集团股份有限公司','海澜之家集团股份有限公司','电商零售','江苏','江阴','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','hailanzhijiajituangufenyouxiangongsi','hlzjjtgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(62,'周大福珠宝集团','周大福珠宝集团','电商零售','广东','深圳','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','zhoudafuzhubaojituan','zdfzbjt',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(63,'SHEIN（希音）','SHEIN（希音）','外贸跨境','广东','广州','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','SHEIN（xiyin）','SHEIN（xy）',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(64,'傲基科技股份有限公司','傲基科技股份有限公司','外贸跨境','广东','深圳','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','aojikejigufenyouxiangongsi','ajkjgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(65,'深圳市通拓科技有限公司','深圳市通拓科技有限公司','外贸跨境','广东','深圳','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','shenzhenshitongtuokejiyouxiangongsi','szsttkjyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(66,'深圳市有棵树科技股份有限公司','深圳市有棵树科技股份有限','外贸跨境','广东','深圳','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','shenzhenshiyoukeshukejigufenyouxiangongsi','szsykskjgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(67,'赛维时代科技股份有限公司','赛维时代科技股份有限公司','外贸跨境','广东','深圳','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','saiweishidaikejigufenyouxiangongsi','swsdkjgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(68,'深圳市易佰网络科技有限公司','深圳市易佰网络科技有限公','外贸跨境','广东','深圳','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','shenzhenshiyibaiwangluokejiyouxiangongsi','szsybwlkjyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(69,'杭州巨星科技股份有限公司','杭州巨星科技股份有限公司','外贸跨境','浙江','杭州','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','hangzhoujuxingkejigufenyouxiangongsi','hzjxkjgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(70,'宁波大叶园林设备股份有限公司','宁波大叶园林设备股份有限','外贸跨境','浙江','宁波','未标注',NULL,NULL,NULL,'2026-12-02 09:56:32','ningbodayeyuanlinshebeigufenyouxiangongsi','nbdyylsbgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(71,'永艺家具股份有限公司','永艺家具股份有限公司','外贸跨境','浙江','湖州','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','yongyijiajugufenyouxiangongsi','yyjjgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(72,'恒林家居股份有限公司','恒林家居股份有限公司','外贸跨境','浙江','湖州','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','henglinjiajugufenyouxiangongsi','hljjgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(73,'乐歌人体工学科技股份有限公司','乐歌人体工学科技股份有限','外贸跨境','浙江','宁波','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','yuegerentigongxuekejigufenyouxiangongsi','ygrtgxkjgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(74,'浙江正特股份有限公司','浙江正特股份有限公司','外贸跨境','浙江','台州','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','zhejiangzhengtegufenyouxiangongsi','zjztgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(75,'浙江永强集团股份有限公司','浙江永强集团股份有限公司','外贸跨境','浙江','台州','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','zhejiangyongqiangjituangufenyouxiangongsi','zjyqjtgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(76,'江苏国泰国际集团股份有限公司','江苏国泰国际集团股份有限','外贸跨境','江苏','张家港','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','jiangsuguotaiguojijituangufenyouxiangongsi','jsgtgjjtgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(77,'苏美达股份有限公司','苏美达股份有限公司','外贸跨境','江苏','南京','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','sumeidagufenyouxiangongsi','smdgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(78,'厦门国贸集团股份有限公司','厦门国贸集团股份有限公司','外贸跨境','福建','厦门','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','xiamenguomaojituangufenyouxiangongsi','xmgmjtgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(79,'厦门象屿股份有限公司','厦门象屿股份有限公司','外贸跨境','福建','厦门','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','xiamenxiangyugufenyouxiangongsi','xmxygfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(80,'厦门建发股份有限公司','厦门建发股份有限公司','外贸跨境','福建','厦门','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','xiamenjianfagufenyouxiangongsi','xmjfgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(81,'物产中大集团股份有限公司','物产中大集团股份有限公司','外贸跨境','浙江','杭州','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','wuchanzhongdajituangufenyouxiangongsi','wczdjtgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(82,'中成进出口股份有限公司','中成进出口股份有限公司','外贸跨境','北京','北京','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','zhongchengjinchukougufenyouxiangongsi','zcjckgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(83,'中工国际工程股份有限公司','中工国际工程股份有限公司','外贸跨境','北京','北京','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','zhonggongguojigongchenggufenyouxiangongsi','zggjgcgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(84,'北方国际合作股份有限公司','北方国际合作股份有限公司','外贸跨境','北京','北京','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','beifangguojihezuogufenyouxiangongsi','bfgjhzgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(85,'深圳市飞马国际供应链股份有限公司','深圳市飞马国际供应链股份','外贸跨境','广东','深圳','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','shenzhenshifeimaguojigongyingliangufenyouxiangongsi','szsfmgjgylgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(86,'东方嘉盛供应链股份有限公司','东方嘉盛供应链股份有限公','外贸跨境','广东','深圳','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','dongfangjiashenggongyingliangufenyouxiangongsi','dfjsgylgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(87,'比亚迪股份有限公司','比亚迪股份有限公司','汽车新能源','广东','深圳','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','biyadigufenyouxiangongsi','bydgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(88,'上海蔚来汽车有限公司','上海蔚来汽车有限公司','汽车新能源','上海','上海','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','shanghaiweilaiqicheyouxiangongsi','shwlqcyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(89,'广州小鹏汽车科技有限公司','广州小鹏汽车科技有限公司','汽车新能源','广东','广州','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','guangzhouxiaopengqichekejiyouxiangongsi','gzxpqckjyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(90,'北京理想汽车有限公司','北京理想汽车有限公司','汽车新能源','北京','北京','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','beijinglixiangqicheyouxiangongsi','bjlxqcyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(91,'浙江吉利控股集团有限公司','浙江吉利控股集团有限公司','汽车新能源','浙江','杭州','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','zhejiangjilikonggujituanyouxiangongsi','zjjlkgjtyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(92,'长城汽车股份有限公司','长城汽车股份有限公司','汽车新能源','河北','保定','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','changchengqichegufenyouxiangongsi','ccqcgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(93,'重庆长安汽车股份有限公司','重庆长安汽车股份有限公司','汽车新能源','重庆','重庆','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','chongqingchanganqichegufenyouxiangongsi','cqcaqcgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(94,'上海汽车集团股份有限公司','上海汽车集团股份有限公司','汽车新能源','上海','上海','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','shanghaiqichejituangufenyouxiangongsi','shqcjtgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(95,'广州汽车集团股份有限公司','广州汽车集团股份有限公司','汽车新能源','广东','广州','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','guangzhouqichejituangufenyouxiangongsi','gzqcjtgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(96,'奇瑞汽车股份有限公司','奇瑞汽车股份有限公司','汽车新能源','安徽','芜湖','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','qiruiqichegufenyouxiangongsi','qrqcgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(97,'安徽江淮汽车集团股份有限公司','安徽江淮汽车集团股份有限','汽车新能源','安徽','合肥','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','anhuijianghuaiqichejituangufenyouxiangongsi','ahjhqcjtgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(98,'中国第一汽车集团有限公司','中国第一汽车集团有限公司','汽车新能源','吉林','长春','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','zhongguodiyiqichejituanyouxiangongsi','zgdyqcjtyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(99,'东风汽车集团有限公司','东风汽车集团有限公司','汽车新能源','湖北','武汉','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','dongfengqichejituanyouxiangongsi','dfqcjtyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(100,'北京汽车集团有限公司','北京汽车集团有限公司','汽车新能源','北京','北京','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','beijingqichejituanyouxiangongsi','bjqcjtyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(101,'赛力斯集团股份有限公司','赛力斯集团股份有限公司','汽车新能源','重庆','重庆','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','sailisijituangufenyouxiangongsi','slsjtgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(102,'浙江零跑科技股份有限公司','浙江零跑科技股份有限公司','汽车新能源','浙江','杭州','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','zhejianglingpaokejigufenyouxiangongsi','zjlpkjgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(103,'浙江合众新能源汽车有限公司（哪吒）','浙江合众新能源汽车有限公','汽车新能源','浙江','嘉兴','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','zhejianghezhongxinnengyuanqicheyouxiangongsi（nezha）','zjhzxnyqcyxgs（nz）',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(104,'岚图汽车科技有限公司','岚图汽车科技有限公司','汽车新能源','湖北','武汉','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','lantuqichekejiyouxiangongsi','ltqckjyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(105,'极氪智能科技','极氪智能科技','汽车新能源','浙江','宁波','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','jikezhinengkeji','jkznkj',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(106,'阿维塔科技（重庆）有限公司','阿维塔科技（重庆）有限公','汽车新能源','重庆','重庆','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','aweitakeji（chongqing）youxiangongsi','awtkj（cq）yxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(107,'上汽通用五菱汽车股份有限公司','上汽通用五菱汽车股份有限','汽车新能源','广西','柳州','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','shangqitongyongwulingqichegufenyouxiangongsi','sqtywlqcgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(108,'宇通客车股份有限公司','宇通客车股份有限公司','汽车新能源','河南','郑州','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','yutongkechegufenyouxiangongsi','ytkcgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(109,'北汽福田汽车股份有限公司','北汽福田汽车股份有限公司','汽车新能源','北京','北京','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','beiqifutianqichegufenyouxiangongsi','bqftqcgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(110,'江铃汽车股份有限公司','江铃汽车股份有限公司','汽车新能源','江西','南昌','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','jianglingqichegufenyouxiangongsi','jlqcgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(111,'陕西汽车控股集团有限公司','陕西汽车控股集团有限公司','汽车新能源','陕西','西安','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','shanxiqichekonggujituanyouxiangongsi','sxqckgjtyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(112,'宁德时代新能源科技股份有限公司','宁德时代新能源科技股份有','电池储能','福建','宁德','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','ningdeshidaixinnengyuankejigufenyouxiangongsi','ndsdxnykjgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(113,'中创新航科技集团股份有限公司','中创新航科技集团股份有限','电池储能','江苏','常州','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','zhongchuangxinhangkejijituangufenyouxiangongsi','zcxhkjjtgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(114,'合肥国轩高科动力能源有限公司','合肥国轩高科动力能源有限','电池储能','安徽','合肥','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','hefeiguoxuangaokedonglinengyuanyouxiangongsi','hfgxgkdlnyyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(115,'惠州亿纬锂能股份有限公司','惠州亿纬锂能股份有限公司','电池储能','广东','惠州','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','huizhouyiweilinenggufenyouxiangongsi','hzywlngfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(116,'蜂巢能源科技股份有限公司','蜂巢能源科技股份有限公司','电池储能','江苏','常州','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','fengchaonengyuankejigufenyouxiangongsi','fcnykjgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(117,'孚能科技（赣州）股份有限公司','孚能科技（赣州）股份有限','电池储能','江西','赣州','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','funengkeji（ganzhou）gufenyouxiangongsi','fnkj（gz）gfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(118,'天津力神电池股份有限公司','天津力神电池股份有限公司','电池储能','天津','天津','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','tianjinlishendianchigufenyouxiangongsi','tjlsdcgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(119,'深圳市比克电池有限公司','深圳市比克电池有限公司','电池储能','广东','深圳','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','shenzhenshibikedianchiyouxiangongsi','szsbkdcyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(120,'浙江南都电源动力股份有限公司','浙江南都电源动力股份有限','电池储能','浙江','杭州','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','zhejiangnandoudianyuandongligufenyouxiangongsi','zjnddydlgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(121,'上海派能能源科技股份有限公司','上海派能能源科技股份有限','电池储能','上海','上海','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','shanghaipainengnengyuankejigufenyouxiangongsi','shpnnykjgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(122,'阳光电源股份有限公司','阳光电源股份有限公司','电池储能','安徽','合肥','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','yangguangdianyuangufenyouxiangongsi','ygdygfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(123,'天合光能股份有限公司','天合光能股份有限公司','电池储能','江苏','常州','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','tianheguangnenggufenyouxiangongsi','thgngfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(124,'晶科能源股份有限公司','晶科能源股份有限公司','电池储能','江西','上饶','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','jingkenengyuangufenyouxiangongsi','jknygfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(125,'隆基绿能科技股份有限公司','隆基绿能科技股份有限公司','电池储能','陕西','西安','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','longjilvnengkejigufenyouxiangongsi','ljlnkjgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(126,'通威股份有限公司','通威股份有限公司','电池储能','四川','成都','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','tongweigufenyouxiangongsi','twgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(127,'阿特斯阳光电力集团','阿特斯阳光电力集团','电池储能','江苏','苏州','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','atesiyangguangdianlijituan','atsygdljt',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(128,'东莞新能源科技有限公司（ATL）','东莞新能源科技有限公司（','电池储能','广东','东莞','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','dongguanxinnengyuankejiyouxiangongsi（ATL）','dgxnykjyxgs（ATL）',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(129,'顺丰控股股份有限公司','顺丰控股股份有限公司','物流供应链','广东','深圳','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','shunfengkonggugufenyouxiangongsi','sfkggfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(130,'京东物流集团','京东物流集团','物流供应链','北京','北京','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','jingdongwuliujituan','jdwljt',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(131,'中通快递股份有限公司','中通快递股份有限公司','物流供应链','上海','上海','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','zhongtongkuaidigufenyouxiangongsi','ztkdgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(132,'圆通速递股份有限公司','圆通速递股份有限公司','物流供应链','上海','上海','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','yuantongsudigufenyouxiangongsi','ytsdgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(133,'韵达控股股份有限公司','韵达控股股份有限公司','物流供应链','上海','上海','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','yundakonggugufenyouxiangongsi','ydkggfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(134,'申通快递股份有限公司','申通快递股份有限公司','物流供应链','上海','上海','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','shentongkuaidigufenyouxiangongsi','stkdgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(135,'德邦物流股份有限公司','德邦物流股份有限公司','物流供应链','上海','上海','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','debangwuliugufenyouxiangongsi','dbwlgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(136,'极兔速递','极兔速递','物流供应链','上海','上海','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','jitusudi','jtsd',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(137,'菜鸟网络科技有限公司','菜鸟网络科技有限公司','物流供应链','浙江','杭州','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','cainiaowangluokejiyouxiangongsi','cnwlkjyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(138,'日日顺供应链科技股份有限公司','日日顺供应链科技股份有限','物流供应链','山东','青岛','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','ririshungongyingliankejigufenyouxiangongsi','rrsgylkjgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(139,'中远海运控股股份有限公司','中远海运控股股份有限公司','物流供应链','上海','上海','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','zhongyuanhaiyunkonggugufenyouxiangongsi','zyhykggfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(140,'招商局能源运输股份有限公司','招商局能源运输股份有限公','物流供应链','广东','深圳','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','zhaoshangjunengyuanyunshugufenyouxiangongsi','zsjnyysgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(141,'中国外运股份有限公司','中国外运股份有限公司','物流供应链','北京','北京','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','zhongguowaiyungufenyouxiangongsi','zgwygfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(142,'华贸物流股份有限公司','华贸物流股份有限公司','物流供应链','上海','上海','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','huamaowuliugufenyouxiangongsi','hmwlgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(143,'密尔克卫化工供应链服务股份有限公司','密尔克卫化工供应链服务股','物流供应链','上海','上海','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','mierkeweihuagonggongyinglianfuwugufenyouxiangongsi','mekwhggylfwgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(144,'嘉里物流联网有限公司','嘉里物流联网有限公司','物流供应链','广东','深圳','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','jialiwuliulianwangyouxiangongsi','jlwllwyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(145,'普洛斯投资（上海）有限公司','普洛斯投资（上海）有限公','物流供应链','上海','上海','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','puluositouzi（shanghai）youxiangongsi','plstz（sh）yxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(146,'万纬物流发展有限公司','万纬物流发展有限公司','物流供应链','上海','上海','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','wanweiwuliufazhanyouxiangongsi','wwwlfzyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(147,'安得智联科技股份有限公司','安得智联科技股份有限公司','物流供应链','广东','佛山','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','andezhiliankejigufenyouxiangongsi','adzlkjgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(148,'南京福佑在线电子商务有限公司','南京福佑在线电子商务有限','物流供应链','江苏','南京','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','nanjingfuyouzaixiandianzishangwuyouxiangongsi','njfyzxdzswyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(149,'江西赣锋锂业股份有限公司','江西赣锋锂业股份有限公司','材料化工','江西','新余','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','jiangxiganfengliyegufenyouxiangongsi','jxgflygfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(150,'天齐锂业股份有限公司','天齐锂业股份有限公司','材料化工','四川','成都','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','tianqiliyegufenyouxiangongsi','tqlygfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(151,'洛阳栾川钼业集团股份有限公司','洛阳栾川钼业集团股份有限','材料化工','河南','洛阳','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','luoyangluanchuanmuyejituangufenyouxiangongsi','lylcmyjtgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(152,'紫金矿业集团股份有限公司','紫金矿业集团股份有限公司','材料化工','福建','龙岩','未标注',NULL,NULL,NULL,'2026-12-02 09:56:33','zijinkuangyejituangufenyouxiangongsi','zjkyjtgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(153,'中国北方稀土（集团）高科技股份有限公司','中国北方稀土（集团）高科','材料化工','内蒙古','包头','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','zhongguobeifangxitu（jituan）gaokejigufenyouxiangongsi','zgbfxt（jt）gkjgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(154,'北京中科三环高技术股份有限公司','北京中科三环高技术股份有','材料化工','北京','北京','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','beijingzhongkesanhuangaojishugufenyouxiangongsi','bjzkshgjsgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(155,'北京当升材料科技股份有限公司','北京当升材料科技股份有限','材料化工','北京','北京','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','beijingdangshengcailiaokejigufenyouxiangongsi','bjdsclkjgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(156,'宁波容百新能源科技股份有限公司','宁波容百新能源科技股份有','材料化工','浙江','宁波','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','ningborongbaixinnengyuankejigufenyouxiangongsi','nbrbxnykjgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(157,'宁波杉杉股份有限公司','宁波杉杉股份有限公司','材料化工','浙江','宁波','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','ningboshanshangufenyouxiangongsi','nbssgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(158,'上海璞泰来新能源科技股份有限公司','上海璞泰来新能源科技股份','材料化工','上海','上海','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','shanghaiputailaixinnengyuankejigufenyouxiangongsi','shptlxnykjgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(159,'云南恩捷新材料股份有限公司','云南恩捷新材料股份有限公','材料化工','云南','玉溪','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','yunnanenjiexincailiaogufenyouxiangongsi','ynejxclgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(160,'深圳市星源材质科技股份有限公司','深圳市星源材质科技股份有','材料化工','广东','深圳','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','shenzhenshixingyuancaizhikejigufenyouxiangongsi','szsxyczkjgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(161,'深圳新宙邦科技股份有限公司','深圳新宙邦科技股份有限公','材料化工','广东','深圳','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','shenzhenxinzhoubangkejigufenyouxiangongsi','szxzbkjgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(162,'广州天赐高新材料股份有限公司','广州天赐高新材料股份有限','材料化工','广东','广州','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','guangzhoutiancigaoxincailiaogufenyouxiangongsi','gztcgxclgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(163,'多氟多新材料股份有限公司','多氟多新材料股份有限公司','材料化工','河南','焦作','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','duofuduoxincailiaogufenyouxiangongsi','dfdxclgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(164,'山东石大胜华化工集团股份有限公司','山东石大胜华化工集团股份','材料化工','山东','东营','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','shandongshidashenghuahuagongjituangufenyouxiangongsi','sdsdshhgjtgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(165,'万华化学集团股份有限公司','万华化学集团股份有限公司','材料化工','山东','烟台','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','wanhuahuaxuejituangufenyouxiangongsi','whhxjtgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(166,'金发科技股份有限公司','金发科技股份有限公司','材料化工','广东','广州','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','jinfakejigufenyouxiangongsi','jfkjgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(167,'立讯精密工业股份有限公司','立讯精密工业股份有限公司','消费电子','广东','东莞','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','lixunjingmigongyegufenyouxiangongsi','lxjmgygfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(168,'歌尔股份有限公司','歌尔股份有限公司','消费电子','山东','潍坊','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','geergufenyouxiangongsi','gegfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(169,'蓝思科技股份有限公司','蓝思科技股份有限公司','消费电子','湖南','长沙','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','lansikejigufenyouxiangongsi','lskjgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(170,'伯恩光学（惠州）有限公司','伯恩光学（惠州）有限公司','消费电子','广东','惠州','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','boenguangxue（huizhou）youxiangongsi','begx（hz）yxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(171,'舜宇光学科技（集团）有限公司','舜宇光学科技（集团）有限','消费电子','浙江','宁波','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','shunyuguangxuekeji（jituan）youxiangongsi','sygxkj（jt）yxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(172,'欧菲光集团股份有限公司','欧菲光集团股份有限公司','消费电子','广东','深圳','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','oufeiguangjituangufenyouxiangongsi','ofgjtgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(173,'领益智造股份有限公司','领益智造股份有限公司','消费电子','广东','江门','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','lingyizhizaogufenyouxiangongsi','lyzzgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(174,'瑞声科技控股有限公司','瑞声科技控股有限公司','消费电子','广东','深圳','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','ruishengkejikongguyouxiangongsi','rskjkgyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(175,'深圳传音控股股份有限公司','深圳传音控股股份有限公司','消费电子','广东','深圳','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','shenzhenchuanyinkonggugufenyouxiangongsi','szcykggfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(176,'深圳市漫步者科技股份有限公司','深圳市漫步者科技股份有限','消费电子','广东','深圳','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','shenzhenshimanbuzhekejigufenyouxiangongsi','szsmbzkjgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(177,'深圳市绿联科技股份有限公司','深圳市绿联科技股份有限公','消费电子','广东','深圳','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','shenzhenshilvliankejigufenyouxiangongsi','szsllkjgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(178,'深圳罗马仕科技有限公司','深圳罗马仕科技有限公司','消费电子','广东','深圳','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','shenzhenluomashikejiyouxiangongsi','szlmskjyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(179,'广东品胜电子股份有限公司','广东品胜电子股份有限公司','消费电子','广东','深圳','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','guangdongpinshengdianzigufenyouxiangongsi','gdpsdzgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(180,'深圳市大疆创新科技有限公司','深圳市大疆创新科技有限公','消费电子','广东','深圳','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','shenzhenshidajiangchuangxinkejiyouxiangongsi','szsdjcxkjyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(181,'影石创新科技股份有限公司','影石创新科技股份有限公司','消费电子','广东','深圳','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','yingshichuangxinkejigufenyouxiangongsi','yscxkjgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(182,'科沃斯机器人股份有限公司','科沃斯机器人股份有限公司','消费电子','江苏','苏州','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','kewosijiqirengufenyouxiangongsi','kwsjqrgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(183,'北京石头世纪科技股份有限公司','北京石头世纪科技股份有限','消费电子','北京','北京','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','beijingshitoushijikejigufenyouxiangongsi','bjstsjkjgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(184,'追觅科技（苏州）有限公司','追觅科技（苏州）有限公司','消费电子','江苏','苏州','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','zhuimikeji（suzhou）youxiangongsi','zmkj（sz）yxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(185,'云鲸智能科技（东莞）有限公司','云鲸智能科技（东莞）有限','消费电子','广东','东莞','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','yunjingzhinengkeji（dongguan）youxiangongsi','yjznkj（dg）yxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(186,'三一重工股份有限公司','三一重工股份有限公司','制造工业','湖南','长沙','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','sanyizhonggonggufenyouxiangongsi','syzggfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(187,'中联重科股份有限公司','中联重科股份有限公司','制造工业','湖南','长沙','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','zhonglianzhongkegufenyouxiangongsi','zlzkgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(188,'徐工集团工程机械股份有限公司','徐工集团工程机械股份有限','制造工业','江苏','徐州','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','xugongjituangongchengjixiegufenyouxiangongsi','xgjtgcjxgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(189,'珠海格力电器股份有限公司','珠海格力电器股份有限公司','制造工业','广东','珠海','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','zhuhaigelidianqigufenyouxiangongsi','zhgldqgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(190,'美的集团股份有限公司','美的集团股份有限公司','制造工业','广东','佛山','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','meidejituangufenyouxiangongsi','mdjtgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(191,'海尔智家股份有限公司','海尔智家股份有限公司','制造工业','山东','青岛','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','haierzhijiagufenyouxiangongsi','hezjgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(192,'海信集团控股股份有限公司','海信集团控股股份有限公司','制造工业','山东','青岛','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','haixinjituankonggugufenyouxiangongsi','hxjtkggfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(193,'TCL科技集团股份有限公司','TCL科技集团股份有限公','制造工业','广东','惠州','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','TCLkejijituangufenyouxiangongsi','TCLkjjtgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(194,'创维集团有限公司','创维集团有限公司','制造工业','广东','深圳','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','chuangweijituanyouxiangongsi','cwjtyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(195,'京东方科技集团股份有限公司','京东方科技集团股份有限公','制造工业','北京','北京','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','jingdongfangkejijituangufenyouxiangongsi','jdfkjjtgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(196,'TCL华星光电技术有限公司','TCL华星光电技术有限公','制造工业','广东','深圳','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','TCLhuaxingguangdianjishuyouxiangongsi','TCLhxgdjsyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(197,'云谷（固安）科技有限公司（维信诺）','云谷（固安）科技有限公司','制造工业','江苏','昆山','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','yungu（guan）kejiyouxiangongsi（weixinnuo）','yg（ga）kjyxgs（wxn）',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(198,'富士康工业互联网股份有限公司','富士康工业互联网股份有限','制造工业','广东','深圳','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','fushikanggongyehulianwanggufenyouxiangongsi','fskgyhlwgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(199,'深圳市汇川技术股份有限公司','深圳市汇川技术股份有限公','制造工业','广东','深圳','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','shenzhenshihuichuanjishugufenyouxiangongsi','szshcjsgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(200,'南京埃斯顿自动化股份有限公司','南京埃斯顿自动化股份有限','制造工业','江苏','南京','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','nanjingaisidunzidonghuagufenyouxiangongsi','njasdzdhgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(201,'沈阳新松机器人自动化股份有限公司','沈阳新松机器人自动化股份','制造工业','辽宁','沈阳','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','shenyangxinsongjiqirenzidonghuagufenyouxiangongsi','syxsjqrzdhgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(202,'大族激光科技产业集团股份有限公司','大族激光科技产业集团股份','制造工业','广东','深圳','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','dazujiguangkejichanyejituangufenyouxiangongsi','dzjgkjcyjtgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(203,'无锡先导智能装备股份有限公司','无锡先导智能装备股份有限','制造工业','江苏','无锡','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','wuxixiandaozhinengzhuangbeigufenyouxiangongsi','wxxdznzbgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(204,'中国中车股份有限公司','中国中车股份有限公司','制造工业','北京','北京','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','zhongguozhongchegufenyouxiangongsi','zgzcgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(205,'潍柴动力股份有限公司','潍柴动力股份有限公司','制造工业','山东','潍坊','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','weichaidongligufenyouxiangongsi','wcdlgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(206,'江苏恒立液压股份有限公司','江苏恒立液压股份有限公司','制造工业','江苏','常州','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','jiangsuhengliyeyagufenyouxiangongsi','jshlyygfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(207,'宁波均胜电子股份有限公司','宁波均胜电子股份有限公司','制造工业','浙江','宁波','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','ningbojunshengdianzigufenyouxiangongsi','nbjsdzgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(208,'福耀玻璃工业集团股份有限公司','福耀玻璃工业集团股份有限','制造工业','福建','福州','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','fuyaoboligongyejituangufenyouxiangongsi','fyblgyjtgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(209,'敏实集团有限公司','敏实集团有限公司','制造工业','浙江','宁波','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','minshijituanyouxiangongsi','msjtyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(210,'宁波拓普集团股份有限公司','宁波拓普集团股份有限公司','制造工业','浙江','宁波','未标注',NULL,NULL,NULL,'2026-12-02 09:56:34','ningbotuopujituangufenyouxiangongsi','nbtpjtgfyxgs',NULL,NULL,NULL,NULL,NULL,NULL,'公开信息',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(771,'佛山市南海区精诚五金制品厂','佛山市南海区精诚五金制品','五金','广东','佛山','未标注','陈志强','13912345678',NULL,'2026-12-02 10:58:12',NULL,NULL,NULL,NULL,NULL,'五金冲压、支架加工',NULL,NULL,'企业自填',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,0,'provider',NULL),(772,'深圳市联创至盈电子有限公司','联创至盈','印制电路板制造','广东','深圳','未标注','罗峰','13600001234',NULL,'2026-12-02 11:04:50',NULL,NULL,2010,100.00,131,'PCB 线路板、SMT 贴片、PCBA 代工','ISO9000','内销、欧美','公开信息(企查查)·企业认领','91440300557167086B','罗峰','深圳市宝安区沙井街道共和社区新和路沙一北方永发科技园7栋',NULL,NULL,'https://www.qcc.com/web/search?key=%E6%B7%B1%E5%9C%B3%E5%B8%82%E8%81%94%E5%88%9B%E8%87%B3%E7%9B%88%E7%94%B5%E5%AD%90%E6%9C%89%E9%99%90%E5%85%AC%E5%8F%B8','企查查',500,12,'30 万片/月',1,1,'预付 30%，余款月结 30 天','0.8-3.5 元/片','总经理','luofeng-pcb','luofeng@lianchuang.example.com',3,1,'provider',NULL);
/*!40000 ALTER TABLE `companies` ENABLE KEYS */;

--
-- Table structure for table `company_favorites`
--

DROP TABLE IF EXISTS `company_favorites`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `company_favorites` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `company_id` int NOT NULL,
  `note` varchar(100) DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_fav` (`user_id`,`company_id`),
  KEY `idx_fav_company` (`company_id`)
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `company_favorites`
--

/*!40000 ALTER TABLE `company_favorites` DISABLE KEYS */;
INSERT INTO `company_favorites` VALUES (7,1,2,NULL,'2026-12-02 11:43:58'),(10,1,5,NULL,'2026-12-02 11:44:07');
/*!40000 ALTER TABLE `company_favorites` ENABLE KEYS */;

--
-- Table structure for table `company_followups`
--

DROP TABLE IF EXISTS `company_followups`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `company_followups` (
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
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `company_followups`
--

/*!40000 ALTER TABLE `company_followups` DISABLE KEYS */;
INSERT INTO `company_followups` VALUES (1,4,9,'电话','确认 65W 项目首件时间，客户要求 12-15 前','2026-12-06','2026-12-03 16:28:29'),(2,4,9,'电话','确认 65W 项目首件时间，客户要求 12-15 前','2026-12-06','2026-12-03 16:28:35'),(3,4,10,'拜访','到客户现场确认打样规格与包装要求',NULL,'2026-12-03 16:28:35');
/*!40000 ALTER TABLE `company_followups` ENABLE KEYS */;

--
-- Table structure for table `company_tags`
--

DROP TABLE IF EXISTS `company_tags`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `company_tags` (
  `id` int NOT NULL AUTO_INCREMENT,
  `company_id` int NOT NULL,
  `tag` varchar(30) NOT NULL,
  `kind` varchar(20) NOT NULL DEFAULT 'industry',
  `weight` int NOT NULL DEFAULT '10',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_ct` (`company_id`,`tag`),
  KEY `idx_ct_tag` (`tag`),
  KEY `idx_ct_company` (`company_id`)
) ENGINE=InnoDB AUTO_INCREMENT=3733 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `company_tags`
--

/*!40000 ALTER TABLE `company_tags` DISABLE KEYS */;
INSERT INTO `company_tags` VALUES (1,1,'电池','industry',10),(2,1,'新能源','industry',10),(3,1,'电芯','industry',10),(4,1,'锂电','industry',10),(5,1,'储能','industry',10),(6,2,'电池','industry',10),(7,2,'新能源','industry',10),(8,2,'电芯','industry',10),(9,2,'消费电子','capability',10),(10,2,'锂电','industry',10),(11,2,'储能','industry',10),(12,3,'电池','industry',10),(13,3,'新能源','industry',10),(14,3,'电芯','industry',10),(15,3,'锂电','industry',10),(16,3,'储能','industry',10),(17,4,'智能硬件','industry',10),(18,4,'消费电子','industry',10),(19,4,'硬件','industry',10),(20,4,'3C','industry',10),(21,5,'智能硬件','industry',10),(22,5,'消费电子','industry',10),(23,5,'硬件','industry',10),(24,5,'3C','industry',10),(25,6,'智能硬件','industry',10),(26,6,'消费电子','industry',10),(27,6,'硬件','industry',10),(28,6,'3C','industry',10),(29,7,'电池','capability',10),(30,7,'正极','industry',10),(31,7,'钴','capability',10),(32,7,'材料','industry',10),(33,7,'前驱体','capability',10),(34,7,'化工','industry',10),(35,7,'锂电','industry',10),(36,8,'正极','industry',10),(37,8,'锂电','industry',10),(38,8,'材料','industry',10),(39,8,'化工','industry',10),(40,9,'运输','industry',10),(41,9,'仓储','industry',10),(42,9,'供应链','industry',10),(43,9,'快递','capability',10),(44,9,'物流','industry',10),(45,10,'供应链','industry',10),(46,10,'运输','industry',10),(47,10,'物流','industry',10),(48,10,'仓储','industry',10),(49,11,'电池','industry',10),(50,11,'新能源','industry',10),(51,11,'电芯','industry',10),(52,11,'锂电','industry',10),(53,11,'储能','industry',10),(54,12,'电池','industry',10),(55,12,'新能源','industry',10),(56,12,'电芯','industry',10),(57,12,'锂电','industry',10),(58,12,'储能','industry',10),(59,13,'芯片','capability',10),(60,13,'数字化','industry',10),(61,13,'软件','industry',10),(62,13,'互联网','industry',10),(63,13,'云','capability',10),(64,13,'科技','industry',10),(65,13,'通信','capability',10),(66,13,'手机','capability',10),(67,14,'数字化','industry',10),(68,14,'社交','capability',10),(69,14,'软件','industry',10),(70,14,'互联网','industry',10),(71,14,'游戏','capability',10),(72,14,'科技','industry',10),(73,15,'数字化','industry',10),(74,15,'电商','capability',10),(75,15,'软件','industry',10),(76,15,'互联网','industry',10),(77,15,'科技','industry',10),(78,15,'云','capability',10),(79,16,'数字化','industry',10),(80,16,'软件','industry',10),(81,16,'科技','industry',10),(82,16,'互联网','industry',10),(83,17,'数字化','industry',10),(84,17,'内容','capability',10),(85,17,'软件','industry',10),(86,17,'互联网','industry',10),(87,17,'科技','industry',10),(88,17,'短视频','capability',10),(89,18,'数字化','industry',10),(90,18,'汽车','capability',10),(91,18,'软件','industry',10),(92,18,'互联网','industry',10),(93,18,'智能家居','capability',10),(94,18,'科技','industry',10),(95,18,'硬件','capability',10),(96,18,'手机','capability',10),(97,19,'数字化','industry',10),(98,19,'科技','industry',10),(99,19,'互联网','industry',10),(100,19,'电商','capability',10),(101,19,'零售','capability',10),(102,19,'软件','industry',10),(103,19,'物流','capability',10),(104,20,'配送','capability',10),(105,20,'数字化','industry',10),(106,20,'科技','industry',10),(107,20,'互联网','industry',10),(108,20,'软件','industry',10),(109,20,'本地生活','capability',10),(110,21,'数字化','industry',10),(111,21,'软件','industry',10),(112,21,'科技','industry',10),(113,21,'互联网','industry',10),(114,22,'数字化','industry',10),(115,22,'软件','industry',10),(116,22,'科技','industry',10),(117,22,'互联网','industry',10),(118,23,'数字化','industry',10),(119,23,'科技','industry',10),(120,23,'互联网','industry',10),(121,23,'电商','capability',10),(122,23,'零售','capability',10),(123,23,'软件','industry',10),(124,24,'数字化','industry',10),(125,24,'软件','industry',10),(126,24,'科技','industry',10),(127,24,'互联网','industry',10),(128,25,'数字化','industry',10),(129,25,'软件','industry',10),(130,25,'科技','industry',10),(131,25,'互联网','industry',10),(132,26,'数字化','industry',10),(133,26,'软件','industry',10),(134,26,'科技','industry',10),(135,26,'互联网','industry',10),(136,27,'数字化','industry',10),(137,27,'软件','industry',10),(138,27,'科技','industry',10),(139,27,'互联网','industry',10),(140,28,'数字化','industry',10),(141,28,'软件','industry',10),(142,28,'科技','industry',10),(143,28,'互联网','industry',10),(144,29,'数字化','industry',10),(145,29,'软件','industry',10),(146,29,'科技','industry',10),(147,29,'互联网','industry',10),(148,30,'数字化','industry',10),(149,30,'软件','industry',10),(150,30,'科技','industry',10),(151,30,'互联网','industry',10),(152,31,'数字化','industry',10),(153,31,'软件','industry',10),(154,31,'科技','industry',10),(155,31,'互联网','industry',10),(156,32,'数字化','industry',10),(157,32,'软件','industry',10),(158,32,'科技','industry',10),(159,32,'互联网','industry',10),(160,33,'数字化','industry',10),(161,33,'软件','industry',10),(162,33,'科技','industry',10),(163,33,'互联网','industry',10),(164,34,'数字化','industry',10),(165,34,'软件','industry',10),(166,34,'科技','industry',10),(167,34,'互联网','industry',10),(168,35,'数字化','industry',10),(169,35,'软件','industry',10),(170,35,'科技','industry',10),(171,35,'互联网','industry',10),(172,36,'数字化','industry',10),(173,36,'软件','industry',10),(174,36,'科技','industry',10),(175,36,'互联网','industry',10),(176,37,'数字化','industry',10),(177,37,'软件','industry',10),(178,37,'科技','industry',10),(179,37,'互联网','industry',10),(180,38,'消费','industry',10),(181,38,'零售','industry',10),(182,38,'品牌','industry',10),(183,38,'电商','industry',10),(184,39,'消费','industry',10),(185,39,'零售','industry',10),(186,39,'品牌','industry',10),(187,39,'电商','industry',10),(188,40,'消费','industry',10),(189,40,'零售','industry',10),(190,40,'品牌','industry',10),(191,40,'电商','industry',10),(192,41,'消费','industry',10),(193,41,'零售','industry',10),(194,41,'品牌','industry',10),(195,41,'电商','industry',10),(196,42,'消费','industry',10),(197,42,'零售','industry',10),(198,42,'品牌','industry',10),(199,42,'电商','industry',10),(200,43,'消费','industry',10),(201,43,'零售','industry',10),(202,43,'品牌','industry',10),(203,43,'电商','industry',10),(204,44,'消费','industry',10),(205,44,'零售','industry',10),(206,44,'品牌','industry',10),(207,44,'电商','industry',10),(208,45,'消费','industry',10),(209,45,'零售','industry',10),(210,45,'品牌','industry',10),(211,45,'电商','industry',10),(212,46,'消费','industry',10),(213,46,'零售','industry',10),(214,46,'品牌','industry',10),(215,46,'电商','industry',10),(216,47,'消费','industry',10),(217,47,'零售','industry',10),(218,47,'品牌','industry',10),(219,47,'电商','industry',10),(220,48,'消费','industry',10),(221,48,'零售','industry',10),(222,48,'品牌','industry',10),(223,48,'电商','industry',10),(224,49,'消费','industry',10),(225,49,'零售','industry',10),(226,49,'品牌','industry',10),(227,49,'电商','industry',10),(228,50,'消费','industry',10),(229,50,'零售','industry',10),(230,50,'品牌','industry',10),(231,50,'电商','industry',10),(232,51,'消费','industry',10),(233,51,'零售','industry',10),(234,51,'品牌','industry',10),(235,51,'电商','industry',10),(236,52,'消费','industry',10),(237,52,'零售','industry',10),(238,52,'品牌','industry',10),(239,52,'电商','industry',10),(240,53,'消费','industry',10),(241,53,'零售','industry',10),(242,53,'品牌','industry',10),(243,53,'电商','industry',10),(244,54,'消费','industry',10),(245,54,'零售','industry',10),(246,54,'品牌','industry',10),(247,54,'电商','industry',10),(248,55,'消费','industry',10),(249,55,'零售','industry',10),(250,55,'品牌','industry',10),(251,55,'电商','industry',10),(252,56,'消费','industry',10),(253,56,'零售','industry',10),(254,56,'品牌','industry',10),(255,56,'电商','industry',10),(256,57,'消费','industry',10),(257,57,'零售','industry',10),(258,57,'品牌','industry',10),(259,57,'电商','industry',10),(260,58,'消费','industry',10),(261,58,'零售','industry',10),(262,58,'品牌','industry',10),(263,58,'电商','industry',10),(264,59,'消费','industry',10),(265,59,'零售','industry',10),(266,59,'品牌','industry',10),(267,59,'电商','industry',10),(268,60,'消费','industry',10),(269,60,'零售','industry',10),(270,60,'品牌','industry',10),(271,60,'电商','industry',10),(272,61,'消费','industry',10),(273,61,'零售','industry',10),(274,61,'品牌','industry',10),(275,61,'电商','industry',10),(276,62,'消费','industry',10),(277,62,'零售','industry',10),(278,62,'品牌','industry',10),(279,62,'电商','industry',10),(280,63,'电商','capability',10),(281,63,'供应链','industry',10),(282,63,'跨境','industry',10),(283,63,'服装','capability',10),(284,63,'外贸','industry',10),(285,63,'出海','industry',10),(286,64,'外贸','industry',10),(287,64,'供应链','industry',10),(288,64,'跨境','industry',10),(289,64,'出海','industry',10),(290,65,'外贸','industry',10),(291,65,'供应链','industry',10),(292,65,'跨境','industry',10),(293,65,'出海','industry',10),(294,66,'外贸','industry',10),(295,66,'供应链','industry',10),(296,66,'跨境','industry',10),(297,66,'出海','industry',10),(298,67,'外贸','industry',10),(299,67,'供应链','industry',10),(300,67,'跨境','industry',10),(301,67,'出海','industry',10),(302,68,'外贸','industry',10),(303,68,'供应链','industry',10),(304,68,'跨境','industry',10),(305,68,'出海','industry',10),(306,69,'外贸','industry',10),(307,69,'供应链','industry',10),(308,69,'跨境','industry',10),(309,69,'出海','industry',10),(310,70,'外贸','industry',10),(311,70,'供应链','industry',10),(312,70,'跨境','industry',10),(313,70,'出海','industry',10),(314,71,'外贸','industry',10),(315,71,'供应链','industry',10),(316,71,'跨境','industry',10),(317,71,'出海','industry',10),(318,72,'外贸','industry',10),(319,72,'供应链','industry',10),(320,72,'跨境','industry',10),(321,72,'出海','industry',10),(322,73,'外贸','industry',10),(323,73,'供应链','industry',10),(324,73,'跨境','industry',10),(325,73,'出海','industry',10),(326,74,'外贸','industry',10),(327,74,'供应链','industry',10),(328,74,'跨境','industry',10),(329,74,'出海','industry',10),(330,75,'外贸','industry',10),(331,75,'供应链','industry',10),(332,75,'跨境','industry',10),(333,75,'出海','industry',10),(334,76,'外贸','industry',10),(335,76,'供应链','industry',10),(336,76,'跨境','industry',10),(337,76,'出海','industry',10),(338,77,'外贸','industry',10),(339,77,'供应链','industry',10),(340,77,'跨境','industry',10),(341,77,'出海','industry',10),(342,78,'外贸','industry',10),(343,78,'供应链','industry',10),(344,78,'跨境','industry',10),(345,78,'出海','industry',10),(346,79,'外贸','industry',10),(347,79,'供应链','industry',10),(348,79,'跨境','industry',10),(349,79,'出海','industry',10),(350,80,'外贸','industry',10),(351,80,'供应链','industry',10),(352,80,'跨境','industry',10),(353,80,'出海','industry',10),(354,81,'外贸','industry',10),(355,81,'供应链','industry',10),(356,81,'跨境','industry',10),(357,81,'出海','industry',10),(358,82,'外贸','industry',10),(359,82,'供应链','industry',10),(360,82,'跨境','industry',10),(361,82,'出海','industry',10),(362,83,'外贸','industry',10),(363,83,'供应链','industry',10),(364,83,'跨境','industry',10),(365,83,'出海','industry',10),(366,84,'外贸','industry',10),(367,84,'供应链','industry',10),(368,84,'跨境','industry',10),(369,84,'出海','industry',10),(370,85,'外贸','industry',10),(371,85,'供应链','industry',10),(372,85,'跨境','industry',10),(373,85,'出海','industry',10),(374,86,'外贸','industry',10),(375,86,'供应链','industry',10),(376,86,'跨境','industry',10),(377,86,'出海','industry',10),(378,87,'电池','capability',10),(379,87,'汽车','industry',10),(380,87,'新能源','industry',10),(381,87,'科技','capability',10),(382,87,'整车','industry',10),(383,87,'储能','capability',10),(384,87,'出行','industry',10),(385,88,'整车','industry',10),(386,88,'汽车','industry',10),(387,88,'新能源','industry',10),(388,88,'出行','industry',10),(389,89,'智能驾驶','capability',10),(390,89,'整车','industry',10),(391,89,'汽车','industry',10),(392,89,'新能源','industry',10),(393,89,'出行','industry',10),(394,90,'整车','industry',10),(395,90,'汽车','industry',10),(396,90,'新能源','industry',10),(397,90,'出行','industry',10),(398,91,'新能源','industry',10),(399,91,'出行','industry',10),(400,91,'整车','industry',10),(401,91,'汽车','industry',10),(402,92,'整车','industry',10),(403,92,'汽车','industry',10),(404,92,'新能源','industry',10),(405,92,'出行','industry',10),(406,93,'新能源','industry',10),(407,93,'出行','industry',10),(408,93,'整车','industry',10),(409,93,'汽车','industry',10),(410,94,'新能源','industry',10),(411,94,'出行','industry',10),(412,94,'整车','industry',10),(413,94,'汽车','industry',10),(414,95,'新能源','industry',10),(415,95,'出行','industry',10),(416,95,'整车','industry',10),(417,95,'汽车','industry',10),(418,96,'出口','capability',10),(419,96,'整车','industry',10),(420,96,'汽车','industry',10),(421,96,'新能源','industry',10),(422,96,'出行','industry',10),(423,97,'新能源','industry',10),(424,97,'出行','industry',10),(425,97,'整车','industry',10),(426,97,'汽车','industry',10),(427,98,'新能源','industry',10),(428,98,'出行','industry',10),(429,98,'整车','industry',10),(430,98,'汽车','industry',10),(431,99,'整车','industry',10),(432,99,'汽车','industry',10),(433,99,'新能源','industry',10),(434,99,'出行','industry',10),(435,100,'新能源','industry',10),(436,100,'出行','industry',10),(437,100,'整车','industry',10),(438,100,'汽车','industry',10),(439,101,'新能源','industry',10),(440,101,'出行','industry',10),(441,101,'整车','industry',10),(442,101,'汽车','industry',10),(443,102,'新能源','industry',10),(444,102,'出行','industry',10),(445,102,'整车','industry',10),(446,102,'汽车','industry',10),(447,103,'新能源','industry',10),(448,103,'出行','industry',10),(449,103,'整车','industry',10),(450,103,'汽车','industry',10),(451,104,'新能源','industry',10),(452,104,'出行','industry',10),(453,104,'整车','industry',10),(454,104,'汽车','industry',10),(455,105,'新能源','industry',10),(456,105,'出行','industry',10),(457,105,'整车','industry',10),(458,105,'汽车','industry',10),(459,106,'新能源','industry',10),(460,106,'出行','industry',10),(461,106,'整车','industry',10),(462,106,'汽车','industry',10),(463,107,'整车','industry',10),(464,107,'汽车','industry',10),(465,107,'新能源','industry',10),(466,107,'出行','industry',10),(467,108,'新能源','industry',10),(468,108,'出行','industry',10),(469,108,'整车','industry',10),(470,108,'汽车','industry',10),(471,109,'新能源','industry',10),(472,109,'出行','industry',10),(473,109,'整车','industry',10),(474,109,'汽车','industry',10),(475,110,'新能源','industry',10),(476,110,'出行','industry',10),(477,110,'整车','industry',10),(478,110,'汽车','industry',10),(479,111,'新能源','industry',10),(480,111,'出行','industry',10),(481,111,'整车','industry',10),(482,111,'汽车','industry',10),(483,112,'电池','industry',10),(484,112,'新能源','industry',10),(485,112,'电芯','industry',10),(486,112,'锂电','industry',10),(487,112,'储能','industry',10),(488,113,'电池','industry',10),(489,113,'新能源','industry',10),(490,113,'电芯','industry',10),(491,113,'锂电','industry',10),(492,113,'储能','industry',10),(493,114,'电池','industry',10),(494,114,'新能源','industry',10),(495,114,'电芯','industry',10),(496,114,'锂电','industry',10),(497,114,'储能','industry',10),(498,115,'电池','industry',10),(499,115,'新能源','industry',10),(500,115,'电芯','industry',10),(501,115,'锂电','industry',10),(502,115,'储能','industry',10),(503,116,'电池','industry',10),(504,116,'新能源','industry',10),(505,116,'电芯','industry',10),(506,116,'锂电','industry',10),(507,116,'储能','industry',10),(508,117,'电池','industry',10),(509,117,'新能源','industry',10),(510,117,'电芯','industry',10),(511,117,'锂电','industry',10),(512,117,'储能','industry',10),(513,118,'电池','industry',10),(514,118,'新能源','industry',10),(515,118,'电芯','industry',10),(516,118,'锂电','industry',10),(517,118,'储能','industry',10),(518,119,'电池','industry',10),(519,119,'新能源','industry',10),(520,119,'电芯','industry',10),(521,119,'锂电','industry',10),(522,119,'储能','industry',10),(523,120,'电池','industry',10),(524,120,'新能源','industry',10),(525,120,'电芯','industry',10),(526,120,'锂电','industry',10),(527,120,'储能','industry',10),(528,121,'电池','industry',10),(529,121,'新能源','industry',10),(530,121,'电芯','industry',10),(531,121,'锂电','industry',10),(532,121,'储能','industry',10),(533,122,'电池','industry',10),(534,122,'新能源','industry',10),(535,122,'电芯','industry',10),(536,122,'锂电','industry',10),(537,122,'光伏','capability',10),(538,122,'储能','industry',10),(539,123,'电池','industry',10),(540,123,'新能源','industry',10),(541,123,'电芯','industry',10),(542,123,'锂电','industry',10),(543,123,'储能','industry',10),(544,124,'电池','industry',10),(545,124,'新能源','industry',10),(546,124,'电芯','industry',10),(547,124,'锂电','industry',10),(548,124,'储能','industry',10),(549,125,'电池','industry',10),(550,125,'新能源','industry',10),(551,125,'材料','capability',10),(552,125,'电芯','industry',10),(553,125,'锂电','industry',10),(554,125,'光伏','capability',10),(555,125,'储能','industry',10),(556,126,'电池','industry',10),(557,126,'新能源','industry',10),(558,126,'电芯','industry',10),(559,126,'锂电','industry',10),(560,126,'储能','industry',10),(561,127,'电池','industry',10),(562,127,'新能源','industry',10),(563,127,'电芯','industry',10),(564,127,'锂电','industry',10),(565,127,'储能','industry',10),(566,128,'电池','industry',10),(567,128,'新能源','industry',10),(568,128,'电芯','industry',10),(569,128,'消费电子','capability',10),(570,128,'锂电','industry',10),(571,128,'储能','industry',10),(572,129,'运输','industry',10),(573,129,'仓储','industry',10),(574,129,'供应链','industry',10),(575,129,'快递','capability',10),(576,129,'物流','industry',10),(577,130,'零售','capability',10),(578,130,'运输','industry',10),(579,130,'仓储','industry',10),(580,130,'供应链','industry',10),(581,130,'电商','capability',10),(582,130,'物流','industry',10),(583,131,'供应链','industry',10),(584,131,'运输','industry',10),(585,131,'物流','industry',10),(586,131,'仓储','industry',10),(587,132,'供应链','industry',10),(588,132,'运输','industry',10),(589,132,'物流','industry',10),(590,132,'仓储','industry',10),(591,133,'供应链','industry',10),(592,133,'运输','industry',10),(593,133,'物流','industry',10),(594,133,'仓储','industry',10),(595,134,'供应链','industry',10),(596,134,'运输','industry',10),(597,134,'物流','industry',10),(598,134,'仓储','industry',10),(599,135,'供应链','industry',10),(600,135,'运输','industry',10),(601,135,'物流','industry',10),(602,135,'仓储','industry',10),(603,136,'供应链','industry',10),(604,136,'运输','industry',10),(605,136,'物流','industry',10),(606,136,'仓储','industry',10),(607,137,'供应链','industry',10),(608,137,'运输','industry',10),(609,137,'物流','industry',10),(610,137,'仓储','industry',10),(611,138,'供应链','industry',10),(612,138,'运输','industry',10),(613,138,'物流','industry',10),(614,138,'仓储','industry',10),(615,139,'供应链','industry',10),(616,139,'运输','industry',10),(617,139,'物流','industry',10),(618,139,'仓储','industry',10),(619,140,'供应链','industry',10),(620,140,'运输','industry',10),(621,140,'物流','industry',10),(622,140,'仓储','industry',10),(623,141,'供应链','industry',10),(624,141,'运输','industry',10),(625,141,'物流','industry',10),(626,141,'仓储','industry',10),(627,142,'供应链','industry',10),(628,142,'运输','industry',10),(629,142,'物流','industry',10),(630,142,'仓储','industry',10),(631,143,'供应链','industry',10),(632,143,'运输','industry',10),(633,143,'物流','industry',10),(634,143,'仓储','industry',10),(635,144,'供应链','industry',10),(636,144,'运输','industry',10),(637,144,'物流','industry',10),(638,144,'仓储','industry',10),(639,145,'供应链','industry',10),(640,145,'运输','industry',10),(641,145,'物流','industry',10),(642,145,'仓储','industry',10),(643,146,'供应链','industry',10),(644,146,'运输','industry',10),(645,146,'物流','industry',10),(646,146,'仓储','industry',10),(647,147,'供应链','industry',10),(648,147,'运输','industry',10),(649,147,'物流','industry',10),(650,147,'仓储','industry',10),(651,148,'供应链','industry',10),(652,148,'运输','industry',10),(653,148,'物流','industry',10),(654,148,'仓储','industry',10),(655,149,'正极','industry',10),(656,149,'锂电','industry',10),(657,149,'材料','industry',10),(658,149,'化工','industry',10),(659,150,'正极','industry',10),(660,150,'锂电','industry',10),(661,150,'材料','industry',10),(662,150,'化工','industry',10),(663,151,'正极','industry',10),(664,151,'锂电','industry',10),(665,151,'材料','industry',10),(666,151,'化工','industry',10),(667,152,'正极','industry',10),(668,152,'锂电','industry',10),(669,152,'材料','industry',10),(670,152,'化工','industry',10),(671,153,'正极','industry',10),(672,153,'锂电','industry',10),(673,153,'材料','industry',10),(674,153,'化工','industry',10),(675,154,'正极','industry',10),(676,154,'锂电','industry',10),(677,154,'材料','industry',10),(678,154,'化工','industry',10),(679,155,'正极','industry',10),(680,155,'锂电','industry',10),(681,155,'材料','industry',10),(682,155,'化工','industry',10),(683,156,'正极','industry',10),(684,156,'锂电','industry',10),(685,156,'材料','industry',10),(686,156,'化工','industry',10),(687,157,'正极','industry',10),(688,157,'锂电','industry',10),(689,157,'材料','industry',10),(690,157,'化工','industry',10),(691,158,'正极','industry',10),(692,158,'锂电','industry',10),(693,158,'材料','industry',10),(694,158,'化工','industry',10),(695,159,'正极','industry',10),(696,159,'锂电','industry',10),(697,159,'材料','industry',10),(698,159,'化工','industry',10),(699,160,'正极','industry',10),(700,160,'锂电','industry',10),(701,160,'材料','industry',10),(702,160,'化工','industry',10),(703,161,'正极','industry',10),(704,161,'锂电','industry',10),(705,161,'材料','industry',10),(706,161,'化工','industry',10),(707,162,'正极','industry',10),(708,162,'锂电','industry',10),(709,162,'材料','industry',10),(710,162,'化工','industry',10),(711,163,'正极','industry',10),(712,163,'锂电','industry',10),(713,163,'材料','industry',10),(714,163,'化工','industry',10),(715,164,'正极','industry',10),(716,164,'锂电','industry',10),(717,164,'材料','industry',10),(718,164,'化工','industry',10),(719,165,'正极','industry',10),(720,165,'锂电','industry',10),(721,165,'材料','industry',10),(722,165,'化工','industry',10),(723,166,'正极','industry',10),(724,166,'锂电','industry',10),(725,166,'材料','industry',10),(726,166,'化工','industry',10),(727,167,'智能硬件','industry',10),(728,167,'消费电子','industry',10),(729,167,'硬件','industry',10),(730,167,'代工','capability',10),(731,167,'3C','industry',10),(732,168,'智能硬件','industry',10),(733,168,'消费电子','industry',10),(734,168,'硬件','industry',10),(735,168,'声学','capability',10),(736,168,'3C','industry',10),(737,169,'智能硬件','industry',10),(738,169,'消费电子','industry',10),(739,169,'硬件','industry',10),(740,169,'3C','industry',10),(741,170,'智能硬件','industry',10),(742,170,'消费电子','industry',10),(743,170,'硬件','industry',10),(744,170,'3C','industry',10),(745,171,'智能硬件','industry',10),(746,171,'消费电子','industry',10),(747,171,'硬件','industry',10),(748,171,'3C','industry',10),(749,172,'智能硬件','industry',10),(750,172,'消费电子','industry',10),(751,172,'硬件','industry',10),(752,172,'3C','industry',10),(753,173,'智能硬件','industry',10),(754,173,'消费电子','industry',10),(755,173,'硬件','industry',10),(756,173,'3C','industry',10),(757,174,'智能硬件','industry',10),(758,174,'消费电子','industry',10),(759,174,'硬件','industry',10),(760,174,'3C','industry',10),(761,175,'智能硬件','industry',10),(762,175,'消费电子','industry',10),(763,175,'硬件','industry',10),(764,175,'3C','industry',10),(765,176,'智能硬件','industry',10),(766,176,'消费电子','industry',10),(767,176,'硬件','industry',10),(768,176,'3C','industry',10),(769,177,'智能硬件','industry',10),(770,177,'消费电子','industry',10),(771,177,'硬件','industry',10),(772,177,'3C','industry',10),(773,178,'智能硬件','industry',10),(774,178,'消费电子','industry',10),(775,178,'硬件','industry',10),(776,178,'3C','industry',10),(777,179,'智能硬件','industry',10),(778,179,'消费电子','industry',10),(779,179,'硬件','industry',10),(780,179,'3C','industry',10),(781,180,'智能硬件','industry',10),(782,180,'消费电子','industry',10),(783,180,'科技','capability',10),(784,180,'硬件','industry',10),(785,180,'无人机','capability',10),(786,180,'3C','industry',10),(787,181,'智能硬件','industry',10),(788,181,'消费电子','industry',10),(789,181,'硬件','industry',10),(790,181,'3C','industry',10),(791,182,'智能硬件','industry',10),(792,182,'消费电子','industry',10),(793,182,'硬件','industry',10),(794,182,'3C','industry',10),(795,183,'智能硬件','industry',10),(796,183,'消费电子','industry',10),(797,183,'硬件','industry',10),(798,183,'3C','industry',10),(799,184,'智能硬件','industry',10),(800,184,'消费电子','industry',10),(801,184,'硬件','industry',10),(802,184,'3C','industry',10),(803,185,'智能硬件','industry',10),(804,185,'消费电子','industry',10),(805,185,'硬件','industry',10),(806,185,'3C','industry',10),(807,186,'工业','industry',10),(808,186,'自动化','industry',10),(809,186,'工程机械','capability',10),(810,186,'制造','industry',10),(811,186,'装备','industry',10),(812,187,'工业','industry',10),(813,187,'自动化','industry',10),(814,187,'工程机械','capability',10),(815,187,'制造','industry',10),(816,187,'装备','industry',10),(817,188,'工业','industry',10),(818,188,'制造','industry',10),(819,188,'自动化','industry',10),(820,188,'装备','industry',10),(821,189,'工业','industry',10),(822,189,'自动化','industry',10),(823,189,'家电','capability',10),(824,189,'制造','industry',10),(825,189,'空调','capability',10),(826,189,'装备','industry',10),(827,190,'工业','industry',10),(828,190,'智能家居','capability',10),(829,190,'自动化','industry',10),(830,190,'家电','capability',10),(831,190,'制造','industry',10),(832,190,'装备','industry',10),(833,191,'工业','industry',10),(834,191,'智能家居','capability',10),(835,191,'自动化','industry',10),(836,191,'家电','capability',10),(837,191,'制造','industry',10),(838,191,'装备','industry',10),(839,192,'工业','industry',10),(840,192,'制造','industry',10),(841,192,'自动化','industry',10),(842,192,'装备','industry',10),(843,193,'工业','industry',10),(844,193,'制造','industry',10),(845,193,'自动化','industry',10),(846,193,'装备','industry',10),(847,194,'工业','industry',10),(848,194,'制造','industry',10),(849,194,'自动化','industry',10),(850,194,'装备','industry',10),(851,195,'工业','industry',10),(852,195,'显示','capability',10),(853,195,'自动化','industry',10),(854,195,'电商','capability',10),(855,195,'面板','capability',10),(856,195,'装备','industry',10),(857,195,'科技','capability',10),(858,195,'零售','capability',10),(859,195,'制造','industry',10),(860,195,'物流','capability',10),(861,196,'工业','industry',10),(862,196,'制造','industry',10),(863,196,'自动化','industry',10),(864,196,'装备','industry',10),(865,197,'工业','industry',10),(866,197,'制造','industry',10),(867,197,'自动化','industry',10),(868,197,'装备','industry',10),(869,198,'工业','industry',10),(870,198,'制造','industry',10),(871,198,'自动化','industry',10),(872,198,'装备','industry',10),(873,199,'工业','industry',10),(874,199,'制造','industry',10),(875,199,'自动化','industry',10),(876,199,'装备','industry',10),(877,200,'工业','industry',10),(878,200,'制造','industry',10),(879,200,'自动化','industry',10),(880,200,'装备','industry',10),(881,201,'工业','industry',10),(882,201,'制造','industry',10),(883,201,'自动化','industry',10),(884,201,'装备','industry',10),(885,202,'工业','industry',10),(886,202,'制造','industry',10),(887,202,'自动化','industry',10),(888,202,'装备','industry',10),(889,203,'工业','industry',10),(890,203,'制造','industry',10),(891,203,'自动化','industry',10),(892,203,'装备','industry',10),(893,204,'工业','industry',10),(894,204,'制造','industry',10),(895,204,'自动化','industry',10),(896,204,'装备','industry',10),(897,205,'工业','industry',10),(898,205,'制造','industry',10),(899,205,'自动化','industry',10),(900,205,'装备','industry',10),(901,206,'工业','industry',10),(902,206,'制造','industry',10),(903,206,'自动化','industry',10),(904,206,'装备','industry',10),(905,207,'工业','industry',10),(906,207,'制造','industry',10),(907,207,'自动化','industry',10),(908,207,'装备','industry',10),(909,208,'工业','industry',10),(910,208,'零部件','capability',10),(911,208,'自动化','industry',10),(912,208,'汽车','capability',10),(913,208,'玻璃','capability',10),(914,208,'制造','industry',10),(915,208,'装备','industry',10),(916,209,'工业','industry',10),(917,209,'制造','industry',10),(918,209,'自动化','industry',10),(919,209,'装备','industry',10),(920,210,'工业','industry',10),(921,210,'制造','industry',10),(922,210,'自动化','industry',10),(923,210,'装备','industry',10),(924,167,'组装','capability',10),(925,167,'PCBA','capability',10),(926,168,'组装','capability',10),(927,168,'PCBA','capability',10),(928,169,'PCBA','capability',10),(929,169,'模具','capability',10),(930,173,'组装','capability',10),(931,173,'模具','capability',10),(935,141,'报关','capability',10),(936,142,'报关','capability',10),(937,86,'报关','capability',10),(3717,771,'五金','self',8),(3718,772,'印制电路板','public',9),(3719,772,'PCB','public',9),(3720,772,'SMT','public',9),(3721,772,'PCBA','public',9),(3722,772,'消费电子','public',9),(3723,772,'小微企业','public',9),(3724,772,'高新技术企业','public',9),(3725,772,'科技型中小企业','public',9),(3726,772,'深圳','public',9),(3729,772,'小微企','imported',9);
/*!40000 ALTER TABLE `company_tags` ENABLE KEYS */;

--
-- Table structure for table `company_views`
--

DROP TABLE IF EXISTS `company_views`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `company_views` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `company_id` int NOT NULL,
  `viewed_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_view_user` (`user_id`,`viewed_at`),
  KEY `idx_view_company` (`company_id`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `company_views`
--

/*!40000 ALTER TABLE `company_views` DISABLE KEYS */;
INSERT INTO `company_views` VALUES (1,1,2,'2026-12-02 11:32:03'),(2,1,5,'2026-12-02 11:32:05'),(3,1,9,'2026-12-02 17:29:20'),(4,1,1,'2026-12-02 17:34:10'),(5,1,4,'2026-12-02 17:34:20'),(6,1,772,'2026-12-02 17:42:47');
/*!40000 ALTER TABLE `company_views` ENABLE KEYS */;

--
-- Table structure for table `contracts`
--

DROP TABLE IF EXISTS `contracts`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `contracts` (
  `id` int NOT NULL AUTO_INCREMENT,
  `contract_no` varchar(30) NOT NULL,
  `deal_id` int DEFAULT NULL,
  `title` varchar(120) NOT NULL,
  `amount` decimal(12,2) NOT NULL,
  `status` varchar(20) NOT NULL DEFAULT '草稿',
  `signed_at` date DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `delivery_status` varchar(10) NOT NULL DEFAULT '未发货',
  `customer_company_id` int DEFAULT NULL,
  `provider_company_id` int DEFAULT NULL,
  `project_id` int DEFAULT NULL,
  `owner_id` int DEFAULT NULL,
  `parent_id` int DEFAULT NULL,
  `contract_type` varchar(10) NOT NULL DEFAULT '订单' COMMENT '框架/订单',
  `due_date` date DEFAULT NULL,
  `note` varchar(500) DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `contract_no` (`contract_no`),
  KEY `idx_ct_deal` (`deal_id`),
  KEY `idx_ct_customer` (`customer_company_id`),
  KEY `idx_ct_provider` (`provider_company_id`),
  KEY `idx_ct_project` (`project_id`),
  KEY `idx_ct_due` (`due_date`)
) ENGINE=InnoDB AUTO_INCREMENT=9 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `contracts`
--

/*!40000 ALTER TABLE `contracts` DISABLE KEYS */;
INSERT INTO `contracts` VALUES (1,'C20261201001',2,'移动电源电芯年度框架合同',8000000.00,'执行中','2026-12-01','2026-12-02 10:18:28','未发货',NULL,NULL,NULL,NULL,NULL,'订单',NULL,NULL),(2,'C20261201002',1,'充电宝电芯首批采购合同',3000000.00,'已签','2026-12-02','2026-12-02 10:18:28','未发货',NULL,NULL,NULL,NULL,NULL,'订单',NULL,NULL),(3,'C20261202102156',4,'对接转合同',500000.00,'已签','2026-12-02','2026-12-02 10:21:56','未发货',NULL,NULL,NULL,NULL,NULL,'订单',NULL,NULL),(4,'C20261202114210885',7,'[报价成交] PCB 线路板打样与量产 · 800片',2240.00,'生效中','2026-12-02','2026-12-02 11:42:10','部分签收',NULL,NULL,NULL,NULL,NULL,'订单',NULL,NULL),(5,'HT-2026-F01',NULL,'倍思 2026 年度 PCB 采购框架协议',5000000.00,'履行中','2026-01-10','2026-12-03 16:28:17','未发货',4,772,NULL,9,NULL,'框架','2026-12-31','年度框架，按单结算'),(6,'HT-2026-0001',NULL,'倍思 65W 氮化镓快充 PCB 批量供货合同',1860000.00,'履行中','2026-11-18','2026-12-03 16:28:17','未发货',4,772,1,9,5,'订单','2026-12-20',''),(7,'HT-2026-0002',NULL,'倍思磁吸充电宝 PCB 打样合同',86000.00,'待验收','2026-11-26','2026-12-03 16:28:17','已发货',4,772,2,10,5,'订单','2026-12-08','客户已确认验收'),(8,'HT-2026-0003',NULL,'南孚电池保护板 PCB 试产协议',420000.00,'待签','2026-12-01','2026-12-03 16:28:17','未发货',1,772,3,9,NULL,'订单','2026-12-28','');
/*!40000 ALTER TABLE `contracts` ENABLE KEYS */;

--
-- Table structure for table `conversation_members`
--

DROP TABLE IF EXISTS `conversation_members`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `conversation_members` (
  `id` int NOT NULL AUTO_INCREMENT,
  `conversation_id` int NOT NULL,
  `user_id` int NOT NULL,
  `last_read_at` datetime DEFAULT NULL,
  `joined_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_cm` (`conversation_id`,`user_id`),
  KEY `idx_cm_user` (`user_id`)
) ENGINE=InnoDB AUTO_INCREMENT=23 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `conversation_members`
--

/*!40000 ALTER TABLE `conversation_members` DISABLE KEYS */;
INSERT INTO `conversation_members` VALUES (1,1,1,NULL,'2026-12-03 16:26:27'),(2,1,7,NULL,'2026-12-03 16:26:27'),(3,1,8,NULL,'2026-12-03 16:26:27'),(4,2,1,NULL,'2026-12-03 16:26:27'),(5,2,4,NULL,'2026-12-03 16:26:27'),(7,3,1,NULL,'2026-12-03 16:26:27'),(8,4,1,NULL,'2026-12-03 16:26:27'),(9,4,4,NULL,'2026-12-03 16:26:27'),(11,5,9,'2026-12-03 16:34:04','2026-12-03 16:28:35'),(12,5,10,NULL,'2026-12-03 16:28:35'),(13,5,11,NULL,'2026-12-03 16:28:35'),(14,5,4,NULL,'2026-12-03 16:28:35'),(16,6,9,NULL,'2026-12-03 16:28:35'),(17,6,10,NULL,'2026-12-03 16:28:35'),(18,7,9,NULL,'2026-12-03 16:28:35'),(19,7,10,NULL,'2026-12-03 16:28:35'),(20,7,1,NULL,'2026-12-03 16:28:35');
/*!40000 ALTER TABLE `conversation_members` ENABLE KEYS */;

--
-- Table structure for table `conversations`
--

DROP TABLE IF EXISTS `conversations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `conversations` (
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
) ENGINE=InnoDB AUTO_INCREMENT=9 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `conversations`
--

/*!40000 ALTER TABLE `conversations` DISABLE KEYS */;
INSERT INTO `conversations` VALUES (1,'customer','[报价成交] PCB 线路板打样与量产 · 800片',7,NULL,772,1,NULL,'2026-12-03 16:26:27','2026-12-03 16:26:27'),(2,'customer','[需求墙] 求购充电宝外壳，月需 5 万套，可小批试产',10,NULL,4,1,NULL,'2026-12-03 16:26:27','2026-12-03 16:26:27'),(3,'customer','[需求墙] 小程序开发商：门店预约系统',14,NULL,54,1,NULL,'2026-12-03 16:26:27','2026-12-03 16:26:27'),(4,'customer','[需求墙] 求购充电宝外壳，月需 5 万套，可小批试产',19,NULL,4,1,NULL,'2026-12-03 16:26:27','2026-12-03 16:26:27'),(5,'customer','倍思 · 65W 快充项目组',NULL,1,4,772,9,'2026-12-03 16:28:35','2026-12-03 16:28:35'),(6,'internal','联创至盈 · 交付周会',NULL,NULL,NULL,NULL,9,'2026-12-03 16:28:35','2026-12-03 16:28:35'),(7,'customer','南孚 · 电池保护板试产',NULL,3,1,772,9,'2026-12-03 16:28:35','2026-12-03 16:28:35');
/*!40000 ALTER TABLE `conversations` ENABLE KEYS */;

--
-- Table structure for table `customer_tags`
--

DROP TABLE IF EXISTS `customer_tags`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `customer_tags` (
  `customer_id` int NOT NULL,
  `tag_id` int NOT NULL,
  PRIMARY KEY (`customer_id`,`tag_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `customer_tags`
--

/*!40000 ALTER TABLE `customer_tags` DISABLE KEYS */;
/*!40000 ALTER TABLE `customer_tags` ENABLE KEYS */;

--
-- Table structure for table `customers`
--

DROP TABLE IF EXISTS `customers`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `customers` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(50) NOT NULL,
  `company` varchar(100) DEFAULT NULL,
  `phone` varchar(20) NOT NULL,
  `industry` varchar(50) DEFAULT NULL,
  `source` varchar(30) DEFAULT NULL,
  `level` varchar(20) NOT NULL DEFAULT 'C',
  `owner_id` int NOT NULL,
  `department_id` int DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_cust_owner` (`owner_id`),
  KEY `idx_cust_dept` (`department_id`),
  KEY `idx_cust_phone` (`phone`)
) ENGINE=InnoDB AUTO_INCREMENT=21 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `customers`
--

/*!40000 ALTER TABLE `customers` DISABLE KEYS */;
INSERT INTO `customers` VALUES (1,'客户01','公司01','13800000000','制造业','官网','A',4,1,'2026-12-02 09:37:22'),(2,'客户02','公司02','13800000001','零售','转介绍','B',4,1,'2026-12-02 09:37:22'),(3,'客户03','公司03','13800000002','教育','展会','C',4,1,'2026-12-02 09:37:22'),(4,'客户04','公司04','13800000003','医疗','电话','A',4,1,'2026-12-02 09:37:22'),(5,'客户05','公司05','13800000004','物流','官网','B',4,1,'2026-12-02 09:37:22'),(6,'客户06','公司06','13800000005','制造业','转介绍','C',4,1,'2026-12-02 09:37:22'),(7,'客户07','公司07','13800000006','零售','展会','A',4,1,'2026-12-02 09:37:22'),(8,'客户08','公司08','13800000007','教育','电话','B',4,1,'2026-12-02 09:37:22'),(9,'客户09','公司09','13800000008','医疗','官网','C',4,1,'2026-12-02 09:37:22'),(10,'客户10','公司10','13800000009','物流','转介绍','A',4,1,'2026-12-02 09:37:22'),(11,'客户11','公司11','13800000010','制造业','展会','B',4,1,'2026-12-02 09:37:22'),(12,'客户12','公司12','13800000011','零售','电话','C',4,1,'2026-12-02 09:37:22'),(13,'客户13','公司13','13800000012','教育','官网','A',5,2,'2026-12-02 09:37:22'),(14,'客户14','公司14','13800000013','医疗','转介绍','B',5,2,'2026-12-02 09:37:22'),(15,'客户15','公司15','13800000014','物流','展会','C',5,2,'2026-12-02 09:37:22'),(16,'客户16','公司16','13800000015','制造业','电话','A',5,2,'2026-12-02 09:37:22'),(17,'客户17','公司17','13800000016','零售','官网','B',5,2,'2026-12-02 09:37:22'),(18,'客户18','公司18','13800000017','教育','转介绍','C',5,2,'2026-12-02 09:37:22'),(19,'客户19','公司19','13800000018','医疗','展会','A',2,1,'2026-12-02 09:37:22'),(20,'客户20','公司20','13800000019','物流','电话','B',2,1,'2026-12-02 09:37:22');
/*!40000 ALTER TABLE `customers` ENABLE KEYS */;

--
-- Table structure for table `deal_events`
--

DROP TABLE IF EXISTS `deal_events`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `deal_events` (
  `id` int NOT NULL AUTO_INCREMENT,
  `deal_id` int NOT NULL,
  `from_status` varchar(20) DEFAULT NULL,
  `to_status` varchar(20) NOT NULL,
  `note` varchar(300) DEFAULT NULL,
  `operator_id` int DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_dev_deal` (`deal_id`)
) ENGINE=InnoDB AUTO_INCREMENT=26 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `deal_events`
--

/*!40000 ALTER TABLE `deal_events` DISABLE KEYS */;
INSERT INTO `deal_events` VALUES (1,1,NULL,'待联系','新建对接',1,'2026-12-02 10:18:28'),(2,1,'待联系','沟通中','已电话沟通，对方有兴趣',1,'2026-12-02 10:18:28'),(3,2,NULL,'待联系','新建对接',1,'2026-12-02 10:18:28'),(4,2,'待联系','沟通中','已电话沟通，对方有兴趣',1,'2026-12-02 10:18:28'),(5,2,'沟通中','已报价','已发出正式报价单',1,'2026-12-02 10:18:28'),(6,3,NULL,'待联系','新建对接',1,'2026-12-02 10:18:28'),(7,1,'沟通中','已报价','已发报价单',1,'2026-12-02 10:20:24'),(8,4,NULL,'待联系','新建对接',4,'2026-12-02 10:21:56'),(9,5,NULL,'待联系','来自需求墙的主动联系',1,'2026-12-02 10:54:11'),(10,4,'待联系','待联系','工作台手动流转到 待联系',1,'2026-12-02 11:38:54'),(11,4,'待联系','沟通中','工作台手动流转到 沟通中',1,'2026-12-02 11:38:55'),(13,7,NULL,'已签约','通过报价选定成交，单价 2.80 元',7,'2026-12-02 11:42:10'),(14,8,NULL,'待联系','来自需求墙的主动联系',1,'2026-12-02 17:29:50'),(15,9,NULL,'待联系','来自需求墙的主动联系',1,'2026-12-02 17:29:58'),(16,10,NULL,'待联系','来自需求墙的主动联系',1,'2026-12-02 17:32:44'),(17,11,NULL,'待联系','新建对接',1,'2026-12-02 17:34:21'),(18,12,NULL,'待联系','来自需求墙的主动联系',1,'2026-12-02 17:36:00'),(19,13,NULL,'待联系','来自需求墙的主动联系',1,'2026-12-02 17:36:01'),(20,14,NULL,'待联系','来自需求墙的主动联系',1,'2026-12-02 17:36:01'),(21,15,NULL,'待联系','新建对接',1,'2026-12-02 17:43:01'),(22,16,NULL,'待联系','新建对接',1,'2026-12-02 17:43:46'),(23,17,NULL,'待联系','来自需求墙的主动联系',1,'2026-12-02 17:46:36'),(24,18,NULL,'待联系','来自需求墙的主动联系',1,'2026-12-02 17:46:52'),(25,19,NULL,'待联系','来自需求墙的主动联系',1,'2026-12-02 17:47:00');
/*!40000 ALTER TABLE `deal_events` ENABLE KEYS */;

--
-- Table structure for table `deals`
--

DROP TABLE IF EXISTS `deals`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `deals` (
  `id` int NOT NULL AUTO_INCREMENT,
  `deal_no` varchar(30) NOT NULL,
  `title` varchar(120) NOT NULL,
  `demand_id` int DEFAULT NULL,
  `resource_id` int DEFAULT NULL,
  `buyer_company_id` int NOT NULL,
  `supplier_company_id` int NOT NULL,
  `owner_id` int DEFAULT NULL,
  `status` varchar(20) NOT NULL DEFAULT '待联系',
  `next_action` varchar(200) DEFAULT NULL,
  `next_at` date DEFAULT NULL,
  `amount` decimal(12,2) DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `deal_no` (`deal_no`),
  KEY `idx_deal_buyer` (`buyer_company_id`),
  KEY `idx_deal_supplier` (`supplier_company_id`),
  KEY `idx_deal_status` (`status`)
) ENGINE=InnoDB AUTO_INCREMENT=20 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `deals`
--

/*!40000 ALTER TABLE `deals` DISABLE KEYS */;
INSERT INTO `deals` VALUES (1,'D20261201001','充电宝电芯采购对接',1,3,4,2,1,'已报价','等对方提供电芯规格书','2026-12-05',15000000.00,'2026-12-02 10:18:28','2026-12-02 10:20:24'),(2,'D20261201002','移动电源电芯补充产能',2,4,5,3,1,'已报价','对方报价 0.42 元/只，待确认','2026-12-06',8000000.00,'2026-12-02 10:18:28','2026-12-02 10:18:28'),(3,'D20261201003','低价位充电宝电芯',3,10,6,11,1,'待联系','先电话确认需求量','2026-12-04',3000000.00,'2026-12-02 10:18:28','2026-12-02 10:18:28'),(4,'D20261202102156','低价位充电宝电芯 对接',3,3,6,2,4,'沟通中',NULL,NULL,NULL,'2026-12-02 10:21:56','2026-12-02 11:38:55'),(5,'D20261202105411993','[需求墙] 求购 10000mAh 聚合物电芯，月需 30 万只',NULL,NULL,4,1,1,'待联系',NULL,NULL,NULL,'2026-12-02 10:54:11','2026-12-02 10:54:11'),(7,'D20261202114210284','[报价成交] PCB 线路板打样与量产 · 800片',9,NULL,772,1,7,'已签约',NULL,NULL,2240.00,'2026-12-02 11:42:10','2026-12-02 11:42:10'),(8,'D20261202172950863','[需求墙] 义乌小商品 · 饰品批发一件代发',NULL,NULL,56,1,1,'待联系',NULL,NULL,NULL,'2026-12-02 17:29:50','2026-12-02 17:29:50'),(9,'D20261202172958555','[需求墙] 义乌小商品 · 饰品批发一件代发',NULL,NULL,56,1,1,'待联系',NULL,NULL,NULL,'2026-12-02 17:29:58','2026-12-02 17:29:58'),(10,'D20261202173244265','[需求墙] 求购充电宝外壳，月需 5 万套，可小批试产',NULL,NULL,4,1,1,'待联系',NULL,NULL,NULL,'2026-12-02 17:32:44','2026-12-02 17:32:44'),(11,'D20261202173421419','对接：福建南平南孚电池有限公司 → 深圳市倍思科技有限公司',NULL,NULL,1,4,1,'待联系',NULL,NULL,NULL,'2026-12-02 17:34:21','2026-12-02 17:34:21'),(12,'D20261202173600507','[需求墙] 小程序开发商：门店预约系统',NULL,NULL,54,1,1,'待联系',NULL,NULL,NULL,'2026-12-02 17:36:00','2026-12-02 17:36:00'),(13,'D20261202173601952','[需求墙] 小程序开发商：门店预约系统',NULL,NULL,54,1,1,'待联系',NULL,NULL,NULL,'2026-12-02 17:36:01','2026-12-02 17:36:01'),(14,'D20261202173601926','[需求墙] 小程序开发商：门店预约系统',NULL,NULL,54,1,1,'待联系',NULL,NULL,NULL,'2026-12-02 17:36:01','2026-12-02 17:36:01'),(15,'D20261202174301783','对接：福建南平南孚电池有限公司 → 深圳市联创至盈电子有限公司',NULL,NULL,1,772,1,'待联系',NULL,NULL,NULL,'2026-12-02 17:43:01','2026-12-02 17:43:01'),(16,'D20261202174346911','对接：福建南平南孚电池有限公司 → 深圳市联创至盈电子有限公司',NULL,NULL,1,772,1,'待联系',NULL,NULL,NULL,'2026-12-02 17:43:46','2026-12-02 17:43:46'),(17,'D20261202174636852','[需求墙] 求购充电宝外壳，月需 5 万套，可小批试产',NULL,NULL,4,1,1,'待联系',NULL,NULL,NULL,'2026-12-02 17:46:36','2026-12-02 17:46:36'),(18,'D20261202174652623','[需求墙] 求购充电宝外壳，月需 5 万套，可小批试产',NULL,NULL,4,1,1,'待联系',NULL,NULL,NULL,'2026-12-02 17:46:52','2026-12-02 17:46:52'),(19,'D20261202174700579','[需求墙] 求购充电宝外壳，月需 5 万套，可小批试产',NULL,NULL,4,1,1,'待联系',NULL,NULL,NULL,'2026-12-02 17:47:00','2026-12-02 17:47:00');
/*!40000 ALTER TABLE `deals` ENABLE KEYS */;

--
-- Table structure for table `deliveries`
--

DROP TABLE IF EXISTS `deliveries`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `deliveries` (
  `id` int NOT NULL AUTO_INCREMENT,
  `contract_id` int NOT NULL,
  `batch_no` varchar(30) DEFAULT NULL,
  `qty` int NOT NULL,
  `signed_qty` int NOT NULL DEFAULT '0',
  `status` varchar(10) NOT NULL DEFAULT '未签收',
  `shipped_at` datetime DEFAULT NULL,
  `signed_at` datetime DEFAULT NULL,
  `note` varchar(200) DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_delivery_contract` (`contract_id`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `deliveries`
--

/*!40000 ALTER TABLE `deliveries` DISABLE KEYS */;
INSERT INTO `deliveries` VALUES (1,4,'B01',500,300,'部分签收','2026-12-02 11:42:10','2026-12-02 11:42:10','破损2片换货','2026-12-02 11:42:10'),(2,4,'B02',300,0,'未签收','2026-12-02 11:42:10',NULL,NULL,'2026-12-02 11:42:10');
/*!40000 ALTER TABLE `deliveries` ENABLE KEYS */;

--
-- Table structure for table `demands`
--

DROP TABLE IF EXISTS `demands`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `demands` (
  `id` int NOT NULL AUTO_INCREMENT,
  `company_id` int NOT NULL,
  `category` varchar(30) NOT NULL,
  `title` varchar(100) NOT NULL,
  `description` varchar(500) DEFAULT NULL,
  `monthly_qty` int DEFAULT NULL,
  `unit` varchar(10) DEFAULT NULL,
  `budget` varchar(40) DEFAULT NULL,
  `region` varchar(30) DEFAULT NULL,
  `deadline` date DEFAULT NULL,
  `status` varchar(20) NOT NULL DEFAULT '待匹配',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_dem_cat` (`category`),
  KEY `idx_dem_comp` (`company_id`)
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `demands`
--

/*!40000 ALTER TABLE `demands` DISABLE KEYS */;
INSERT INTO `demands` VALUES (1,4,'电芯','充电宝用电芯采购','需要 10000mAh 充电宝用聚合物电芯，长期稳定',500000,'只','300 万/月','广东','2027-01-31','待匹配','2026-12-02 09:45:17'),(2,5,'电芯','移动电源电芯补充产能','旺季需补充 18650 圆柱电芯',800000,'只','500 万/月','湖南','2027-02-28','待匹配','2026-12-02 09:45:17'),(3,6,'电芯','低价位充电宝电芯','需要成本敏感型聚合物电芯',300000,'只','200 万/月','广东','2027-01-15','待匹配','2026-12-02 09:45:17'),(4,4,'物流','东南亚跨境物流','深圳发往越南/泰国，需双清包税',NULL,'','80 万/月','广东','2027-01-31','待匹配','2026-12-02 09:45:17'),(5,5,'物流','欧洲海外仓','德国/法国海外仓 + 尾程派送',NULL,'','120 万/月','湖南','2027-03-31','待匹配','2026-12-02 09:45:17'),(6,6,'渠道','抖音店铺代运营','想开拓抖音渠道，缺运营团队',NULL,'','50 万/月','广东','2027-02-28','待匹配','2026-12-02 09:45:17'),(7,5,'材料','高镍正极材料','需要 NCM811 正极材料用于高能量密度产品',500,'吨','面议','湖南','2027-04-30','待匹配','2026-12-02 09:45:17'),(8,11,'材料','磷酸铁锂正极','储能电芯用正极材料',2000,'吨','面议','广东','2027-05-31','待匹配','2026-12-02 09:45:17'),(9,772,'消费电子','PCB 线路板打样与量产','需要 500 片起订的小批量试产，2 周内交付，后续转量产',800,'片','2-4 元/片','广东','2027-01-10','已成交','2026-12-02 11:34:17');
/*!40000 ALTER TABLE `demands` ENABLE KEYS */;

--
-- Table structure for table `departments`
--

DROP TABLE IF EXISTS `departments`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `departments` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(50) NOT NULL,
  `parent_id` int DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `departments`
--

/*!40000 ALTER TABLE `departments` DISABLE KEYS */;
INSERT INTO `departments` VALUES (1,'华南一部',NULL),(2,'华南二部',NULL);
/*!40000 ALTER TABLE `departments` ENABLE KEYS */;

--
-- Table structure for table `feedback`
--

DROP TABLE IF EXISTS `feedback`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `feedback` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int DEFAULT NULL,
  `company_id` int DEFAULT NULL,
  `category` varchar(20) DEFAULT '功能建议',
  `content` varchar(1000) NOT NULL,
  `contact` varchar(60) DEFAULT NULL,
  `status` varchar(10) NOT NULL DEFAULT '待处理',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `feedback`
--

/*!40000 ALTER TABLE `feedback` DISABLE KEYS */;
INSERT INTO `feedback` VALUES (1,1,1,'软件问题','设置页测试反馈：导入 CSV 时表头中文识别偶尔失败',NULL,'待处理','2026-12-02 17:59:45');
/*!40000 ALTER TABLE `feedback` ENABLE KEYS */;

--
-- Table structure for table `follow_ups`
--

DROP TABLE IF EXISTS `follow_ups`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `follow_ups` (
  `id` int NOT NULL AUTO_INCREMENT,
  `customer_id` int NOT NULL,
  `user_id` int NOT NULL,
  `content` varchar(500) NOT NULL,
  `next_follow_at` date DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_fu_cust` (`customer_id`)
) ENGINE=InnoDB AUTO_INCREMENT=41 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `follow_ups`
--

/*!40000 ALTER TABLE `follow_ups` DISABLE KEYS */;
INSERT INTO `follow_ups` VALUES (1,19,2,'第1次回访：客户关注价格与交付周期','2026-12-05','2026-12-02 09:37:22'),(2,19,2,'第2次回访：客户关注价格与交付周期','2026-12-05','2026-12-02 09:37:22'),(3,20,2,'第1次回访：客户关注价格与交付周期','2026-12-05','2026-12-02 09:37:22'),(4,20,2,'第2次回访：客户关注价格与交付周期','2026-12-05','2026-12-02 09:37:22'),(5,1,4,'第1次回访：客户关注价格与交付周期','2026-12-05','2026-12-02 09:37:22'),(6,1,4,'第2次回访：客户关注价格与交付周期','2026-12-05','2026-12-02 09:37:22'),(7,2,4,'第1次回访：客户关注价格与交付周期','2026-12-05','2026-12-02 09:37:22'),(8,2,4,'第2次回访：客户关注价格与交付周期','2026-12-05','2026-12-02 09:37:22'),(9,3,4,'第1次回访：客户关注价格与交付周期','2026-12-05','2026-12-02 09:37:22'),(10,3,4,'第2次回访：客户关注价格与交付周期','2026-12-05','2026-12-02 09:37:22'),(11,4,4,'第1次回访：客户关注价格与交付周期','2026-12-05','2026-12-02 09:37:22'),(12,4,4,'第2次回访：客户关注价格与交付周期','2026-12-05','2026-12-02 09:37:22'),(13,5,4,'第1次回访：客户关注价格与交付周期','2026-12-05','2026-12-02 09:37:22'),(14,5,4,'第2次回访：客户关注价格与交付周期','2026-12-05','2026-12-02 09:37:22'),(15,6,4,'第1次回访：客户关注价格与交付周期','2026-12-05','2026-12-02 09:37:22'),(16,6,4,'第2次回访：客户关注价格与交付周期','2026-12-05','2026-12-02 09:37:22'),(17,7,4,'第1次回访：客户关注价格与交付周期','2026-12-05','2026-12-02 09:37:22'),(18,7,4,'第2次回访：客户关注价格与交付周期','2026-12-05','2026-12-02 09:37:22'),(19,8,4,'第1次回访：客户关注价格与交付周期','2026-12-05','2026-12-02 09:37:22'),(20,8,4,'第2次回访：客户关注价格与交付周期','2026-12-05','2026-12-02 09:37:22'),(21,9,4,'第1次回访：客户关注价格与交付周期','2026-12-05','2026-12-02 09:37:22'),(22,9,4,'第2次回访：客户关注价格与交付周期','2026-12-05','2026-12-02 09:37:22'),(23,10,4,'第1次回访：客户关注价格与交付周期','2026-12-05','2026-12-02 09:37:22'),(24,10,4,'第2次回访：客户关注价格与交付周期','2026-12-05','2026-12-02 09:37:22'),(25,11,4,'第1次回访：客户关注价格与交付周期','2026-12-05','2026-12-02 09:37:22'),(26,11,4,'第2次回访：客户关注价格与交付周期','2026-12-05','2026-12-02 09:37:22'),(27,12,4,'第1次回访：客户关注价格与交付周期','2026-12-05','2026-12-02 09:37:22'),(28,12,4,'第2次回访：客户关注价格与交付周期','2026-12-05','2026-12-02 09:37:22'),(29,13,5,'第1次回访：客户关注价格与交付周期','2026-12-05','2026-12-02 09:37:22'),(30,13,5,'第2次回访：客户关注价格与交付周期','2026-12-05','2026-12-02 09:37:22'),(31,14,5,'第1次回访：客户关注价格与交付周期','2026-12-05','2026-12-02 09:37:22'),(32,14,5,'第2次回访：客户关注价格与交付周期','2026-12-05','2026-12-02 09:37:22'),(33,15,5,'第1次回访：客户关注价格与交付周期','2026-12-05','2026-12-02 09:37:22'),(34,15,5,'第2次回访：客户关注价格与交付周期','2026-12-05','2026-12-02 09:37:22'),(35,16,5,'第1次回访：客户关注价格与交付周期','2026-12-05','2026-12-02 09:37:22'),(36,16,5,'第2次回访：客户关注价格与交付周期','2026-12-05','2026-12-02 09:37:22'),(37,17,5,'第1次回访：客户关注价格与交付周期','2026-12-05','2026-12-02 09:37:22'),(38,17,5,'第2次回访：客户关注价格与交付周期','2026-12-05','2026-12-02 09:37:22'),(39,18,5,'第1次回访：客户关注价格与交付周期','2026-12-05','2026-12-02 09:37:22'),(40,18,5,'第2次回访：客户关注价格与交付周期','2026-12-05','2026-12-02 09:37:22');
/*!40000 ALTER TABLE `follow_ups` ENABLE KEYS */;

--
-- Table structure for table `match_logs`
--

DROP TABLE IF EXISTS `match_logs`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `match_logs` (
  `id` int NOT NULL AUTO_INCREMENT,
  `demand_id` int NOT NULL,
  `matched` int NOT NULL DEFAULT '0',
  `duration_ms` int DEFAULT NULL,
  `degraded` tinyint NOT NULL DEFAULT '0',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=15 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `match_logs`
--

/*!40000 ALTER TABLE `match_logs` DISABLE KEYS */;
INSERT INTO `match_logs` VALUES (1,1,10,5,1,'2026-12-02 09:45:54'),(2,1,7,3,1,'2026-12-02 09:46:33'),(3,1,5,4,1,'2026-12-02 09:46:50'),(4,3,5,4,1,'2026-12-02 10:21:56'),(5,1,5,3,1,'2026-12-02 10:38:20'),(6,2,5,3,1,'2026-12-02 10:38:23'),(7,3,5,2,1,'2026-12-02 10:38:24'),(8,3,5,3,1,'2026-12-02 10:38:26'),(9,4,5,2,1,'2026-12-02 10:38:26'),(10,5,2,1,1,'2026-12-02 10:38:28'),(11,6,4,3,1,'2026-12-02 10:38:30'),(12,8,5,2,1,'2026-12-02 10:38:37'),(13,1,7,4,1,'2026-12-02 11:34:09'),(14,9,7,3,1,'2026-12-02 11:34:18');
/*!40000 ALTER TABLE `match_logs` ENABLE KEYS */;

--
-- Table structure for table `matches`
--

DROP TABLE IF EXISTS `matches`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `matches` (
  `id` int NOT NULL AUTO_INCREMENT,
  `demand_id` int NOT NULL,
  `resource_id` int NOT NULL,
  `score` decimal(5,2) NOT NULL,
  `reason` varchar(500) DEFAULT NULL,
  `breakdown` varchar(500) DEFAULT NULL,
  `degraded` tinyint NOT NULL DEFAULT '0',
  `status` varchar(20) NOT NULL DEFAULT '待确认',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_match` (`demand_id`,`resource_id`),
  KEY `idx_match_dem` (`demand_id`)
) ENGINE=InnoDB AUTO_INCREMENT=78 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `matches`
--

/*!40000 ALTER TABLE `matches` DISABLE KEYS */;
INSERT INTO `matches` VALUES (18,1,1,48.70,'品类一致（电芯 vs 电芯）；语义相关度 13%；区域跨省（需 广东／供 福建）；产能覆盖 100%；有效期覆盖；起订量未填；交期未填','cat=1.0 | sem=0.13333333333333333 | reg=0.3 | cap=1.0 | time=1.0 | moq=0.6 | lead=0.6',1,'待确认','2026-12-02 09:46:50'),(19,1,2,47.60,'品类一致（电芯 vs 电芯）；语义相关度 6%；区域跨省（需 广东／供 福建）；产能覆盖 100%；有效期覆盖；起订量未填；交期未填','cat=1.0 | sem=0.05555555555555555 | reg=0.3 | cap=1.0 | time=1.0 | moq=0.6 | lead=0.6',1,'待确认','2026-12-02 09:46:50'),(20,1,3,79.00,'品类一致（电芯 vs 电芯）；语义相关度 31%；区域同省（需 广东／供 广东）；产能覆盖 100%；有效期覆盖；起订量未填；交期未填','cat=1.0 | sem=0.3125 | reg=1.0 | cap=1.0 | time=1.0 | moq=0.6 | lead=0.6',1,'待确认','2026-12-02 09:46:50'),(21,1,4,56.00,'品类一致（电芯 vs 电芯）；语义相关度 10%；区域同省（需 广东／供 广东）；产能覆盖 100%；有效期覆盖；起订量未填；交期未填','cat=1.0 | sem=0.09523809523809523 | reg=1.0 | cap=1.0 | time=1.0 | moq=0.6 | lead=0.6',1,'待确认','2026-12-02 09:46:50'),(22,1,10,56.40,'品类一致（电芯 vs 电芯）；语义相关度 12%；区域同省（需 广东／供 广东）；产能覆盖 100%；有效期覆盖；起订量未填；交期未填','cat=1.0 | sem=0.11764705882352941 | reg=1.0 | cap=1.0 | time=1.0 | moq=0.6 | lead=0.6',1,'待确认','2026-12-02 09:46:50'),(23,3,1,47.00,'品类一致（电芯 vs 电芯）；语义相关度 7%；区域跨省（需 广东／供 福建）；产能覆盖 100%；有效期覆盖','cat=1.0 | sem=0.06666666666666667 | reg=0.3 | cap=1.0 | time=1.0',1,'待确认','2026-12-02 10:21:56'),(24,3,2,45.80,'品类一致（电芯 vs 电芯）；语义相关度 0%；区域跨省（需 广东／供 福建）；产能覆盖 100%；有效期覆盖','cat=1.0 | sem=0.0 | reg=0.3 | cap=1.0 | time=1.0',1,'待确认','2026-12-02 10:21:56'),(25,3,3,81.20,'品类一致（电芯 vs 电芯）；语义相关度 25%；区域同省（需 广东／供 广东）；产能覆盖 100%；有效期覆盖','cat=1.0 | sem=0.25 | reg=1.0 | cap=1.0 | time=1.0',1,'待确认','2026-12-02 10:21:56'),(26,3,4,57.30,'品类一致（电芯 vs 电芯）；语义相关度 6%；区域同省（需 广东／供 广东）；产能覆盖 100%；有效期覆盖','cat=1.0 | sem=0.05555555555555555 | reg=1.0 | cap=1.0 | time=1.0',1,'待确认','2026-12-02 10:21:56'),(27,3,10,57.40,'品类一致（电芯 vs 电芯）；语义相关度 6%；区域同省（需 广东／供 广东）；产能覆盖 100%；有效期覆盖','cat=1.0 | sem=0.058823529411764705 | reg=1.0 | cap=1.0 | time=1.0',1,'待确认','2026-12-02 10:21:56'),(33,2,1,48.20,'品类一致（电芯 vs 电芯）；语义相关度 13%；区域跨省（需 湖南／供 福建）；产能覆盖 100%；有效期覆盖','cat=1.0 | sem=0.13333333333333333 | reg=0.3 | cap=1.0 | time=1.0',1,'待确认','2026-12-02 10:38:23'),(34,2,2,45.80,'品类一致（电芯 vs 电芯）；语义相关度 0%；区域跨省（需 湖南／供 福建）；产能覆盖 100%；有效期覆盖','cat=1.0 | sem=0.0 | reg=0.3 | cap=1.0 | time=1.0',1,'待确认','2026-12-02 10:38:23'),(35,2,3,46.90,'品类一致（电芯 vs 电芯）；语义相关度 6%；区域跨省（需 湖南／供 广东）；产能覆盖 100%；有效期覆盖','cat=1.0 | sem=0.0625 | reg=0.3 | cap=1.0 | time=1.0',1,'待确认','2026-12-02 10:38:23'),(36,2,4,71.00,'品类一致（电芯 vs 电芯）；语义相关度 40%；区域跨省（需 湖南／供 广东）；产能覆盖 100%；有效期覆盖','cat=1.0 | sem=0.4 | reg=0.3 | cap=1.0 | time=1.0',1,'待确认','2026-12-02 10:38:23'),(37,2,10,43.70,'品类一致（电芯 vs 电芯）；语义相关度 12%；区域跨省（需 湖南／供 广东）；产能覆盖 62%；有效期覆盖','cat=1.0 | sem=0.11764705882352941 | reg=0.3 | cap=0.625 | time=1.0',1,'待确认','2026-12-02 10:38:23'),(48,4,3,31.50,'品类不一致（物流 vs 电芯）；语义相关度 0%；区域同省（需 广东／供 广东）；产能覆盖 80%；有效期覆盖','cat=0.0 | sem=0.0 | reg=1.0 | cap=0.8 | time=1.0',1,'待确认','2026-12-02 10:38:26'),(49,4,4,31.50,'品类不一致（物流 vs 电芯）；语义相关度 0%；区域同省（需 广东／供 广东）；产能覆盖 80%；有效期覆盖','cat=0.0 | sem=0.0 | reg=1.0 | cap=0.8 | time=1.0',1,'待确认','2026-12-02 10:38:26'),(50,4,7,72.20,'品类一致（物流 vs 物流）；语义相关度 19%；区域同省（需 广东／供 广东）；产能覆盖 50%；有效期覆盖','cat=1.0 | sem=0.1875 | reg=1.0 | cap=0.5 | time=1.0',1,'待确认','2026-12-02 10:38:26'),(51,4,8,40.10,'品类一致（物流 vs 物流）；语义相关度 0%；区域跨省（需 广东／供 浙江）；产能覆盖 50%；有效期覆盖','cat=1.0 | sem=0.0 | reg=0.3 | cap=0.5 | time=1.0',1,'待确认','2026-12-02 10:38:26'),(52,4,10,31.50,'品类不一致（物流 vs 电芯）；语义相关度 0%；区域同省（需 广东／供 广东）；产能覆盖 80%；有效期覆盖','cat=0.0 | sem=0.0 | reg=1.0 | cap=0.8 | time=1.0',1,'待确认','2026-12-02 10:38:26'),(53,5,7,41.60,'品类一致（物流 vs 物流）；语义相关度 8%；区域跨省（需 湖南／供 广东）；产能覆盖 50%；有效期覆盖','cat=1.0 | sem=0.07692307692307693 | reg=0.3 | cap=0.5 | time=1.0',1,'待确认','2026-12-02 10:38:28'),(54,5,8,41.60,'品类一致（物流 vs 物流）；语义相关度 8%；区域跨省（需 湖南／供 浙江）；产能覆盖 50%；有效期覆盖','cat=1.0 | sem=0.07692307692307693 | reg=0.3 | cap=0.5 | time=1.0',1,'待确认','2026-12-02 10:38:28'),(55,6,3,31.50,'品类不一致（渠道 vs 电芯）；语义相关度 0%；区域同省（需 广东／供 广东）；产能覆盖 80%；有效期覆盖','cat=0.0 | sem=0.0 | reg=1.0 | cap=0.8 | time=1.0',1,'待确认','2026-12-02 10:38:30'),(56,6,4,31.50,'品类不一致（渠道 vs 电芯）；语义相关度 0%；区域同省（需 广东／供 广东）；产能覆盖 80%；有效期覆盖','cat=0.0 | sem=0.0 | reg=1.0 | cap=0.8 | time=1.0',1,'待确认','2026-12-02 10:38:30'),(57,6,9,72.90,'品类一致（渠道 vs 渠道）；语义相关度 21%；区域同省（需 广东／供 广东）；产能覆盖 50%；有效期覆盖','cat=1.0 | sem=0.21428571428571427 | reg=1.0 | cap=0.5 | time=1.0',1,'待确认','2026-12-02 10:38:30'),(58,6,10,31.50,'品类不一致（渠道 vs 电芯）；语义相关度 0%；区域同省（需 广东／供 广东）；产能覆盖 80%；有效期覆盖','cat=0.0 | sem=0.0 | reg=1.0 | cap=0.8 | time=1.0',1,'待确认','2026-12-02 10:38:30'),(59,8,3,35.20,'品类不一致（材料 vs 电芯）；语义相关度 8%；区域同省（需 广东／供 广东）；产能覆盖 100%；有效期覆盖','cat=0.0 | sem=0.07692307692307693 | reg=1.0 | cap=1.0 | time=1.0',1,'待确认','2026-12-02 10:38:37'),(60,8,4,35.20,'品类不一致（材料 vs 电芯）；语义相关度 8%；区域同省（需 广东／供 广东）；产能覆盖 100%；有效期覆盖','cat=0.0 | sem=0.07692307692307693 | reg=1.0 | cap=1.0 | time=1.0',1,'待确认','2026-12-02 10:38:37'),(61,8,5,45.80,'品类一致（材料 vs 材料）；语义相关度 0%；区域跨省（需 广东／供 浙江）；产能覆盖 100%；有效期覆盖','cat=1.0 | sem=0.0 | reg=0.3 | cap=1.0 | time=1.0',1,'待确认','2026-12-02 10:38:37'),(62,8,6,68.70,'品类一致（材料 vs 材料）；语义相关度 31%；区域跨省（需 广东／供 福建）；产能覆盖 100%；有效期覆盖','cat=1.0 | sem=0.3076923076923077 | reg=0.3 | cap=1.0 | time=1.0',1,'待确认','2026-12-02 10:38:37'),(63,8,10,56.50,'品类不一致（材料 vs 电芯）；语义相关度 46%；区域同省（需 广东／供 广东）；产能覆盖 100%；有效期覆盖','cat=0.0 | sem=0.46153846153846156 | reg=1.0 | cap=1.0 | time=1.0',1,'待确认','2026-12-02 10:38:37'),(68,1,7,31.30,'品类不一致（电芯 vs 物流）；语义相关度 0%；区域同省（需 广东／供 广东）；产能覆盖 50%；有效期覆盖；起订量未填；交期未填','cat=0.0 | sem=0.0 | reg=1.0 | cap=0.5 | time=1.0 | moq=0.6 | lead=0.6',1,'待确认','2026-12-02 11:34:09'),(69,1,9,31.30,'品类不一致（电芯 vs 渠道）；语义相关度 0%；区域同省（需 广东／供 广东）；产能覆盖 50%；有效期覆盖；起订量未填；交期未填','cat=0.0 | sem=0.0 | reg=1.0 | cap=0.5 | time=1.0 | moq=0.6 | lead=0.6',1,'待确认','2026-12-02 11:34:09'),(71,9,1,30.00,'品类不一致（消费电子 vs 电芯）；语义相关度 13%；区域跨省（需 广东／供 福建）；产能覆盖 100%；有效期覆盖；起订量未填；交期未填','cat=0.0 | sem=0.13333333333333333 | reg=0.3 | cap=1.0 | time=1.0 | moq=0.6 | lead=0.6',1,'待确认','2026-12-02 11:34:18'),(72,9,3,36.80,'品类不一致（消费电子 vs 电芯）；语义相关度 6%；区域同省（需 广东／供 广东）；产能覆盖 100%；有效期覆盖；起订量未填；交期未填','cat=0.0 | sem=0.0625 | reg=1.0 | cap=1.0 | time=1.0 | moq=0.6 | lead=0.6',1,'待确认','2026-12-02 11:34:18'),(73,9,4,37.30,'品类不一致（消费电子 vs 电芯）；语义相关度 10%；区域同省（需 广东／供 广东）；产能覆盖 100%；有效期覆盖；起订量未填；交期未填','cat=0.0 | sem=0.09523809523809523 | reg=1.0 | cap=1.0 | time=1.0 | moq=0.6 | lead=0.6',1,'待确认','2026-12-02 11:34:18'),(74,9,7,31.30,'品类不一致（消费电子 vs 物流）；语义相关度 0%；区域同省（需 广东／供 广东）；产能覆盖 50%；有效期覆盖；起订量未填；交期未填','cat=0.0 | sem=0.0 | reg=1.0 | cap=0.5 | time=1.0 | moq=0.6 | lead=0.6',1,'待确认','2026-12-02 11:34:18'),(75,9,9,31.30,'品类不一致（消费电子 vs 渠道）；语义相关度 0%；区域同省（需 广东／供 广东）；产能覆盖 50%；有效期覆盖；起订量未填；交期未填','cat=0.0 | sem=0.0 | reg=1.0 | cap=0.5 | time=1.0 | moq=0.6 | lead=0.6',1,'待确认','2026-12-02 11:34:18'),(76,9,10,36.70,'品类不一致（消费电子 vs 电芯）；语义相关度 6%；区域同省（需 广东／供 广东）；产能覆盖 100%；有效期覆盖；起订量未填；交期未填','cat=0.0 | sem=0.058823529411764705 | reg=1.0 | cap=1.0 | time=1.0 | moq=0.6 | lead=0.6',1,'待确认','2026-12-02 11:34:18'),(77,9,11,86.00,'品类一致（消费电子 vs 消费电子）；语义相关度 30%；区域同省（需 广东／供 广东）；产能覆盖 100%；有效期覆盖；起订 500 件 ≤ 月需 800；交期 12 天 ≤ 剩余 39 天','cat=1.0 | sem=0.3 | reg=1.0 | cap=1.0 | time=1.0 | moq=1.0 | lead=1.0',1,'待确认','2026-12-02 11:34:18');
/*!40000 ALTER TABLE `matches` ENABLE KEYS */;

--
-- Table structure for table `messages`
--

DROP TABLE IF EXISTS `messages`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `messages` (
  `id` int NOT NULL AUTO_INCREMENT,
  `deal_id` int DEFAULT NULL,
  `from_user_id` int NOT NULL,
  `from_company_id` int DEFAULT NULL,
  `to_company_id` int DEFAULT NULL,
  `body` varchar(1000) NOT NULL,
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `read_at` datetime DEFAULT NULL,
  `conversation_id` int DEFAULT NULL,
  `msg_type` varchar(12) NOT NULL DEFAULT 'text',
  `ref_id` int DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_msg_deal` (`deal_id`,`created_at`),
  KEY `idx_msg_to` (`to_company_id`),
  KEY `idx_msg_conv` (`conversation_id`)
) ENGINE=InnoDB AUTO_INCREMENT=22 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `messages`
--

/*!40000 ALTER TABLE `messages` DISABLE KEYS */;
INSERT INTO `messages` VALUES (1,10,1,1,4,'你好，关于 800 片 PCB 的报价我们确认一下，能否 10 天内交货？','2026-12-02 17:32:59','2026-12-02 17:48:57',2,'text',NULL),(2,7,1,1,772,'你好，800 片 PCB 的订单能否 10 天内交货？','2026-12-02 17:33:05','2026-12-02 17:33:05',1,'text',NULL),(3,7,7,772,1,'可以，12 天交期，500 件起订，含打样。','2026-12-02 17:33:05','2026-12-02 17:33:06',1,'text',NULL),(4,7,1,1,772,'收到，那就按 12 天交期，明天寄样。','2026-12-02 17:33:54',NULL,1,'text',NULL),(5,14,1,1,54,'你好，我们是平台方，想了解 PCB 代工的小单能力。','2026-12-02 17:43:05',NULL,3,'text',NULL),(6,14,1,1,54,'测试消息','2026-12-02 17:43:14',NULL,3,'text',NULL),(7,7,1,1,772,'111','2026-12-02 17:43:20',NULL,1,'text',NULL),(8,7,1,1,772,'浏览器测试消息 17:43:25','2026-12-02 17:43:25',NULL,1,'text',NULL),(9,7,1,1,772,'修复后测试 17:43:43','2026-12-02 17:43:43',NULL,1,'text',NULL),(10,19,1,1,4,'你好','2026-12-03 15:28:39',NULL,4,'text',NULL),(11,NULL,11,4,NULL,'罗工，65W 这批现在到哪一步了？下周我们要排产。','2026-12-03 11:28:35','2026-12-03 16:29:55',5,'text',NULL),(12,NULL,9,772,NULL,'张经理您好，钻孔已完成 80％，12-05 出首件，首件确认后一周批量交付。','2026-12-03 11:38:35',NULL,5,'text',NULL),(13,NULL,10,772,NULL,'首件照片和电测报告我周五下午发您。','2026-12-03 11:48:35','2026-12-03 16:29:55',5,'text',NULL),(14,NULL,10,772,NULL,'合同 HT-2026-0001 ¥186 万 · 履行中','2026-12-03 11:53:35','2026-12-03 16:29:55',5,'contract',6),(15,NULL,11,4,NULL,'价格和交期没问题，麻烦首件多拍两张细节图。','2026-12-03 13:08:35','2026-12-03 16:29:55',5,'text',NULL),(16,NULL,9,772,NULL,'没问题，另外打样那单我们也在赶，12-05 前寄出。','2026-12-03 13:18:35',NULL,5,'text',NULL),(17,NULL,9,772,NULL,'周会：倍思 65W 按 12-20 交付倒排，打样插单需要我签字，王小虎盯一下。','2026-12-03 08:28:35',NULL,6,'text',NULL),(18,NULL,10,772,NULL,'收到，打样排产申请今天下班前提交。','2026-12-03 08:38:35',NULL,6,'text',NULL),(19,NULL,9,772,NULL,'南孚那边 BOM 今天确认，明天给客户报价。','2026-12-03 08:48:35',NULL,6,'text',NULL),(20,NULL,9,772,NULL,'李工您好，保护板 BOM 我们核对完发您确认，预计 12-06 给试产报价。','2026-12-02 15:28:35',NULL,7,'text',NULL),(21,NULL,10,772,NULL,'试产排期我同步在项目里了，12-12 可以上机。','2026-12-02 15:38:35',NULL,7,'text',NULL);
/*!40000 ALTER TABLE `messages` ENABLE KEYS */;

--
-- Table structure for table `opportunities`
--

DROP TABLE IF EXISTS `opportunities`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `opportunities` (
  `id` int NOT NULL AUTO_INCREMENT,
  `customer_id` int NOT NULL,
  `title` varchar(100) NOT NULL,
  `stage` varchar(20) NOT NULL DEFAULT '初次接触',
  `amount` decimal(12,2) NOT NULL DEFAULT '0.00',
  `owner_id` int NOT NULL,
  `approved` tinyint NOT NULL DEFAULT '0',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_opp_cust` (`customer_id`),
  KEY `idx_opp_owner` (`owner_id`)
) ENGINE=InnoDB AUTO_INCREMENT=13 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `opportunities`
--

/*!40000 ALTER TABLE `opportunities` DISABLE KEYS */;
INSERT INTO `opportunities` VALUES (1,19,'19商机','初次接触',50000.00,2,0,'2026-12-02 09:37:22'),(2,20,'20商机','需求确认',60000.00,2,0,'2026-12-02 09:37:22'),(3,1,'1商机','方案报价',70000.00,4,0,'2026-12-02 09:37:22'),(4,2,'2商机','合同签订',80000.00,4,0,'2026-12-02 09:37:22'),(5,3,'3商机','成交',90000.00,4,0,'2026-12-02 09:37:22'),(6,4,'4商机','初次接触',100000.00,4,0,'2026-12-02 09:37:22'),(7,5,'5商机','需求确认',110000.00,4,0,'2026-12-02 09:37:22'),(8,6,'6商机','方案报价',120000.00,4,0,'2026-12-02 09:37:22'),(9,7,'7商机','合同签订',130000.00,4,0,'2026-12-02 09:37:22'),(10,8,'8商机','成交',140000.00,4,0,'2026-12-02 09:37:22'),(11,9,'9商机','初次接触',150000.00,4,0,'2026-12-02 09:37:22'),(12,10,'10商机','需求确认',160000.00,4,0,'2026-12-02 09:37:22');
/*!40000 ALTER TABLE `opportunities` ENABLE KEYS */;

--
-- Table structure for table `opportunity_logs`
--

DROP TABLE IF EXISTS `opportunity_logs`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `opportunity_logs` (
  `id` int NOT NULL AUTO_INCREMENT,
  `opportunity_id` int NOT NULL,
  `from_stage` varchar(20) DEFAULT NULL,
  `to_stage` varchar(20) NOT NULL,
  `operator_id` int NOT NULL,
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `opportunity_logs`
--

/*!40000 ALTER TABLE `opportunity_logs` DISABLE KEYS */;
/*!40000 ALTER TABLE `opportunity_logs` ENABLE KEYS */;

--
-- Table structure for table `order_items`
--

DROP TABLE IF EXISTS `order_items`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `order_items` (
  `id` int NOT NULL AUTO_INCREMENT,
  `order_id` int NOT NULL,
  `product_id` int NOT NULL,
  `qty` int NOT NULL,
  `price` decimal(10,2) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_oi_order` (`order_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `order_items`
--

/*!40000 ALTER TABLE `order_items` DISABLE KEYS */;
/*!40000 ALTER TABLE `order_items` ENABLE KEYS */;

--
-- Table structure for table `orders`
--

DROP TABLE IF EXISTS `orders`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `orders` (
  `id` int NOT NULL AUTO_INCREMENT,
  `order_no` varchar(40) NOT NULL,
  `customer_id` int NOT NULL,
  `user_id` int NOT NULL,
  `total_amount` decimal(12,2) NOT NULL DEFAULT '0.00',
  `status` varchar(20) NOT NULL DEFAULT '待付款',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `order_no` (`order_no`),
  KEY `idx_ord_cust` (`customer_id`)
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `orders`
--

/*!40000 ALTER TABLE `orders` DISABLE KEYS */;
INSERT INTO `orders` VALUES (1,'SO202612001',19,2,9800.00,'待付款','2026-12-02 09:37:22'),(2,'SO202612002',20,2,19600.00,'已付款','2026-12-02 09:37:22'),(3,'SO202612003',1,4,29400.00,'已付款','2026-12-02 09:37:22'),(4,'SO202612004',2,4,9800.00,'已付款','2026-12-02 09:37:22'),(5,'SO202612005',3,4,19600.00,'待付款','2026-12-02 09:37:22'),(6,'SO202612006',4,4,29400.00,'已付款','2026-12-02 09:37:22'),(7,'SO202612007',5,4,9800.00,'已付款','2026-12-02 09:37:22'),(8,'SO202612008',6,4,19600.00,'已付款','2026-12-02 09:37:22'),(9,'SO202612009',7,4,29400.00,'待付款','2026-12-02 09:37:22'),(10,'SO202612010',8,4,9800.00,'已付款','2026-12-02 09:37:22');
/*!40000 ALTER TABLE `orders` ENABLE KEYS */;

--
-- Table structure for table `payments`
--

DROP TABLE IF EXISTS `payments`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `payments` (
  `id` int NOT NULL AUTO_INCREMENT,
  `order_id` int NOT NULL,
  `amount` decimal(12,2) NOT NULL,
  `paid_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `payments`
--

/*!40000 ALTER TABLE `payments` DISABLE KEYS */;
/*!40000 ALTER TABLE `payments` ENABLE KEYS */;

--
-- Table structure for table `payments_in`
--

DROP TABLE IF EXISTS `payments_in`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `payments_in` (
  `id` int NOT NULL AUTO_INCREMENT,
  `receivable_id` int NOT NULL,
  `amount` decimal(12,2) NOT NULL,
  `paid_at` date DEFAULT NULL,
  `note` varchar(200) DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_pay_rcv` (`receivable_id`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `payments_in`
--

/*!40000 ALTER TABLE `payments_in` DISABLE KEYS */;
INSERT INTO `payments_in` VALUES (1,1,3000000.00,'2026-12-02','首款 30%','2026-12-02 10:18:28'),(2,2,1000000.00,'2026-12-02','首款','2026-12-02 10:20:24'),(3,2,2000000.00,'2026-12-02','工作台登记','2026-12-02 10:31:05'),(4,3,100000.00,'2026-12-02','测试','2026-12-02 10:47:52');
/*!40000 ALTER TABLE `payments_in` ENABLE KEYS */;

--
-- Table structure for table `post_views`
--

DROP TABLE IF EXISTS `post_views`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `post_views` (
  `id` int NOT NULL AUTO_INCREMENT,
  `post_id` int NOT NULL,
  `user_id` int DEFAULT NULL,
  `ip` varchar(45) DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_pv_post` (`post_id`)
) ENGINE=InnoDB AUTO_INCREMENT=20 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `post_views`
--

/*!40000 ALTER TABLE `post_views` DISABLE KEYS */;
INSERT INTO `post_views` VALUES (1,1,NULL,NULL,'2026-12-02 10:53:21'),(2,1,NULL,NULL,'2026-12-02 10:53:57'),(3,13,1,NULL,'2026-12-02 11:25:13'),(4,13,1,NULL,'2026-12-02 11:25:16'),(5,10,1,NULL,'2026-12-02 17:29:44'),(6,11,1,NULL,'2026-12-02 17:29:48'),(7,11,1,NULL,'2026-12-02 17:29:56'),(8,7,NULL,NULL,'2026-12-02 17:32:24'),(9,7,1,NULL,'2026-12-02 17:32:35'),(10,13,1,NULL,'2026-12-02 17:32:43'),(11,8,1,NULL,'2026-12-02 17:36:00'),(12,13,1,NULL,'2026-12-02 17:46:36'),(13,13,1,NULL,'2026-12-02 17:46:52'),(14,13,1,NULL,'2026-12-02 17:47:00'),(15,13,1,NULL,'2026-12-02 17:47:09'),(16,3,1,NULL,'2026-12-02 17:48:48'),(17,17,1,NULL,'2026-12-03 15:30:30'),(18,19,1,NULL,'2026-12-03 15:30:59'),(19,17,1,NULL,'2026-12-03 15:31:10');
/*!40000 ALTER TABLE `post_views` ENABLE KEYS */;

--
-- Table structure for table `posts`
--

DROP TABLE IF EXISTS `posts`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `posts` (
  `id` int NOT NULL AUTO_INCREMENT,
  `type` varchar(10) NOT NULL DEFAULT '需求',
  `title` varchar(120) NOT NULL,
  `content` varchar(2000) DEFAULT NULL,
  `category` varchar(30) DEFAULT NULL,
  `region` varchar(30) DEFAULT NULL,
  `budget` varchar(40) DEFAULT NULL,
  `company_id` int DEFAULT NULL,
  `contact_name` varchar(30) DEFAULT NULL,
  `contact_phone` varchar(30) DEFAULT NULL,
  `contact_wechat` varchar(50) DEFAULT NULL,
  `status` varchar(10) NOT NULL DEFAULT '待审核',
  `views` int NOT NULL DEFAULT '0',
  `contacts` int NOT NULL DEFAULT '0',
  `created_by` int DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `expire_at` date DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_post_type` (`type`),
  KEY `idx_post_status` (`status`),
  KEY `idx_post_cat` (`category`)
) ENGINE=InnoDB AUTO_INCREMENT=21 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `posts`
--

/*!40000 ALTER TABLE `posts` DISABLE KEYS */;
INSERT INTO `posts` VALUES (1,'需求','求购 10000mAh 聚合物电芯，月需 30 万只','做磁吸充电宝，需要稳定供货的聚合物电芯，要求循环 500 次以上，支持打样。长期合作，可预付 30%。（本信息由平台代发，企业授权后展示真实联系方式）','电芯','广东','8-12 元/只',4,'平台运营',NULL,NULL,'已发布',118,2,NULL,'2026-12-02 10:52:43',NULL),(2,'需求','寻找注塑模具厂，做充电宝外壳（月 5 万套）','需要开模 + 注塑，ABS/PC 材质，表面处理哑光。希望是东莞/深圳本地厂，能配合改模。（本信息由平台代发，企业授权后展示真实联系方式）','模具','广东','面议',6,'平台运营',NULL,NULL,'已发布',91,9,NULL,'2026-12-02 10:52:43',NULL),(3,'需求','跨境物流：深圳→东南亚，双清包税','月出货 300 方，需要东南亚专线，海运 + 尾程派送，能提供清关资料。（本信息由平台代发，企业授权后展示真实联系方式）','物流','广东','8-15 万/月',5,'平台运营',NULL,NULL,'已发布',98,2,NULL,'2026-12-02 10:52:43',NULL),(4,'需求','求代工厂：小批量试产 500 台','新产品试产，500 台起，后续可能放量到 5000 台/月。需要能配合小单的工厂。（本信息由平台代发，企业授权后展示真实联系方式）','代工','广东','面议',4,'平台运营',NULL,NULL,'已发布',195,9,NULL,'2026-12-02 10:52:43',NULL),(5,'需求','找包装厂：彩盒 + 说明书，月 2 万套','彩盒四色印刷，带烫金，配中英文说明书。需要能开版打样的。（本信息由平台代发，企业授权后展示真实联系方式）','包装','广东','3-5 元/套',177,'平台运营',NULL,NULL,'已发布',55,6,NULL,'2026-12-02 10:52:43',NULL),(6,'需求','寻光伏接线盒供应商（月 10 万套）','用于分布式光伏组件，需要 TUV 认证，IP68。（本信息由平台代发，企业授权后展示真实联系方式）','光伏','江苏','面议',123,'平台运营',NULL,NULL,'已发布',52,5,NULL,'2026-12-02 10:52:43',NULL),(7,'需求','找汽配压铸厂：铝合金支架，年 50 万件','需要 IATF16949，能提供材质报告。宁波/台州优先。（本信息由平台代发，企业授权后展示真实联系方式）','汽配','浙江','15-20 元/件',207,'平台运营',NULL,NULL,'已发布',148,0,NULL,'2026-12-02 10:52:43',NULL),(8,'需求','小程序开发商：门店预约系统','10 家门店，需要预约 + 会员 + 储值，预算 5 万内，2 个月内交付。（本信息由平台代发，企业授权后展示真实联系方式）','软件','广东','3-5 万',54,'平台运营',NULL,NULL,'已发布',38,10,NULL,'2026-12-02 10:52:43',NULL),(9,'广告','深圳华强北 · 电子元器件一站式配单','电阻电容、连接器、MCU 现货，支持小批量配单，当天发货。档口直供，价格可谈。（本信息由平台代发，企业授权后展示真实联系方式）','电子','广东','',4,'平台运营',NULL,NULL,'已发布',93,6,NULL,'2026-12-02 10:52:43',NULL),(10,'广告','东莞注塑模具厂 · 接小单快反','50 台注塑机，最快 7 天出模。支持 500 件起订，免费打样。（本信息由平台代发，企业授权后展示真实联系方式）','模具','广东','',128,'平台运营',NULL,NULL,'已发布',95,4,NULL,'2026-12-02 10:52:43',NULL),(11,'广告','义乌小商品 · 饰品批发一件代发','耳饰、项链、发饰，3000+ SKU，支持一件代发，跨境小包 48 小时出仓。（本信息由平台代发，企业授权后展示真实联系方式）','小商品','浙江','',56,'平台运营',NULL,NULL,'已发布',227,3,NULL,'2026-12-02 10:52:43',NULL),(12,'广告','跨境物流 · 东南亚专线 首重 9.9','深圳仓直发，马来西亚/泰国/越南 5-7 天，双清包税，可代贴标。（本信息由平台代发，企业授权后展示真实联系方式）','物流','广东','',129,'平台运营',NULL,NULL,'已发布',41,1,NULL,'2026-12-02 10:52:43',NULL),(13,'需求','求购充电宝外壳，月需 5 万套，可小批试产','ABS 材质，哑光处理，需开模（本信息由平台代发，企业授权后展示真实联系方式）','模具','广东','面议',4,'平台运营',NULL,NULL,'已发布',7,4,4,'2026-12-02 10:53:57',NULL),(14,'广告','佛山五金冲压厂接小单，3 天出样','16-200 吨冲床，支持 500 件起订，可代开模','五金','广东','',771,'陈志强','13912345678',NULL,'已关闭',0,0,6,'2026-12-02 10:58:12',NULL),(15,'需求','求购聚合物电芯 月需30万只',NULL,'电芯','广东','8-12元/只',1,NULL,NULL,NULL,'已发布',0,0,1,'2026-12-02 17:56:08',NULL),(16,'广告','PCB 贴片代工 500 片起订',NULL,'代工','广东','',1,NULL,NULL,NULL,'已发布',0,0,1,'2026-12-02 17:56:08',NULL),(17,'需求','找包装厂做彩盒','四色印刷带烫金','包装','广东','3-5元/套',1,NULL,NULL,NULL,'已发布',2,0,1,'2026-12-02 17:56:08',NULL),(18,'广告','义乌饰品一件代发','3000+SKU 48小时出仓','小商品','浙江',NULL,1,NULL,NULL,NULL,'已发布',0,0,1,'2026-12-02 17:56:08',NULL),(19,'需求','求汽配压铸件','铝合金支架 年50万件','汽配','浙江','15-20元/件',1,NULL,NULL,NULL,'已发布',1,0,1,'2026-12-02 17:56:08',NULL);
/*!40000 ALTER TABLE `posts` ENABLE KEYS */;

--
-- Table structure for table `products`
--

DROP TABLE IF EXISTS `products`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `products` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(100) NOT NULL,
  `price` decimal(10,2) NOT NULL,
  `stock` int NOT NULL DEFAULT '0',
  `category` varchar(50) DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `products`
--

/*!40000 ALTER TABLE `products` DISABLE KEYS */;
INSERT INTO `products` VALUES (1,'标准版授权',9800.00,1000,'软件'),(2,'专业版授权',29800.00,500,'软件'),(3,'实施服务包',15000.00,100,'服务'),(4,'年度运维',12000.00,300,'服务'),(5,'培训课程',5000.00,200,'培训'),(6,'定制开发',50000.00,50,'服务');
/*!40000 ALTER TABLE `products` ENABLE KEYS */;

--
-- Table structure for table `project_members`
--

DROP TABLE IF EXISTS `project_members`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `project_members` (
  `id` int NOT NULL AUTO_INCREMENT,
  `project_id` int NOT NULL,
  `user_id` int NOT NULL,
  `role` varchar(20) NOT NULL DEFAULT '成员',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_pm` (`project_id`,`user_id`),
  KEY `idx_pm_user` (`user_id`)
) ENGINE=InnoDB AUTO_INCREMENT=25 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `project_members`
--

/*!40000 ALTER TABLE `project_members` DISABLE KEYS */;
INSERT INTO `project_members` VALUES (1,1,9,'成员','2026-12-03 16:28:17'),(2,1,10,'成员','2026-12-03 16:28:17'),(3,2,9,'成员','2026-12-03 16:28:17'),(4,2,10,'成员','2026-12-03 16:28:17'),(5,3,9,'成员','2026-12-03 16:28:17'),(6,3,10,'成员','2026-12-03 16:28:17');
/*!40000 ALTER TABLE `project_members` ENABLE KEYS */;

--
-- Table structure for table `projects`
--

DROP TABLE IF EXISTS `projects`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `projects` (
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
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `projects`
--

/*!40000 ALTER TABLE `projects` DISABLE KEYS */;
INSERT INTO `projects` VALUES (1,772,4,6,'倍思 65W 氮化镓充电器 PCB 批量供货','批量生产','进行中',9,'2026-11-20','2026-12-20',72,'正常','8 层板，月供 30 万片，首件已确认',NULL,'2026-12-03 16:28:17','2026-12-03 16:28:17'),(2,772,4,7,'倍思磁吸充电宝 PCB 打样验证','打样','进行中',10,'2026-11-25','2026-12-08',45,'风险','4 层软硬结合板，客户要求 12-05 前寄样',NULL,'2026-12-03 16:28:17','2026-12-03 16:28:17'),(3,772,1,8,'南孚电池保护板 PCB 试产','需求确认','进行中',9,'2026-12-01','2026-12-28',15,'正常','保护板小批量试产，等客户确认 BOM',NULL,'2026-12-03 16:28:17','2026-12-03 16:28:17');
/*!40000 ALTER TABLE `projects` ENABLE KEYS */;

--
-- Table structure for table `quotes`
--

DROP TABLE IF EXISTS `quotes`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `quotes` (
  `id` int NOT NULL AUTO_INCREMENT,
  `demand_id` int NOT NULL,
  `supplier_company_id` int NOT NULL,
  `user_id` int DEFAULT NULL,
  `unit_price` decimal(12,2) NOT NULL,
  `unit` varchar(10) DEFAULT '件',
  `moq_qty` int DEFAULT NULL,
  `lead_days` int DEFAULT NULL,
  `payment_terms` varchar(50) DEFAULT NULL,
  `valid_days` int DEFAULT '30',
  `note` varchar(300) DEFAULT NULL,
  `status` varchar(10) NOT NULL DEFAULT '待选',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_quote` (`demand_id`,`supplier_company_id`),
  KEY `idx_quote_demand` (`demand_id`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `quotes`
--

/*!40000 ALTER TABLE `quotes` DISABLE KEYS */;
INSERT INTO `quotes` VALUES (1,9,1,1,2.80,'片',500,12,'预付30%',30,'含打样，双面板','已选中','2026-12-02 11:41:44'),(2,9,771,6,2.20,'片',2000,20,'月结30天',15,'大批量价，起订2000','未选中','2026-12-02 11:41:44');
/*!40000 ALTER TABLE `quotes` ENABLE KEYS */;

--
-- Table structure for table `receivables`
--

DROP TABLE IF EXISTS `receivables`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `receivables` (
  `id` int NOT NULL AUTO_INCREMENT,
  `contract_id` int NOT NULL,
  `amount_due` decimal(12,2) NOT NULL,
  `amount_paid` decimal(12,2) NOT NULL DEFAULT '0.00',
  `due_date` date DEFAULT NULL,
  `status` varchar(20) NOT NULL DEFAULT '未收',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_rcv_contract` (`contract_id`),
  KEY `idx_rcv_status` (`status`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `receivables`
--

/*!40000 ALTER TABLE `receivables` DISABLE KEYS */;
INSERT INTO `receivables` VALUES (1,1,8000000.00,3000000.00,'2027-01-15','部分','2026-12-02 10:18:28'),(2,2,3000000.00,3000000.00,'2026-11-15','已收','2026-12-02 10:18:28'),(3,3,500000.00,100000.00,'2027-02-28','部分','2026-12-02 10:21:56'),(4,4,2240.00,0.00,'2026-12-02','未收','2026-12-02 11:42:10');
/*!40000 ALTER TABLE `receivables` ENABLE KEYS */;

--
-- Table structure for table `reports`
--

DROP TABLE IF EXISTS `reports`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `reports` (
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
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `reports`
--

/*!40000 ALTER TABLE `reports` DISABLE KEYS */;
INSERT INTO `reports` VALUES (1,10,1,'进度','钻孔完成 80％，电测下周一开始，风险可控',60,'2026-11-30 16:28:29',9,'注意首件确认时间','2026-12-01 16:28:29'),(2,10,2,'进度','打样完成 45％，客户催 12-05 寄样，已协调产线插单',45,'2026-12-02 16:28:29',NULL,NULL,NULL),(3,10,NULL,'日报','上午跟进倍思打样，下午整理南孚 BOM 差异清单；卡点：打样排产插单需审批',NULL,'2026-12-03 10:28:29',NULL,NULL,NULL),(4,9,1,'进度','批量供货进度 72％，客户首件确认 12-15 前完成',72,'2026-12-03 08:28:29',NULL,NULL,NULL);
/*!40000 ALTER TABLE `reports` ENABLE KEYS */;

--
-- Table structure for table `resources`
--

DROP TABLE IF EXISTS `resources`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `resources` (
  `id` int NOT NULL AUTO_INCREMENT,
  `company_id` int NOT NULL,
  `category` varchar(30) NOT NULL,
  `title` varchar(100) NOT NULL,
  `description` varchar(500) DEFAULT NULL,
  `capacity` varchar(60) DEFAULT NULL,
  `monthly_qty` int DEFAULT NULL,
  `unit` varchar(10) DEFAULT NULL,
  `region` varchar(30) DEFAULT NULL,
  `valid_until` date DEFAULT NULL,
  `status` varchar(20) NOT NULL DEFAULT '在供',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_res_cat` (`category`),
  KEY `idx_res_comp` (`company_id`)
) ENGINE=InnoDB AUTO_INCREMENT=12 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `resources`
--

/*!40000 ALTER TABLE `resources` DISABLE KEYS */;
INSERT INTO `resources` VALUES (1,1,'电芯','碱性电池电芯产能','5 号/7 号碱性电芯，月产能 5000 万只','5000 万只/月',50000000,'只','福建','2027-06-30','在供','2026-12-02 09:45:17'),(2,1,'电芯','锂锰扣式电池','CR2032 等扣式电池，月产能 800 万只','800 万只/月',8000000,'只','福建','2027-06-30','在供','2026-12-02 09:45:17'),(3,2,'电芯','聚合物锂电池','消费类聚合物电芯，月产能 300 万只','300 万只/月',3000000,'只','广东','2027-12-31','在供','2026-12-02 09:45:17'),(4,3,'电芯','圆柱锂电池','18650/21700 圆柱电芯，月产能 2000 万只','2000 万只/月',20000000,'只','广东','2027-12-31','在供','2026-12-02 09:45:17'),(5,7,'材料','三元前驱体','NCM811 前驱体，月产能 1 万吨','1 万吨/月',10000,'吨','浙江','2027-09-30','在供','2026-12-02 09:45:17'),(6,8,'材料','钴酸锂正极材料','4.45V 高压钴酸锂，月产能 3000 吨','3000 吨/月',3000,'吨','福建','2027-09-30','在供','2026-12-02 09:45:17'),(7,9,'物流','跨境仓配一体化','东南亚/欧洲专线，含清关','不限',NULL,'','广东','2027-06-30','在供','2026-12-02 09:45:17'),(8,10,'物流','港口集装箱出运','宁波港直航欧洲/中东','不限',NULL,'','浙江','2027-06-30','在供','2026-12-02 09:45:17'),(9,4,'渠道','电商代运营','天猫/京东/抖音旗舰店代运营','不限',NULL,'','广东','2027-03-31','在供','2026-12-02 09:45:17'),(10,11,'电芯','储能电芯','280Ah 磷酸铁锂储能电芯，月产能 50 万只','50 万只/月',500000,'只','广东','2027-12-31','在供','2026-12-02 09:45:17'),(11,772,'消费电子','PCB 线路板代工（SMT 贴片 + PCBA）','双面/多层板，支持小批量试产，可代工组装','月产 30 万片',300000,NULL,'广东','2027-06-30','在供','2026-12-02 11:34:17');
/*!40000 ALTER TABLE `resources` ENABLE KEYS */;

--
-- Table structure for table `roles`
--

DROP TABLE IF EXISTS `roles`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `roles` (
  `id` int NOT NULL AUTO_INCREMENT,
  `code` varchar(20) NOT NULL,
  `name` varchar(50) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `code` (`code`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `roles`
--

/*!40000 ALTER TABLE `roles` DISABLE KEYS */;
INSERT INTO `roles` VALUES (1,'admin','超级管理员'),(2,'manager','部门经理'),(3,'sales','销售专员');
/*!40000 ALTER TABLE `roles` ENABLE KEYS */;

--
-- Table structure for table `search_intents`
--

DROP TABLE IF EXISTS `search_intents`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `search_intents` (
  `id` int NOT NULL AUTO_INCREMENT,
  `phrase` varchar(30) NOT NULL,
  `tags` varchar(200) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `phrase` (`phrase`)
) ENGINE=InnoDB AUTO_INCREMENT=21 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `search_intents`
--

/*!40000 ALTER TABLE `search_intents` DISABLE KEYS */;
INSERT INTO `search_intents` VALUES (1,'充电宝','电池,消费电子,电芯'),(2,'移动电源','电池,消费电子'),(3,'电动车','汽车,新能源,整车'),(4,'造车','汽车,整车'),(5,'光伏','光伏,新能源,材料'),(6,'储能','储能,电池,新能源'),(7,'锂电','电池,锂电,电芯'),(8,'正极','材料,正极'),(9,'出海','跨境,外贸,出海'),(10,'跨境电商','跨境,电商,外贸'),(11,'快递','物流,快递'),(12,'仓储','物流,仓储'),(13,'代工','消费电子,代工,制造'),(14,'面板','显示,制造'),(15,'家电','家电,制造'),(16,'无人机','无人机,消费电子'),(17,'机器人','机器人,自动化,制造'),(18,'工程机械','工程机械,装备,制造'),(19,'服装','服装,品牌,电商'),(20,'食品','食品,消费,零售');
/*!40000 ALTER TABLE `search_intents` ENABLE KEYS */;

--
-- Table structure for table `search_synonyms`
--

DROP TABLE IF EXISTS `search_synonyms`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `search_synonyms` (
  `id` int NOT NULL AUTO_INCREMENT,
  `word` varchar(30) NOT NULL,
  `synonym` varchar(30) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_syn` (`word`,`synonym`),
  KEY `idx_syn_word` (`word`)
) ENGINE=InnoDB AUTO_INCREMENT=30 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `search_synonyms`
--

/*!40000 ALTER TABLE `search_synonyms` DISABLE KEYS */;
INSERT INTO `search_synonyms` VALUES (25,'3C','消费电子'),(23,'互联网','科技'),(20,'仓储','物流'),(8,'储能','电池'),(10,'光伏','新能源'),(17,'出海','跨境'),(26,'制造','工业'),(15,'外贸','跨境'),(27,'工业','制造'),(28,'广州','广汽'),(19,'快递','物流'),(24,'手机','消费电子'),(22,'技术','科技'),(2,'整车','汽车'),(9,'新能源','光伏'),(3,'新能源汽车','新能源'),(1,'汽车','整车'),(29,'深圳','比亚迪'),(18,'物流','快递'),(11,'电商','网购'),(13,'电商','零售'),(4,'电池','电芯'),(5,'电芯','电池'),(21,'科技','技术'),(12,'网购','电商'),(16,'跨境','外贸'),(6,'锂电','电池'),(7,'锂电池','电池'),(14,'零售','电商');
/*!40000 ALTER TABLE `search_synonyms` ENABLE KEYS */;

--
-- Table structure for table `tags`
--

DROP TABLE IF EXISTS `tags`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `tags` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(30) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `tags`
--

/*!40000 ALTER TABLE `tags` DISABLE KEYS */;
INSERT INTO `tags` VALUES (3,'待激活'),(5,'新客户'),(2,'活跃'),(4,'流失预警'),(1,'高价值');
/*!40000 ALTER TABLE `tags` ENABLE KEYS */;

--
-- Table structure for table `tasks`
--

DROP TABLE IF EXISTS `tasks`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `tasks` (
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
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `tasks`
--

/*!40000 ALTER TABLE `tasks` DISABLE KEYS */;
INSERT INTO `tasks` VALUES (1,1,'覆铜板备料',NULL,10,9,'已完成','中','2026-11-28',100,'2026-12-03 16:28:17',NULL),(2,1,'钻孔工序',NULL,10,9,'进行中','中','2026-12-05',80,'2026-12-03 16:28:17',NULL),(3,1,'电测与首件报告',NULL,10,9,'待开始','中','2026-12-10',0,'2026-12-03 16:28:17',NULL),(4,1,'客户首件确认',NULL,9,9,'待开始','中','2026-12-15',0,'2026-12-03 16:28:17',NULL),(5,1,'批量交付排产',NULL,9,9,'待开始','中','2026-12-18',0,'2026-12-03 16:28:18',NULL),(6,2,'打样确认',NULL,10,9,'进行中','高','2026-12-05',50,'2026-12-03 16:28:18',NULL),(7,2,'包装与寄样',NULL,10,9,'待开始','中','2026-12-07',0,'2026-12-03 16:28:18',NULL),(8,3,'需求澄清会',NULL,9,9,'已完成','中','2026-12-02',100,'2026-12-03 16:28:18',NULL),(9,3,'方案与报价',NULL,9,9,'进行中','中','2026-12-06',30,'2026-12-03 16:28:18',NULL),(10,3,'试产排期',NULL,10,9,'待开始','中','2026-12-12',0,'2026-12-03 16:28:18',NULL);
/*!40000 ALTER TABLE `tasks` ENABLE KEYS */;

--
-- Table structure for table `users`
--

DROP TABLE IF EXISTS `users`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `users` (
  `id` int NOT NULL AUTO_INCREMENT,
  `username` varchar(50) NOT NULL,
  `password_hash` varchar(100) NOT NULL,
  `real_name` varchar(50) NOT NULL,
  `role_code` varchar(20) NOT NULL,
  `department_id` int DEFAULT NULL,
  `is_active` tinyint NOT NULL DEFAULT '1',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `company_id` int DEFAULT NULL,
  `company_role` varchar(10) NOT NULL DEFAULT 'member',
  `perms` varchar(200) DEFAULT NULL,
  `is_owner` tinyint NOT NULL DEFAULT '0',
  `email` varchar(100) DEFAULT NULL,
  `position` varchar(30) DEFAULT NULL,
  `account_type` varchar(10) NOT NULL DEFAULT 'worker' COMMENT 'worker/customer',
  `supervisor_id` int DEFAULT NULL COMMENT '上级用户 id',
  `dept_name` varchar(50) DEFAULT NULL,
  `ui_prefs` varchar(500) DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `username` (`username`),
  KEY `idx_users_dept` (`department_id`),
  KEY `idx_users_super` (`supervisor_id`)
) ENGINE=InnoDB AUTO_INCREMENT=12 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `users`
--

/*!40000 ALTER TABLE `users` DISABLE KEYS */;
INSERT INTO `users` VALUES (1,'admin','$2b$12$nDHYTbS5BWaBqMLt431poOgQJiB4PomURO9nnDBNiY39oiGmzEVAS','系统管理员','admin',NULL,1,'2026-12-02 09:37:21',1,'member',NULL,0,NULL,NULL,'worker',NULL,NULL,NULL),(2,'manager01','$2b$12$0GgZa6fFcRWP3VI.mcDzg.DwLPOD.T09IXMhPqEqUGPZJO2UoAnly','李经理','manager',1,1,'2026-12-02 09:37:22',2,'owner','view,edit_company,publish,view_finance,manage_member',1,NULL,NULL,'worker',NULL,NULL,NULL),(3,'manager02','$2b$12$NuKTbzmsWVFDNgTBZBrNceA.W75L4vGy11qRYxHoa.AOulOGcKM..','王经理','manager',2,1,'2026-12-02 09:37:22',NULL,'member',NULL,0,NULL,NULL,'worker',NULL,NULL,NULL),(4,'sales01','$2b$12$Gv.tdjbNBYdTEcfSsJ88/eiIiCAYx62/s3ccAfQ7zsWPSlLLfLy4a','张三','sales',1,1,'2026-12-02 09:37:22',4,'owner','view,edit_company,publish,view_finance,manage_member',1,NULL,NULL,'worker',NULL,NULL,NULL),(5,'sales02','$2b$12$KI8hd1m.3N4/kFcL3hF2EuFXM2LayDGpT3d1YFar./aV.7A9eWCkK','李四','sales',1,1,'2026-12-02 09:37:22',5,'owner','view,edit_company,publish,view_finance,manage_member',1,NULL,NULL,'worker',NULL,NULL,NULL),(6,'13912345678','$2b$12$B/Unk/DDGtyfI6rtWbzNre.YCtMNBhsfDu16EaiNBrDcIWatV2k5W','陈志强','sales',NULL,1,'2026-12-02 10:58:12',771,'owner','view,edit_company,publish,view_finance,manage_member',1,NULL,NULL,'worker',NULL,NULL,NULL),(7,'13600001234','$2b$12$/1x5vX.tRH3U15y2weLTl.myHsbSPSYTD/1Op6stKRYOBwUAOxo2u','罗峰','sales',NULL,1,'2026-12-02 11:08:24',772,'owner','view,edit_company,publish,view_finance,manage_member',1,NULL,NULL,'worker',NULL,NULL,NULL),(8,'13511112222','$2b$12$ePZZo4yJV8gMHOxpuST2xe1FBZ/qKb8Q4TADBJxVlp5gRyUafrAsO','王小虎（采购）','sales',NULL,1,'2026-12-02 11:17:56',772,'member','view,publish',0,'wxh@example.com',NULL,'worker',NULL,NULL,NULL),(9,'boss01','$2b$12$eu1VF5lWj/t4BWIQl10tvO75PyWTsTK2OfwBMTL1ek8820fhBsMna','罗峰','manager',NULL,1,'2026-12-03 16:28:17',772,'owner','view,edit_company,publish,view_finance,manage_member',1,NULL,'部门经理','worker',NULL,'交付部',NULL),(10,'staff01','$2b$12$Nm59o86yfFSy6WgEFmj4h.yJp4i6nVIfl6i5zSNdPGhmtRfUmXyzW','王小虎','sales',NULL,1,'2026-12-03 16:28:17',772,'member','view,publish',0,NULL,'跟单工程师','worker',9,'交付部',NULL),(11,'client01','$2b$12$mHwav.h5FU1qUYT5DVaFJu.M80NBxyRM5X.IRneJhgfuU9KYpoVZa','张三','sales',NULL,1,'2026-12-03 16:28:17',4,'member','view',0,NULL,'采购经理','customer',NULL,'采购部',NULL);
/*!40000 ALTER TABLE `users` ENABLE KEYS */;

--
-- Table structure for table `verify_codes`
--

DROP TABLE IF EXISTS `verify_codes`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `verify_codes` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `method` varchar(10) NOT NULL,
  `code` varchar(8) NOT NULL,
  `used` tinyint NOT NULL DEFAULT '0',
  `expires_at` datetime NOT NULL,
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_vc_user` (`user_id`,`method`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `verify_codes`
--

/*!40000 ALTER TABLE `verify_codes` DISABLE KEYS */;
INSERT INTO `verify_codes` VALUES (1,7,'phone','571606',1,'2026-12-02 18:26:56','2026-12-02 18:16:55'),(2,7,'phone','757397',1,'2026-12-02 18:26:56','2026-12-02 18:16:56'),(3,7,'phone','118199',1,'2026-12-02 18:27:38','2026-12-02 18:17:38');
/*!40000 ALTER TABLE `verify_codes` ENABLE KEYS */;

--
-- Table structure for table `verify_tickets`
--

DROP TABLE IF EXISTS `verify_tickets`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `verify_tickets` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `ticket` varchar(80) NOT NULL,
  `method` varchar(10) NOT NULL,
  `used` tinyint NOT NULL DEFAULT '0',
  `expires_at` datetime NOT NULL,
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_vt_ticket` (`ticket`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `verify_tickets`
--

/*!40000 ALTER TABLE `verify_tickets` DISABLE KEYS */;
INSERT INTO `verify_tickets` VALUES (1,7,'ctkabpAW_hMXlQP1crRpslU4uZPPZY--','phone',1,'2026-12-02 18:31:56','2026-12-02 18:16:55'),(2,7,'GK72cOlBLZXeII-tCYSPb5LbDZmEqCLA','company',0,'2026-12-02 18:31:56','2026-12-02 18:16:56'),(3,7,'RoRBZcvozNr509u5JOdF0UKmXqu2I4v0','phone',1,'2026-12-02 18:31:56','2026-12-02 18:16:56'),(4,7,'W9hF52614tZxssuRp6h_KOZlsldn7pVV','phone',0,'2026-12-02 18:32:40','2026-12-02 18:17:39');
/*!40000 ALTER TABLE `verify_tickets` ENABLE KEYS */;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-12-03 16:39:52
