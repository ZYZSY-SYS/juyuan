# project-context.md — 项目宪法（每一步都必须带上）

> 基线只增不改。要换选型，先改本文件，再让 AI 按新基线调整。
> v2（2026-12）：按「顾客 / 工作者」双视角重构，前端改为服务端直出的原生页面（不再引入 Vue）。

## 1. 项目
- 名称：项目一 · 面向客户赋能平台的智能体开发（对外叫「聚源 · 企业服务交易平台」）
- 课程：《基于Python的AI实践》（华为ICT学院）
- 工作目录：`E:\通用文件夹\学习文件\2026.9-2027.2\实践课\project1`
- 定位：企业服务交易 + 交付协作。顾客发需求、比报价、看进度；服务商接单、签合同、拆任务、交付。

## 2. 技术栈锁定
| 层 | 选型 | 版本要求 |
|---|---|---|
| 后端 | FastAPI + Uvicorn | Python 3.12 |
| ORM | SQLAlchemy 2.x | — |
| 校验 | Pydantic 2.x | — |
| 数据库 | MySQL 8（本机 8.0.25，端口 3306） | 库名 `customer_enable` |
| 驱动 | PyMySQL（不用 mysqlclient） | — |
| 认证 | 自签 token（标准库 hmac 加签）+ passlib + bcrypt | 禁止引入 python-jose |
| 前端 | 原生 HTML + CSS + JS，由 FastAPI 直接托管 | 不引 Vue（指导书为建议项，选型理由写进架构文档） |
| 大模型 | DeepSeek `deepseek-chat`（OpenAI 兼容接口） | Key 只放 `.env` |

## 3. 目录结构（不得改动）
```
backend/app/{api,core,models,schemas,services}
backend/static/{portal.html,app.html,client.html,wall.html}
db/{schema_full.sql,dump_full.sql,01~09_*.sql}
docs/{templates,00-环境检查报告.md,...}
scripts/{setup_env.ps1,init_db.py,migrate_v2.py,seed_demo_v2.py,...}
tests/
交付物/
```

## 4. 端口与地址
- 后端与页面 `http://127.0.0.1:8000`（/ 门户、/app 工作台、/client 客户中心、/wall 需求广场、/docs 接口文档）
- 数据库 `127.0.0.1:3306`
- 5173（Vite）已不再使用

## 5. 演示账号（密码统一 `Demo@123`）
| 账号 | 身份 | 数据范围 |
|---|---|---|
| boss01 | 罗峰 · 联创至盈 部门经理 | 本公司全部合同/项目 + 下级汇报 |
| staff01 | 王小虎 · 联创至盈 员工（上级 boss01） | 本人任务/客户，参与的项目 |
| client01 | 张三 · 倍思 采购（顾客） | 本企业需求/报价/合同/项目 |
| admin | 平台管理员 | 全量 |
| sales01 等旧账号 | 保留 | 原有演示数据 |

## 6. 权限模型（v2）
- 账号类型 `account_type`：`worker`（工作者）/ `customer`（顾客），登录后进不同界面
- 上下级：`users.supervisor_id`；有下级 = 管理者，侧栏多出「团队与汇报」
- 数据范围：管理员全量 / 管理者本公司 / 员工本人 + 参与项目
- 顾客接口 `/api/client/*` 只对 `account_type=customer` 开放

## 7. 严禁事项（禁改清单）
1. 不许换数据库（MySQL 8 → 其他）、不许改库名 `customer_enable`
2. 不许改端口（8000）
3. 不许改目录结构、不许把代码堆到根目录
4. 不许引入 python-jose / Django / Flask 等替代技术栈
5. 不许把真实 Key、密码提交进仓库（只放 `.env`，仓库只提交 `.env.example`）
6. 企业名称/行业/地区必须来自公开信息；联系方式不许编造；业务数据必须标「演示数据」
