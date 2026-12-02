# 项目一 · 面向客户赋能平台的智能体开发

《基于Python的AI实践》课程项目（华为ICT学院）。

## 环境
- Python 3.12.10 · Node v24 · MySQL 8.0.25（本机免安装版）
- 后端 FastAPI · 前端 Vue3 + Vite · 数据库 `customer_enable`

## 启动前提
1. 启动 MySQL（本机为免安装版，无 Windows 服务）：
   `E:\MySQL\start-mysql.bat`
2. 复制 `.env.example` 为 `.env`，按需填写真实值

## 目录
- `backend/` 后端（FastAPI 分层：api / core / models / schemas / services）
- `frontend/` 前端（Vue3 + Vite）
- `db/` 建表、种子数据、校验脚本
- `docs/` 文档工作副本（研发期一律 Markdown）
- `scripts/` 环境与数据库脚本
- `tests/` 测试
- `交付物/` 最终 Word/PPT/XLSX

## 状态
- [x] 步骤1 环境自检 → `docs/00-环境检查报告.md`
- [x] 步骤2 项目初始化 → 本骨架
- [ ] 步骤3~15 见 `docs/`
## 数据真实性说明

- 企业名称 / 行业 / 地区：**真实**（公开信息），共 210 家
- 联系方式、规模、注册资本：**未采集**，页面显示"未标注"，不编造
- 资源 / 需求 / 合同 / 应收：**教学演示数据**，工作台带"演示数据"标签
- 需求墙帖子：无企业授权时联系方式为空，由平台代撮合

详见 `docs/02-项目需求规格说明书.md` 第 10 节。