# project-context.md — 项目宪法（每一步都必须带上）

> 基线只增不改。要换选型，先改本文件，再让 AI 按新基线调整。

## 1. 项目
- 名称：项目一 · 面向客户赋能平台的智能体开发
- 课程：《基于Python的AI实践》（华为ICT学院）
- 工作目录：`E:\通用文件夹\学习文件\2026.9-2027.2\实践课\project1`

## 2. 技术栈锁定
| 层 | 选型 | 版本要求 |
|---|---|---|
| 后端 | FastAPI + Uvicorn | Python 3.12 |
| ORM | SQLAlchemy 2.x | — |
| 校验 | Pydantic 2.x | — |
| 数据库 | MySQL 8（本机 8.0.25，端口 3306） | 库名 `customer_enable` |
| 驱动 | PyMySQL（不用 mysqlclient） | — |
| 认证 | 自签 token（标准库 hmac 加签）+ passlib + bcrypt | 禁止引入 python-jose |
| 前端 | Vue 3 + Vite + Element Plus + Pinia + Axios | Node 24 |
| 大模型 | DeepSeek `deepseek-chat`（OpenAI 兼容接口） | Key 只放 `.env` |

## 3. 目录结构（不得改动）
```
backend/app/{api,core,models,schemas,services}
frontend/src
db/{01_schema.sql,02_seed.sql,03_verify.sql}
docs/{templates,00-环境检查报告.md,...}
scripts/{setup_env.ps1,init_db.py,build_docx.py}
tests/
交付物/
```

## 4. 端口与地址
- 后端 `http://127.0.0.1:8000`（/docs 可访问）
- 前端 `http://127.0.0.1:5173`
- 数据库 `127.0.0.1:3306`

## 5. 测试账号
| 账号 | 角色 | 数据范围 |
|---|---|---|
| admin | 超级管理员 | 全量 |
| manager01 / manager02 | 部门经理 | 本部门 |
| sales01 / sales02 | 销售专员 | 仅本人名下客户 |

密码规则：`Xxx@123`（如 `Sales01@123`）。

## 6. 严禁事项（禁改清单）
1. 不许换数据库（MySQL 8 → 其他）、不许改库名 `customer_enable`
2. 不许改端口（8000 / 5173）
3. 不许改目录结构、不许把代码堆到根目录
4. 不许引入 python-jose / Django / Flask 等替代技术栈
5. 不许把真实 Key、密码提交进仓库（只放 `.env`，仓库只提交 `.env.example`）
6. 设计文档没写的能力不加；需要加就先改 `docs/03`