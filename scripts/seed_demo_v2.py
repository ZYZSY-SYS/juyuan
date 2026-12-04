# -*- coding: utf-8 -*-
"""v2 演示数据：三个账号（管理者 / 员工 / 顾客）+ 项目 / 任务 / 合同 / 群聊

幂等：账号已存在、项目已存在就跳过。
用法：.venv\\Scripts\\python.exe scripts\\seed_demo_v2.py
"""
from __future__ import annotations

import pymysql
from passlib.context import CryptContext

DB = "customer_enable"
PROVIDER = 772   # 深圳市联创至盈电子有限公司（PCB 制造）
CUSTOMER = 4     # 深圳市倍思科技有限公司（消费电子）
CUSTOMER2 = 1    # 福建南平南孚电池有限公司
pwd = CryptContext(schemes=["bcrypt"], deprecated="auto")
PASSWORD = "Demo@123"

c = pymysql.connect(host="127.0.0.1", user="root", password="123456", database=DB,
                    charset="utf8mb4", autocommit=True)


def q(sql, *a):
    with c.cursor() as cur:
        cur.execute(sql, a)
        return cur.fetchall()


def one(sql, *a):
    r = q(sql, *a)
    return r[0][0] if r else None


def ex(sql, *a):
    with c.cursor() as cur:
        cur.execute(sql, a)
        return cur.lastrowid


def ensure_user(username, real_name, role, position, dept, company, account_type="worker",
                perms=None, is_owner=0, supervisor=None):
    uid = one("SELECT id FROM users WHERE username=%s", username)
    if uid:
        return uid
    return ex("""INSERT INTO users(username,password_hash,real_name,role_code,position,dept_name,
                company_id,company_role,is_owner,perms,account_type,supervisor_id,is_active)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,1)""",
              username, pwd.hash(PASSWORD), real_name, role, position, dept, company,
              "owner" if is_owner else "member", is_owner,
              perms or "view,publish", account_type, supervisor)


def ensure_project(name, customer, contract_id, stage, status, owner, start, due, progress, health, desc):
    pid = one("SELECT id FROM projects WHERE name=%s", name)
    if pid:
        return pid
    return ex("""INSERT INTO projects(company_id,customer_company_id,contract_id,name,stage,status,
                owner_id,start_date,due_date,progress,health,description)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
              PROVIDER, customer, contract_id, name, stage, status, owner, start, due,
              progress, health, desc)


def ensure_contract(no, title, amount, status, ctype, parent, customer, project, owner, signed, due, note=""):
    cid = one("SELECT id FROM contracts WHERE contract_no=%s", no)
    if cid:
        return cid
    return ex("""INSERT INTO contracts(contract_no,title,amount,status,contract_type,parent_id,
                customer_company_id,provider_company_id,project_id,owner_id,signed_at,due_date,note)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
              no, title, amount, status, ctype, parent, customer, PROVIDER, project, owner,
              signed, due, note)


def ensure_task(project, title, assignee, creator, status, due, progress, priority="中"):
    if one("SELECT id FROM tasks WHERE project_id=%s AND title=%s", project, title):
        return
    ex("""INSERT INTO tasks(project_id,title,assignee_id,creator_id,status,due_date,progress,priority)
          VALUES (%s,%s,%s,%s,%s,%s,%s,%s)""",
       project, title, assignee, creator, status, due, progress, priority)


def main():
    print("== 企业类型 ==")
    q("SELECT id FROM companies WHERE id=%s", PROVIDER)
    with c.cursor() as cur:
        cur.execute("UPDATE companies SET company_role_type='provider' WHERE id=%s", (PROVIDER,))
        cur.execute("UPDATE companies SET company_role_type='customer' WHERE id IN (%s,%s)",
                    (CUSTOMER, CUSTOMER2))
    # 顺带把历史账号的企业类型标上，保证侧栏判断一致
    print("== 账号 ==")
    boss = ensure_user("boss01", "罗峰", "manager", "部门经理", "交付部", PROVIDER,
                       perms="view,edit_company,publish,view_finance,manage_member", is_owner=1)
    staff = ensure_user("staff01", "王小虎", "sales", "跟单工程师", "交付部", PROVIDER,
                        perms="view,publish", supervisor=boss)
    client = ensure_user("client01", "张三", "sales", "采购经理", "采购部", CUSTOMER,
                         account_type="customer", perms="view")
    print(f"  boss01={boss} staff01={staff} client01={client}")

    print("== 合同（含框架+订单树）==")
    cf = ensure_contract("HT-2026-F01", "倍思 2026 年度 PCB 采购框架协议", 5000000, "履行中", "框架",
                         None, CUSTOMER, None, boss, "2026-01-10", "2026-12-31", "年度框架，按单结算")
    c1 = ensure_contract("HT-2026-0001", "倍思 65W 氮化镓快充 PCB 批量供货合同", 1860000, "履行中", "订单",
                         cf, CUSTOMER, None, boss, "2026-11-18", "2026-12-20")
    c2 = ensure_contract("HT-2026-0002", "倍思磁吸充电宝 PCB 打样合同", 86000, "待验收", "订单",
                         cf, CUSTOMER, None, staff, "2026-11-26", "2026-12-08")
    c3 = ensure_contract("HT-2026-0003", "南孚电池保护板 PCB 试产协议", 420000, "待签", "订单",
                         None, CUSTOMER2, None, boss, "2026-12-01", "2026-12-28")

    print("== 项目 ==")
    p1 = ensure_project("倍思 65W 氮化镓充电器 PCB 批量供货", CUSTOMER, c1, "批量生产", "进行中",
                        boss, "2026-11-20", "2026-12-20", 72, "正常",
                        "8 层板，月供 30 万片，首件已确认")
    p2 = ensure_project("倍思磁吸充电宝 PCB 打样验证", CUSTOMER, c2, "打样", "进行中",
                        staff, "2026-11-25", "2026-12-08", 45, "风险",
                        "4 层软硬结合板，客户要求 12-05 前寄样")
    p3 = ensure_project("南孚电池保护板 PCB 试产", CUSTOMER2, c3, "需求确认", "进行中",
                        boss, "2026-12-01", "2026-12-28", 15, "正常",
                        "保护板小批量试产，等客户确认 BOM")
    # 演示「员工申请加入」：只挂负责人，员工可以申请
    p4 = ensure_project("倍思 磁吸充电宝外壳注塑", CUSTOMER, None, "打样", "进行中",
                        boss, "2026-12-01", "2027-01-10", 0, "正常",
                        "客户要求 12 月底前完成模具试模")
    # 另一个还没人申请的项目：用来演示「申请加入」按钮
    p5 = ensure_project("倍思充电宝外壳喷涂治具", CUSTOMER, None, "方案报价", "进行中",
                        boss, "2026-12-05", "2027-01-20", 0, "正常",
                        "喷涂治具 2 套，等客户确认色号")
    with c.cursor() as cur:
        cur.execute("UPDATE contracts SET project_id=%s WHERE id=%s", (p1, c1))
        cur.execute("UPDATE contracts SET project_id=%s WHERE id=%s", (p2, c2))
        cur.execute("UPDATE contracts SET project_id=%s WHERE id=%s", (p3, c3))
    for pid, uid in ((p1, boss), (p1, staff), (p2, boss), (p2, staff), (p3, boss), (p3, staff), (p4, boss), (p5, boss)):
        ex("INSERT IGNORE INTO project_members(project_id,user_id,role) VALUES (%s,%s,'成员')", pid, uid)
    if not one("SELECT id FROM project_applications WHERE project_id=%s AND user_id=%s", p4, staff):
        ex("""INSERT INTO project_applications(project_id,user_id,reason)
              VALUES (%s,%s,'我之前做过同类注塑件跟单，想接这个项目的交付')""", p4, staff)
        print("  [apply] staff01 申请加入 p4（待审批）")
    # 演示「员工申报新项目」：staff01 发现客户机会，上报给 boss01 决策
    if not one("SELECT id FROM project_proposals WHERE company_id=%s AND user_id=%s AND name LIKE %s",
               PROVIDER, staff, "%%SMT%%"):
        ex("""INSERT INTO project_proposals(company_id,customer_company_id,user_id,name,description,
              expected_amount,expected_due_date) VALUES (%s,%s,%s,%s,%s,%s,%s)""",
           PROVIDER, CUSTOMER2, staff, "南孚 电池保护板 SMT 代工",
           "客户产线扩产，保护板 SMT 想外包，月 8 万片，已拿到 BOM 和测试要求",
           800000, "2027-02-15")
        print("  [proposal] staff01 申报南孚 SMT 代工（待审批）")

    print("== 任务 ==")
    ensure_task(p1, "覆铜板备料", staff, boss, "已完成", "2026-11-28", 100)
    ensure_task(p1, "钻孔工序", staff, boss, "进行中", "2026-12-05", 80)
    ensure_task(p1, "电测与首件报告", staff, boss, "待开始", "2026-12-10", 0)
    ensure_task(p1, "客户首件确认", boss, boss, "待开始", "2026-12-15", 0)
    ensure_task(p1, "批量交付排产", boss, boss, "待开始", "2026-12-18", 0)
    ensure_task(p2, "打样确认", staff, boss, "进行中", "2026-12-05", 50, "高")
    ensure_task(p2, "包装与寄样", staff, boss, "待开始", "2026-12-07", 0)
    ensure_task(p3, "需求澄清会", boss, boss, "已完成", "2026-12-02", 100)
    ensure_task(p3, "方案与报价", boss, boss, "进行中", "2026-12-06", 30)
    ensure_task(p3, "试产排期", staff, boss, "待开始", "2026-12-12", 0)

    print("== 汇报 ==")
    if not one("SELECT id FROM reports WHERE content LIKE '%%钻孔完成 80%%'"):
        ex("""INSERT INTO reports(user_id,project_id,type,content,progress,created_at,reviewed_by,review_note,reviewed_at)
              VALUES (%s,%s,'进度','钻孔完成 80％，电测下周一开始，风险可控',60,
                      DATE_SUB(NOW(), INTERVAL 3 DAY),%s,'注意首件确认时间',DATE_SUB(NOW(), INTERVAL 2 DAY))""",
           staff, p1, boss)
        ex("""INSERT INTO reports(user_id,project_id,type,content,progress,created_at)
              VALUES (%s,%s,'进度','打样完成 45％，客户催 12-05 寄样，已协调产线插单',45,
                      DATE_SUB(NOW(), INTERVAL 1 DAY))""", staff, p2)
        ex("""INSERT INTO reports(user_id,project_id,type,content,progress,created_at)
              VALUES (%s,%s,'日报','上午跟进倍思打样，下午整理南孚 BOM 差异清单；卡点：打样排产插单需审批',NULL,
                      DATE_SUB(NOW(), INTERVAL 6 HOUR))""", staff, None)
        ex("""INSERT INTO reports(user_id,project_id,type,content,progress,created_at)
              VALUES (%s,%s,'进度','批量供货进度 72％，客户首件确认 12-15 前完成',72,
                      DATE_SUB(NOW(), INTERVAL 8 HOUR))""", boss, p1)

    print("== 客户跟进 ==")
    if one("SELECT COUNT(*) FROM company_followups WHERE company_id=%s", CUSTOMER) < 2:
        ex("INSERT INTO company_followups(company_id,user_id,type,content,next_at) "
           "VALUES (%s,%s,'电话','确认 65W 项目首件时间，客户要求 12-15 前',DATE_ADD(CURDATE(),INTERVAL 3 DAY))",
           CUSTOMER, boss)
        ex("INSERT INTO company_followups(company_id,user_id,type,content) "
           "VALUES (%s,%s,'拜访','到客户现场确认打样规格与包装要求')", CUSTOMER, staff)

    print("== 会话与群聊 ==")
    conv = {}
    for typ, title, cust, proj, members in (
        ("customer", "倍思 · 65W 快充项目组", CUSTOMER, p1, [boss, staff, client]),
        ("internal", "联创至盈 · 交付周会", None, None, [boss, staff]),
        ("customer", "南孚 · 电池保护板试产", CUSTOMER2, p3, [boss, staff]),
    ):
        cid = one("SELECT id FROM conversations WHERE title=%s", title)
        if not cid:
            cid = ex("""INSERT INTO conversations(type,title,project_id,customer_company_id,
                       provider_company_id,created_by) VALUES (%s,%s,%s,%s,%s,%s)""",
                     typ, title, proj, cust, PROVIDER if typ == "customer" else None, boss)
            for m in members:
                ex("INSERT IGNORE INTO conversation_members(conversation_id,user_id) VALUES (%s,%s)",
                   cid, m)
            if cust:
                for (uid,) in q("SELECT id FROM users WHERE company_id=%s AND is_active=1", cust):
                    ex("INSERT IGNORE INTO conversation_members(conversation_id,user_id) VALUES (%s,%s)",
                       cid, uid)
        conv[title] = cid

    def say(cid, uid, body, minutes_ago, mtype="text", ref=None):
        if one("SELECT id FROM messages WHERE conversation_id=%s AND body=%s", cid, body):
            return
        ex("""INSERT INTO messages(conversation_id,from_user_id,from_company_id,body,msg_type,ref_id,created_at)
              VALUES (%s,%s,%s,%s,%s,%s,DATE_SUB(NOW(),INTERVAL %s MINUTE))""",
           cid, uid, one("SELECT company_id FROM users WHERE id=%s", uid), body, mtype, ref, minutes_ago)

    c_bx = conv["倍思 · 65W 快充项目组"]
    say(c_bx, client, "罗工，65W 这批现在到哪一步了？下周我们要排产。", 300)
    say(c_bx, boss, "张经理您好，钻孔已完成 80％，12-05 出首件，首件确认后一周批量交付。", 290)
    say(c_bx, staff, "首件照片和电测报告我周五下午发您。", 280)
    say(c_bx, staff, "合同 HT-2026-0001 ¥186 万 · 履行中", 275, "contract", c1)
    say(c_bx, client, "价格和交期没问题，麻烦首件多拍两张细节图。", 200)
    say(c_bx, boss, "没问题，另外打样那单我们也在赶，12-05 前寄出。", 190)
    c_in = conv["联创至盈 · 交付周会"]
    say(c_in, boss, "周会：倍思 65W 按 12-20 交付倒排，打样插单需要我签字，王小虎盯一下。", 480)
    say(c_in, staff, "收到，打样排产申请今天下班前提交。", 470)
    say(c_in, boss, "南孚那边 BOM 今天确认，明天给客户报价。", 460)
    c_nf = conv["南孚 · 电池保护板试产"]
    say(c_nf, boss, "李工您好，保护板 BOM 我们核对完发您确认，预计 12-06 给试产报价。", 1500)
    say(c_nf, staff, "试产排期我同步在项目里了，12-12 可以上机。", 1490)

    print("== 完成 ==")
    print("账号：boss01 / staff01 / client01，密码均为", PASSWORD)
    c.close()


if __name__ == "__main__":
    main()
