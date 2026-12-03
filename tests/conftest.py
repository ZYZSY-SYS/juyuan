"""pytest 公共夹具：独立测试库 + 最小种子数据 + 带鉴权的 TestClient

测试库：customer_enable_test（每次会话重建，不碰正式库 customer_enable）
"""
from __future__ import annotations

import os
import pathlib
import sys

import pymysql
import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

TEST_DB = "customer_enable_test"
DB_USER, DB_PASS, DB_HOST = "root", "123456", "127.0.0.1"

# 必须在导入 app 之前设置，config.Settings 才会用测试库
os.environ["DATABASE_URL"] = (
    f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}:3306/{TEST_DB}?charset=utf8mb4"
)
os.environ["LLM_API_KEY"] = ""          # 测试统一走规则降级，避免联网波动
os.environ["SECRET_KEY"] = "test-secret"


def _conn(db: str | None = None):
    return pymysql.connect(host=DB_HOST, user=DB_USER, password=DB_PASS,
                           database=db, charset="utf8mb4", autocommit=True)


def _build_schema() -> None:
    schema = (ROOT / "db" / "schema_full.sql").read_text(encoding="utf-8")
    with _conn() as conn, conn.cursor() as cur:
        cur.execute(f"DROP DATABASE IF EXISTS {TEST_DB}")
        cur.execute(f"CREATE DATABASE {TEST_DB} DEFAULT CHARSET utf8mb4")
        cur.execute(f"USE {TEST_DB}")
        for stmt in [s.strip() for s in schema.split(";") if s.strip()]:
            # 去掉注释行再判断，避免 " -- 注释\nCREATE TABLE" 这类块被跳过
            stmt = "\n".join(line for line in stmt.splitlines()
                             if not line.strip().startswith("--")).strip()
            if not stmt.upper().startswith("CREATE TABLE"):
                continue
            try:
                cur.execute(stmt)
            except Exception as exc:  # 表已存在等
                print("schema warn:", str(exc)[:80])


def _seed() -> None:
    import hashlib
    from passlib.context import CryptContext

    ctx = CryptContext(schemes=["bcrypt"], deprecated="auto")
    pwd = ctx.hash("Test@123")

    with _conn(TEST_DB) as conn, conn.cursor() as cur:
        # 企业：1 平台自有 / 2 供应商 / 3 买方
        cur.execute("""INSERT INTO companies(id,name,short_name,industry,province,city,scale,
                       main_products,certifications,contact_name,contact_phone,data_source,
                       moq_qty,lead_days,oem_support,sample_support)
                       VALUES
                       (1,'测试甲方科技有限公司','测试甲方','消费电子','广东','深圳','小型',
                        'PCB 线路板','ISO9001','张三','13800000001','公开信息',500,12,1,1),
                       (2,'测试乙方制造有限公司','测试乙方','电芯','广东','东莞','中型',
                        '聚合物电芯','CE','李四','13800000002','公开信息',2000,20,0,1),
                       (3,'测试丙方贸易有限公司','测试丙方','贸易','浙江','杭州','小型',
                        '小商品','','王五','13800000003','公开信息',100,7,0,0)""")
        # 标签
        for cid, tag in [(1, 'PCB'), (1, 'PCBA'), (2, '电芯'), (2, '锂电'), (3, '小商品')]:
            cur.execute("INSERT INTO company_tags(company_id,tag,kind,weight) VALUES (%s,%s,'seed',9)",
                        (cid, tag))
        # 用户：admin / 甲方负责人 / 乙方成员 / 无企业销售
        cur.execute("""INSERT INTO users(id,username,password_hash,real_name,role_code,company_id,
                       company_role,is_owner,perms,email,position)
                       VALUES
                       (1,'admin',%s,'平台管理员','admin',NULL,'member',0,NULL,'a@t.com','管理员'),
                       (2,'owner_a',%s,'张三','sales',1,'owner',1,
                        'view,edit_company,publish,view_finance,manage_member','z@t.com','总经理'),
                       (3,'member_b',%s,'李四','sales',2,'member',0,'view,publish',NULL,NULL),
                       (4,'sales_free',%s,'赵六','sales',NULL,'member',0,NULL,NULL,NULL)""",
                    (pwd, pwd, pwd, pwd))
        # 供需资源与需求
        cur.execute("""INSERT INTO resources(id,company_id,category,title,description,capacity,
                       monthly_qty,region,valid_until,status)
                       VALUES (1,1,'消费电子','PCB 线路板代工','双面板','月产 30 万片',300000,
                               '广东','2027-12-31','在供')""")
        cur.execute("""INSERT INTO demands(id,company_id,category,title,description,monthly_qty,
                       unit,budget,region,deadline,status)
                       VALUES (1,2,'消费电子','采购 PCB 线路板','需要 500 片起订',800,'片',
                               '2-4 元/片','广东','2027-06-30','待匹配')""")
        # 需求墙帖子
        cur.execute("""INSERT INTO posts(id,type,title,content,category,region,budget,company_id,
                       contact_name,contact_phone,status,created_by)
                       VALUES (1,'需求','求购电芯 月需 30 万只','需要稳定供货','电芯','广东',
                               '8-12 元','2','李四','13800000002','已发布',3),
                              (2,'广告','PCB 代工 500 片起订','可打样','代工','广东',NULL,
                               '1','张三','13800000001','已发布',2)""")
        # 对接 + 合同 + 应收
        cur.execute("""INSERT INTO deals(id,deal_no,title,buyer_company_id,supplier_company_id,
                       owner_id,status,amount)
                       VALUES (1,'D-TEST-0001','测试对接：甲方→乙方',1,2,2,'待联系',2240)""")
        cur.execute("""INSERT INTO deal_events(deal_id,from_status,to_status,note,operator_id)
                       VALUES (1,NULL,'待联系','初始化',2)""")
        cur.execute("""INSERT INTO contracts(id,contract_no,deal_id,title,amount,status,signed_at)
                       VALUES (1,'C-TEST-0001',1,'测试合同',2240,'生效中','2026-12-01')""")
        cur.execute("""INSERT INTO receivables(contract_id,amount_due,amount_paid,due_date,status)
                       VALUES (1,2240,0,'2026-12-31','未收')""")


@pytest.fixture(scope="session", autouse=True)
def prepared_db():
    _build_schema()
    _seed()
    yield


@pytest.fixture(scope="session")
def app():
    from backend.app.main import app as fastapi_app
    return fastapi_app


@pytest.fixture(scope="session")
def client(app):
    from fastapi.testclient import TestClient
    return TestClient(app)


def _login(client, username: str, password: str = "Test@123") -> dict:
    r = client.post("/api/auth/login", json={"username": username, "password": password})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


@pytest.fixture(scope="session")
def h_admin(client):
    return _login(client, "admin")


@pytest.fixture(scope="session")
def h_owner(client):
    return _login(client, "owner_a")


@pytest.fixture(scope="session")
def h_member(client):
    return _login(client, "member_b")


@pytest.fixture(scope="session")
def h_free(client):
    return _login(client, "sales_free")


@pytest.fixture(scope="session")
def db():
    """直接操作测试库，用于断言落库结果"""
    conn = _conn(TEST_DB)
    yield conn
    conn.close()
