# -*- coding: utf-8 -*-
"""工作空间：组织 / 项目 / 任务 / 汇报 / 跟进 / 待办 / 显示偏好

对应「双视角」里的工作者一侧：
  - 组织：公司成员、上下级、部门
  - 项目：客户合同下的交付项目，含里程碑、成员、进度、健康度
  - 任务：项目拆出来的活，指派到人，状态流转
  - 汇报：日报 / 周报 / 进度汇报，上级可点评
  - 跟进：对客户企业的拜访/电话/微信记录
  - 待办：把上面几类汇总成「今天要做什么」
"""
from __future__ import annotations

import json
from datetime import date, datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.orm import Session

from ..models.models import User
from .deps import current_user, get_db

router = APIRouter(prefix="/api", tags=["workspace"])

TASK_STATUS = ["待开始", "进行中", "待验收", "已完成"]
STAGES = ["需求确认", "方案报价", "打样", "批量生产", "交付验收", "已完成"]


# ---------------------------------------------------------------- 权限小工具
def subordinate_ids(db: Session, user: User) -> list[int]:
    """直接下级（一层）。公司级管理员视为有下级。"""
    ids = [r[0] for r in db.execute(
        text("SELECT id FROM users WHERE supervisor_id=:u AND is_active=1"), {"u": user.id}).all()]
    return ids


def is_manager(db: Session, user: User) -> bool:
    if user.role_code == "admin":
        return True
    if user.is_owner:
        return True
    return bool(subordinate_ids(db, user))


def company_scope(user: User) -> int | None:
    return user.company_id


def _rows(rs) -> list[dict]:
    return [dict(r) for r in rs]


def _need_company(user: User) -> int:
    if not user.company_id:
        raise HTTPException(400, "当前账号未归属企业，请先在「我的空间」认领或加入企业")
    return user.company_id


def _visible_project_sql(db: Session, user: User) -> tuple[str, dict]:
    """返回项目的 where 片段与参数（工作者视角）。"""
    params: dict = {}
    if user.role_code == "admin":
        return "1=1", params
    cid = user.company_id
    if cid is None:
        return "1=0", params
    params["cid"] = cid
    if is_manager(db, user):
        return "p.company_id=:cid", params
    params["uid"] = user.id
    return ("p.company_id=:cid AND (p.owner_id=:uid OR EXISTS("
            "SELECT 1 FROM project_members m WHERE m.project_id=p.id AND m.user_id=:uid))"), params


# ---------------------------------------------------------------- 组织
@router.get("/org/overview")
def org_overview(user: User = Depends(current_user), db: Session = Depends(get_db)):
    cid = user.company_id
    company = None
    if cid:
        row = db.execute(text("SELECT id,name,industry,province,city,scale FROM companies WHERE id=:i"),
                         {"i": cid}).mappings().first()
        company = dict(row) if row else None
    subs = subordinate_ids(db, user)
    sup_name = None
    if user.supervisor_id:
        sup_name = db.execute(text("SELECT real_name FROM users WHERE id=:i"),
                              {"i": user.supervisor_id}).scalar()
    return {
        "user": {"id": user.id, "name": user.real_name, "role": user.role_code,
                 "position": user.position, "account_type": user.account_type,
                 "is_manager": is_manager(db, user), "dept": user.dept_name,
                 "supervisor": sup_name, "perms": (user.perms or "").split(",")},
        "company": company,
        "subordinates": subs,
        "can_manage_team": is_manager(db, user),
    }


@router.get("/org/members")
def org_members(user: User = Depends(current_user), db: Session = Depends(get_db)):
    cid = user.company_id
    if not cid:
        return {"total": 0, "items": [], "can_manage": False}
    rows = _rows(db.execute(text("""
        SELECT u.id, u.username, u.real_name, u.role_code, u.position, u.dept_name,
               u.company_role, u.is_owner, u.is_active, u.account_type, u.supervisor_id,
               s.real_name AS supervisor_name,
               (SELECT COUNT(*) FROM tasks t WHERE t.assignee_id=u.id AND t.status IN ('待开始','进行中','待验收')) AS open_tasks,
               (SELECT COUNT(*) FROM projects p WHERE p.owner_id=u.id AND p.status='进行中') AS own_projects
        FROM users u LEFT JOIN users s ON s.id=u.supervisor_id
        WHERE u.company_id=:cid ORDER BY u.is_active DESC, u.id"""), {"cid": cid}).mappings())
    can = is_manager(db, user) or (user.is_owner == 1)
    return {"total": len(rows), "items": rows, "can_manage": bool(can)}


class SupervisorIn(BaseModel):
    supervisor_id: int | None = None


@router.post("/org/members/{uid}/supervisor")
def set_supervisor(uid: int, body: SupervisorIn, user: User = Depends(current_user),
                   db: Session = Depends(get_db)):
    if not is_manager(db, user):
        raise HTTPException(403, "只有管理者可以调整汇报关系")
    target = db.get(User, uid)
    if not target or target.company_id != user.company_id:
        raise HTTPException(404, "成员不存在")
    if body.supervisor_id:
        sup = db.get(User, body.supervisor_id)
        if not sup or sup.company_id != user.company_id:
            raise HTTPException(400, "上级须为本公司成员")
        if sup.id == uid:
            raise HTTPException(400, "不能把自己设为自己的上级")
    db.execute(text("UPDATE users SET supervisor_id=:s WHERE id=:u"),
               {"s": body.supervisor_id, "u": uid})
    db.commit()
    return {"ok": True}


# ---------------------------------------------------------------- 项目
class ProjectIn(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    customer_company_id: int
    contract_id: int | None = None
    owner_id: int | None = None
    start_date: date | None = None
    due_date: date | None = None
    stage: str = "需求确认"
    description: str | None = None
    member_ids: list[int] = []


@router.get("/projects")
def list_projects(status: str | None = None, customer_company_id: int | None = None,
                  owner_id: int | None = None, q: str | None = None,
                  user: User = Depends(current_user), db: Session = Depends(get_db)):
    where, params = _visible_project_sql(db, user)
    if status:
        where += " AND p.status=:st"
        params["st"] = status
    if customer_company_id:
        where += " AND p.customer_company_id=:cc"
        params["cc"] = customer_company_id
    if owner_id:
        where += " AND p.owner_id=:ow"
        params["ow"] = owner_id
    if q:
        where += " AND p.name LIKE :q"
        params["q"] = f"%{q}%"
    rows = _rows(db.execute(text(f"""
        SELECT p.*, c.name AS customer_name, u.real_name AS owner_name,
               DATEDIFF(p.due_date, CURDATE()) AS days_left,
               (SELECT COUNT(*) FROM tasks t WHERE t.project_id=p.id AND t.status<>'已完成') AS open_tasks,
               (SELECT COUNT(*) FROM tasks t WHERE t.project_id=p.id) AS total_tasks,
               (SELECT COUNT(*) FROM project_members m WHERE m.project_id=p.id) AS member_count,
               (SELECT COUNT(*) FROM project_applications a
                 WHERE a.project_id=p.id AND a.status='待审批') AS pending_apps
        FROM projects p
        LEFT JOIN companies c ON c.id=p.customer_company_id
        LEFT JOIN users u ON u.id=p.owner_id
        WHERE {where}
        ORDER BY p.status='进行中' DESC, p.due_date IS NULL, p.due_date ASC, p.id DESC
        LIMIT 200"""), params).mappings())
    return {"total": len(rows), "items": rows}


@router.post("/projects", status_code=201)
def create_project(body: ProjectIn, user: User = Depends(current_user),
                   db: Session = Depends(get_db)):
    cid = _need_company(user)
    cust = db.execute(text("SELECT id,name FROM companies WHERE id=:i"),
                      {"i": body.customer_company_id}).mappings().first()
    if not cust:
        raise HTTPException(404, "客户企业不存在")
    if not is_manager(db, user) and user.role_code != "admin":
        raise HTTPException(403, "只有管理者/项目负责人可以建项目")
    db.execute(text("""INSERT INTO projects(company_id,customer_company_id,contract_id,name,stage,
                       owner_id,start_date,due_date,description,created_by)
                       VALUES (:c,:cc,:ct,:n,:st,:ow,:sd,:dd,:desc,:by)"""),
               {"c": cid, "cc": body.customer_company_id, "ct": body.contract_id, "n": body.name,
                "st": body.stage, "ow": body.owner_id or user.id, "sd": body.start_date,
                "dd": body.due_date, "desc": body.description, "by": user.id})
    pid = db.execute(text("SELECT LAST_INSERT_ID()")).scalar()
    members = set(body.member_ids or [])
    members.add(body.owner_id or user.id)
    for uid in members:
        db.execute(text("INSERT IGNORE INTO project_members(project_id,user_id,role) VALUES (:p,:u,'成员')"),
                   {"p": pid, "u": uid})
    if body.contract_id:
        db.execute(text("UPDATE contracts SET project_id=:p WHERE id=:c"),
                   {"p": pid, "c": body.contract_id})
    db.execute(text("INSERT INTO audit_logs(user_id,action,detail) VALUES (:u,'project.create',:d)"),
               {"u": user.id, "d": f"project#{pid} {body.name}"[:300]})
    db.commit()
    return {"id": pid, "ok": True}


@router.get("/projects/open")
def open_projects(q: str | None = None, user: User = Depends(current_user),
                  db: Session = Depends(get_db)):
    """我可以申请加入的项目（本公司、未参与、未结束）"""
    cid = _need_company(user)
    if is_manager(db, user) or user.role_code == "admin":
        # 管理者本来就能看到全部项目，不需要"可申请"列表
        return {"total": 0, "items": []}
    where = """p.company_id=:cid AND p.status<>'已完成' AND p.owner_id<>:uid
               AND NOT EXISTS (SELECT 1 FROM project_members m
                               WHERE m.project_id=p.id AND m.user_id=:uid)"""
    params: dict = {"cid": cid, "uid": user.id}
    if q:
        where += " AND p.name LIKE :q"
        params["q"] = f"%{q}%"
    rows = _rows(db.execute(text(f"""
        SELECT p.id, p.name, p.stage, p.status, p.progress, p.health, p.due_date,
               p.customer_company_id, p.owner_id,
               c.name AS customer_name, u.real_name AS owner_name,
               DATEDIFF(p.due_date, CURDATE()) AS days_left,
               (SELECT COUNT(*) FROM project_members m WHERE m.project_id=p.id) AS member_count,
               a.id AS my_app_id, a.status AS my_app_status, a.reason AS my_app_reason
        FROM projects p
        LEFT JOIN companies c ON c.id=p.customer_company_id
        LEFT JOIN users u ON u.id=p.owner_id
        LEFT JOIN project_applications a ON a.project_id=p.id AND a.user_id=:uid
        WHERE {where}
        ORDER BY p.due_date IS NULL, p.due_date, p.id DESC
        LIMIT 100"""), params).mappings())
    return {"total": len(rows), "items": rows}


@router.get("/projects/{pid}")
def project_detail(pid: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    where, params = _visible_project_sql(db, user)
    params["pid"] = pid
    p = db.execute(text(f"""
        SELECT p.*, c.name AS customer_name, u.real_name AS owner_name,
               DATEDIFF(p.due_date, CURDATE()) AS days_left
        FROM projects p LEFT JOIN companies c ON c.id=p.customer_company_id
        LEFT JOIN users u ON u.id=p.owner_id
        WHERE p.id=:pid AND {where}"""), params).mappings().first()
    if not p:
        # 同公司、未结束的项目：允许只读预览，方便员工决定要不要申请
        if user.company_id and user.role_code != "admin":
            p = db.execute(text("""
                SELECT p.*, c.name AS customer_name, u.real_name AS owner_name,
                       DATEDIFF(p.due_date, CURDATE()) AS days_left
                FROM projects p LEFT JOIN companies c ON c.id=p.customer_company_id
                LEFT JOIN users u ON u.id=p.owner_id
                WHERE p.id=:pid AND p.company_id=:cid AND p.status<>'已完成'"""),
                {"pid": pid, "cid": user.company_id}).mappings().first()
            if p:
                p = dict(p)
                p["preview"] = True
                p["members"] = []
                p["tasks"] = []
                p["reports"] = []
                p["contract"] = None
                p["is_member"] = False
                p["can_review"] = False
                p["applications"] = []
                app_row = db.execute(text("""SELECT id,status,reason,created_at FROM project_applications
                                             WHERE project_id=:p AND user_id=:u"""),
                                     {"p": pid, "u": user.id}).mappings().first()
                p["my_application"] = dict(app_row) if app_row else None
                return p
        raise HTTPException(404, "项目不存在或无权查看")
    p = dict(p)
    p["preview"] = False
    p["members"] = _rows(db.execute(text("""
        SELECT u.id,u.real_name,u.position,m.role FROM project_members m
        JOIN users u ON u.id=m.user_id WHERE m.project_id=:p ORDER BY m.id"""), {"p": pid}).mappings())
    p["tasks"] = _rows(db.execute(text("""
        SELECT t.*, u.real_name AS assignee_name, DATEDIFF(t.due_date,CURDATE()) AS days_left
        FROM tasks t LEFT JOIN users u ON u.id=t.assignee_id
        WHERE t.project_id=:p ORDER BY t.status<>'已完成', t.due_date IS NULL, t.due_date"""),
        {"p": pid}).mappings())
    p["reports"] = _rows(db.execute(text("""
        SELECT r.*, u.real_name AS user_name FROM reports r JOIN users u ON u.id=r.user_id
        WHERE r.project_id=:p ORDER BY r.id DESC LIMIT 50"""), {"p": pid}).mappings())
    if p.get("contract_id"):
        p["contract"] = dict(db.execute(text("""
            SELECT id,contract_no,title,amount,status,signed_at,due_date,contract_type
            FROM contracts WHERE id=:i"""), {"i": p["contract_id"]}).mappings().first() or {})
    else:
        p["contract"] = None
    # 我是不是成员 / 有没有在申请 / 谁能审批
    p["is_member"] = (p.get("owner_id") == user.id
                      or any(m["id"] == user.id for m in p["members"]))
    app_row = db.execute(text("""SELECT id,status,reason,created_at FROM project_applications
                                 WHERE project_id=:p AND user_id=:u"""),
                         {"p": pid, "u": user.id}).mappings().first()
    p["my_application"] = dict(app_row) if app_row else None
    p["can_review"] = bool(is_manager(db, user) or p.get("owner_id") == user.id)
    p["applications"] = []
    if p["can_review"]:
        p["applications"] = _rows(db.execute(text("""
            SELECT a.*, u.real_name AS user_name, u.position AS user_position,
                   rv.real_name AS reviewer_name
            FROM project_applications a JOIN users u ON u.id=a.user_id
            LEFT JOIN users rv ON rv.id=a.reviewed_by
            WHERE a.project_id=:p
            ORDER BY a.status<>'待审批', a.id DESC"""), {"p": pid}).mappings())
    return p


class ProjectPatch(BaseModel):
    name: str | None = None
    stage: str | None = None
    status: str | None = None
    owner_id: int | None = None
    due_date: date | None = None
    progress: int | None = Field(default=None, ge=0, le=100)
    health: str | None = None
    description: str | None = None


@router.patch("/projects/{pid}")
def patch_project(pid: int, body: ProjectPatch, user: User = Depends(current_user),
                  db: Session = Depends(get_db)):
    where, params = _visible_project_sql(db, user)
    params["pid"] = pid
    p = db.execute(text(f"SELECT p.* FROM projects p WHERE p.id=:pid AND {where}"),
                   params).mappings().first()
    if not p:
        raise HTTPException(404, "项目不存在或无权修改")
    if not is_manager(db, user) and p["owner_id"] != user.id and user.role_code != "admin":
        raise HTTPException(403, "只有项目负责人或管理者可以改项目")
    sets, vals = [], {"pid": pid}
    for f in ("name", "stage", "status", "owner_id", "due_date", "progress", "health", "description"):
        v = getattr(body, f)
        if v is not None:
            sets.append(f"{f}=:{f}")
            vals[f] = v
    if not sets:
        return {"ok": True}
    db.execute(text(f"UPDATE projects SET {','.join(sets)} WHERE id=:pid"), vals)
    db.commit()
    return {"ok": True}


class MembersIn(BaseModel):
    user_ids: list[int] = []


@router.post("/projects/{pid}/members")
def add_members(pid: int, body: MembersIn, user: User = Depends(current_user),
                db: Session = Depends(get_db)):
    where, params = _visible_project_sql(db, user)
    params["pid"] = pid
    p = db.execute(text(f"SELECT p.* FROM projects p WHERE p.id=:pid AND {where}"),
                   params).mappings().first()
    if not p:
        raise HTTPException(404, "项目不存在")
    if not is_manager(db, user) and p["owner_id"] != user.id:
        raise HTTPException(403, "只有负责人可以调整成员")
    for uid in body.user_ids:
        db.execute(text("INSERT IGNORE INTO project_members(project_id,user_id) VALUES (:p,:u)"),
                   {"p": pid, "u": uid})
    db.commit()
    return {"ok": True}


class ProgressIn(BaseModel):
    progress: int = Field(ge=0, le=100)
    note: str = Field(default="", max_length=500)


@router.post("/projects/{pid}/progress")
def report_progress(pid: int, body: ProgressIn, user: User = Depends(current_user),
                    db: Session = Depends(get_db)):
    where, params = _visible_project_sql(db, user)
    params["pid"] = pid
    p = db.execute(text(f"SELECT p.* FROM projects p WHERE p.id=:pid AND {where}"),
                   params).mappings().first()
    if not p:
        raise HTTPException(404, "项目不存在")
    health = "正常" if body.progress >= (p["progress"] or 0) else "风险"
    db.execute(text("UPDATE projects SET progress=:g, health=:h WHERE id=:p"),
               {"g": body.progress, "h": health, "p": pid})
    db.execute(text("""INSERT INTO reports(user_id,project_id,type,content,progress)
                       VALUES (:u,:p,'进度',:c,:g)"""),
               {"u": user.id, "p": pid, "c": body.note or f"更新进度至 {body.progress}%",
                "g": body.progress})
    db.commit()
    return {"ok": True, "progress": body.progress}


# ---------------------------------------------------------------- 项目申请（员工 → 管理层审批）
class ApplyIn(BaseModel):
    reason: str | None = Field(default=None, max_length=300)


class AppReviewIn(BaseModel):
    approve: bool
    note: str | None = Field(default=None, max_length=200)


@router.post("/projects/{pid}/apply", status_code=201)
def apply_project(pid: int, body: ApplyIn, user: User = Depends(current_user),
                  db: Session = Depends(get_db)):
    cid = _need_company(user)
    p = db.execute(text("SELECT * FROM projects WHERE id=:i AND company_id=:c"),
                   {"i": pid, "c": cid}).mappings().first()
    if not p:
        raise HTTPException(404, "项目不存在")
    if p["status"] == "已完成":
        raise HTTPException(409, "项目已结束，不能再申请")
    if p["owner_id"] == user.id:
        raise HTTPException(409, "你已经是这个项目的负责人")
    if db.execute(text("SELECT 1 FROM project_members WHERE project_id=:p AND user_id=:u"),
                  {"p": pid, "u": user.id}).first():
        raise HTTPException(409, "你已经是项目成员")
    exist = db.execute(text("""SELECT id,status FROM project_applications
                               WHERE project_id=:p AND user_id=:u"""),
                       {"p": pid, "u": user.id}).mappings().first()
    if exist:
        if exist["status"] == "待审批":
            raise HTTPException(409, "申请已提交，等待管理层审批")
        if exist["status"] == "已通过":
            raise HTTPException(409, "申请已通过，你已在项目中")
        # 被拒过：允许重新申请
        db.execute(text("""UPDATE project_applications
                           SET status='待审批', reason=:r, reviewed_by=NULL, review_note=NULL,
                               reviewed_at=NULL, created_at=NOW() WHERE id=:i"""),
                   {"r": body.reason, "i": exist["id"]})
        db.commit()
        return {"ok": True, "id": exist["id"], "reapply": True}
    db.execute(text("INSERT INTO project_applications(project_id,user_id,reason) VALUES (:p,:u,:r)"),
               {"p": pid, "u": user.id, "r": body.reason})
    aid = db.execute(text("SELECT LAST_INSERT_ID()")).scalar()
    db.execute(text("INSERT INTO audit_logs(user_id,action,detail) VALUES (:u,'project.apply',:d)"),
               {"u": user.id, "d": f"project#{pid} application#{aid}"[:300]})
    db.commit()
    return {"ok": True, "id": aid}


@router.get("/applications/mine")
def my_applications(user: User = Depends(current_user), db: Session = Depends(get_db)):
    rows = _rows(db.execute(text("""
        SELECT a.*, p.name AS project_name, p.stage AS project_stage, p.due_date,
               DATEDIFF(p.due_date, CURDATE()) AS days_left,
               rv.real_name AS reviewer_name
        FROM project_applications a JOIN projects p ON p.id=a.project_id
        LEFT JOIN users rv ON rv.id=a.reviewed_by
        WHERE a.user_id=:u ORDER BY a.id DESC LIMIT 100"""), {"u": user.id}).mappings())
    return {"total": len(rows), "items": rows}


@router.get("/projects/{pid}/applications")
def project_applications(pid: int, user: User = Depends(current_user),
                         db: Session = Depends(get_db)):
    cid = _need_company(user)
    p = db.execute(text("SELECT * FROM projects WHERE id=:i AND company_id=:c"),
                   {"i": pid, "c": cid}).mappings().first()
    if not p:
        raise HTTPException(404, "项目不存在")
    if not (is_manager(db, user) or p["owner_id"] == user.id):
        raise HTTPException(403, "只有项目负责人或管理者可以查看申请")
    rows = _rows(db.execute(text("""
        SELECT a.*, u.real_name AS user_name, u.position AS user_position,
               rv.real_name AS reviewer_name
        FROM project_applications a JOIN users u ON u.id=a.user_id
        LEFT JOIN users rv ON rv.id=a.reviewed_by
        WHERE a.project_id=:p ORDER BY a.status<>'待审批', a.id DESC"""), {"p": pid}).mappings())
    return {"total": len(rows), "items": rows}


@router.delete("/applications/{aid}")
def withdraw_application(aid: int, user: User = Depends(current_user),
                         db: Session = Depends(get_db)):
    """申请人撤回自己的待审批申请（撤回后可以重新申请）"""
    a = db.execute(text("SELECT * FROM project_applications WHERE id=:i AND user_id=:u"),
                   {"i": aid, "u": user.id}).mappings().first()
    if not a:
        raise HTTPException(404, "申请不存在")
    if a["status"] != "待审批":
        raise HTTPException(409, f"申请已处理（{a['status']}），不能撤回")
    db.execute(text("DELETE FROM project_applications WHERE id=:i"), {"i": aid})
    db.execute(text("INSERT INTO audit_logs(user_id,action,detail) VALUES (:u,'project.apply.withdraw',:d)"),
               {"u": user.id, "d": f"application#{aid} withdrawn"[:300]})
    db.commit()
    return {"ok": True}


@router.post("/applications/{aid}/review")
def review_application(aid: int, body: AppReviewIn, user: User = Depends(current_user),
                       db: Session = Depends(get_db)):
    a = db.execute(text("""SELECT a.*, p.company_id, p.owner_id, p.name AS project_name
                           FROM project_applications a JOIN projects p ON p.id=a.project_id
                           WHERE a.id=:i"""), {"i": aid}).mappings().first()
    if not a:
        raise HTTPException(404, "申请不存在")
    if user.role_code != "admin" and user.company_id and a["company_id"] != user.company_id:
        raise HTTPException(403, "只能审批本公司的项目申请")
    if not (is_manager(db, user) or a["owner_id"] == user.id):
        raise HTTPException(403, "只有项目负责人或管理者可以审批")
    if a["user_id"] == user.id:
        raise HTTPException(400, "不能审批自己的申请")
    if a["status"] != "待审批":
        raise HTTPException(409, f"该申请已处理（{a['status']}）")
    status = "已通过" if body.approve else "已拒绝"
    db.execute(text("""UPDATE project_applications
                       SET status=:s, reviewed_by=:u, review_note=:n, reviewed_at=NOW()
                       WHERE id=:i"""),
               {"s": status, "u": user.id, "n": body.note, "i": aid})
    if body.approve:
        db.execute(text("INSERT IGNORE INTO project_members(project_id,user_id,role) VALUES (:p,:u,'成员')"),
                   {"p": a["project_id"], "u": a["user_id"]})
    db.execute(text("INSERT INTO audit_logs(user_id,action,detail) VALUES (:u,'project.apply.review',:d)"),
               {"u": user.id, "d": f"application#{aid} {status}"[:300]})
    db.commit()
    return {"ok": True, "status": status}


# ---------------------------------------------------------------- 项目申报（员工发现机会 → 管理层决策）
class ProposalIn(BaseModel):
    customer_company_id: int
    name: str = Field(min_length=2, max_length=120)
    description: str | None = Field(default=None, max_length=500)
    expected_amount: float | None = None
    expected_due_date: date | None = None


class ProposalReviewIn(BaseModel):
    approve: bool
    note: str | None = Field(default=None, max_length=300)
    owner_id: int | None = None


@router.post("/proposals", status_code=201)
def create_proposal(body: ProposalIn, user: User = Depends(current_user),
                    db: Session = Depends(get_db)):
    cid = _need_company(user)
    if not db.execute(text("SELECT 1 FROM companies WHERE id=:i"),
                      {"i": body.customer_company_id}).first():
        raise HTTPException(404, "客户企业不存在")
    db.execute(text("""INSERT INTO project_proposals(company_id,customer_company_id,user_id,
                       name,description,expected_amount,expected_due_date)
                       VALUES (:c,:cc,:u,:n,:d,:a,:due)"""),
               {"c": cid, "cc": body.customer_company_id, "u": user.id, "n": body.name,
                "d": body.description, "a": body.expected_amount, "due": body.expected_due_date})
    pid = db.execute(text("SELECT LAST_INSERT_ID()")).scalar()
    db.execute(text("INSERT INTO audit_logs(user_id,action,detail) VALUES (:u,'proposal.create',:d)"),
               {"u": user.id, "d": f"proposal#{pid} {body.name}"[:300]})
    db.commit()
    return {"id": pid, "ok": True}


@router.get("/proposals")
def list_proposals(scope: str = "mine", status: str | None = None,
                   user: User = Depends(current_user), db: Session = Depends(get_db)):
    params: dict = {}
    if scope == "team":
        if not is_manager(db, user):
            raise HTTPException(403, "只有管理者可以查看团队申报")
        where = "p.company_id=:cid"
        params["cid"] = user.company_id
    else:
        where = "p.user_id=:uid"
        params["uid"] = user.id
    if status:
        where += " AND p.status=:st"
        params["st"] = status
    rows = _rows(db.execute(text(f"""
        SELECT p.*, cc.name AS customer_name, u.real_name AS user_name,
               u.position AS user_position, rv.real_name AS reviewer_name,
               pr.name AS project_name
        FROM project_proposals p
        LEFT JOIN companies cc ON cc.id=p.customer_company_id
        JOIN users u ON u.id=p.user_id
        LEFT JOIN users rv ON rv.id=p.reviewed_by
        LEFT JOIN projects pr ON pr.id=p.project_id
        WHERE {where}
        ORDER BY p.status<>'待审批', p.id DESC LIMIT 100"""), params).mappings())
    return {"total": len(rows), "items": rows}


@router.post("/proposals/{pid}/review")
def review_proposal(pid: int, body: ProposalReviewIn, user: User = Depends(current_user),
                    db: Session = Depends(get_db)):
    p = db.execute(text("SELECT * FROM project_proposals WHERE id=:i"),
                   {"i": pid}).mappings().first()
    if not p:
        raise HTTPException(404, "申报不存在")
    if user.role_code != "admin" and user.company_id and p["company_id"] != user.company_id:
        raise HTTPException(403, "只能审批本公司的申报")
    if not is_manager(db, user):
        raise HTTPException(403, "只有管理者可以审批立项")
    if p["user_id"] == user.id:
        raise HTTPException(400, "不能审批自己的申报")
    if p["status"] != "待审批":
        raise HTTPException(409, f"该申报已处理（{p['status']}）")
    if body.approve:
        owner = body.owner_id or p["user_id"]
        db.execute(text("""INSERT INTO projects(company_id,customer_company_id,name,stage,status,
                           owner_id,due_date,description,created_by)
                           VALUES (:c,:cc,:n,'需求确认','进行中',:o,:due,:d,:by)"""),
                   {"c": p["company_id"], "cc": p["customer_company_id"], "n": p["name"],
                    "o": owner, "due": p["expected_due_date"], "d": p["description"],
                    "by": user.id})
        new_pid = db.execute(text("SELECT LAST_INSERT_ID()")).scalar()
        for uid in {owner, p["user_id"]}:
            db.execute(text("INSERT IGNORE INTO project_members(project_id,user_id,role) VALUES (:p,:u,'成员')"),
                       {"p": new_pid, "u": uid})
        db.execute(text("""UPDATE project_proposals
                           SET status='已批准', project_id=:np, reviewed_by=:u,
                               review_note=:n, reviewed_at=NOW() WHERE id=:i"""),
                   {"np": new_pid, "u": user.id, "n": body.note, "i": pid})
        status, out_pid = "已批准", new_pid
    else:
        db.execute(text("""UPDATE project_proposals
                           SET status='已驳回', reviewed_by=:u, review_note=:n, reviewed_at=NOW()
                           WHERE id=:i"""), {"u": user.id, "n": body.note, "i": pid})
        status, out_pid = "已驳回", None
    db.execute(text("INSERT INTO audit_logs(user_id,action,detail) VALUES (:u,'proposal.review',:d)"),
               {"u": user.id, "d": f"proposal#{pid} {status}"[:300]})
    db.commit()
    return {"ok": True, "status": status, "project_id": out_pid}


@router.delete("/proposals/{pid}")
def withdraw_proposal(pid: int, user: User = Depends(current_user),
                      db: Session = Depends(get_db)):
    p = db.execute(text("SELECT * FROM project_proposals WHERE id=:i AND user_id=:u"),
                   {"i": pid, "u": user.id}).mappings().first()
    if not p:
        raise HTTPException(404, "申报不存在")
    if p["status"] != "待审批":
        raise HTTPException(409, f"申报已处理（{p['status']}），不能撤回")
    db.execute(text("UPDATE project_proposals SET status='已撤回' WHERE id=:i"), {"i": pid})
    db.commit()
    return {"ok": True}


# ---------------------------------------------------------------- 任务
class TaskIn(BaseModel):
    project_id: int
    title: str = Field(min_length=2, max_length=120)
    description: str | None = None
    assignee_id: int | None = None
    priority: str = "中"
    due_date: date | None = None


@router.get("/tasks")
def list_tasks(project_id: int | None = None, mine: bool = False, status: str | None = None,
               user: User = Depends(current_user), db: Session = Depends(get_db)):
    where, params = _visible_project_sql(db, user)
    sql = f"""SELECT t.*, p.name AS project_name, p.customer_company_id,
                     c.name AS customer_name, u.real_name AS assignee_name,
                     DATEDIFF(t.due_date,CURDATE()) AS days_left
              FROM tasks t JOIN projects p ON p.id=t.project_id
              LEFT JOIN companies c ON c.id=p.customer_company_id
              LEFT JOIN users u ON u.id=t.assignee_id
              WHERE {where}"""
    if project_id:
        sql += " AND t.project_id=:pid"
        params["pid"] = project_id
    if mine:
        sql += " AND t.assignee_id=:me"
        params["me"] = user.id
    if status:
        sql += " AND t.status=:st"
        params["st"] = status
    sql += " ORDER BY t.status<>'已完成', t.due_date IS NULL, t.due_date, t.id DESC LIMIT 300"
    rows = _rows(db.execute(text(sql), params).mappings())
    counts = {s: 0 for s in TASK_STATUS}
    for r in rows:
        if r["status"] in counts:
            counts[r["status"]] += 1
    return {"total": len(rows), "items": rows, "counts": counts}


@router.post("/tasks", status_code=201)
def create_task(body: TaskIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    where, params = _visible_project_sql(db, user)
    params["pid"] = body.project_id
    p = db.execute(text(f"SELECT p.* FROM projects p WHERE p.id=:pid AND {where}"),
                   params).mappings().first()
    if not p:
        raise HTTPException(404, "项目不存在")
    if not is_manager(db, user) and p["owner_id"] != user.id:
        raise HTTPException(403, "只有负责人或管理者可以派活")
    assignee = body.assignee_id or user.id
    db.execute(text("""INSERT INTO tasks(project_id,title,description,assignee_id,creator_id,
                       status,priority,due_date) VALUES (:p,:t,:d,:a,:c,'待开始',:pr,:due)"""),
               {"p": body.project_id, "t": body.title, "d": body.description, "a": assignee,
                "c": user.id, "pr": body.priority, "due": body.due_date})
    tid = db.execute(text("SELECT LAST_INSERT_ID()")).scalar()
    db.execute(text("INSERT IGNORE INTO project_members(project_id,user_id) VALUES (:p,:u)"),
               {"p": body.project_id, "u": assignee})
    db.commit()
    return {"id": tid, "ok": True}


class TaskPatch(BaseModel):
    title: str | None = None
    status: str | None = None
    progress: int | None = Field(default=None, ge=0, le=100)
    assignee_id: int | None = None
    priority: str | None = None
    due_date: date | None = None
    description: str | None = None


@router.patch("/tasks/{tid}")
def patch_task(tid: int, body: TaskPatch, user: User = Depends(current_user),
               db: Session = Depends(get_db)):
    where, params = _visible_project_sql(db, user)
    params["tid"] = tid
    t = db.execute(text(f"""SELECT t.*, p.owner_id FROM tasks t JOIN projects p ON p.id=t.project_id
                            WHERE t.id=:tid AND {where}"""), params).mappings().first()
    if not t:
        raise HTTPException(404, "任务不存在")
    allowed = (is_manager(db, user) or t["owner_id"] == user.id or t["assignee_id"] == user.id
               or user.role_code == "admin")
    if not allowed:
        raise HTTPException(403, "无权修改该任务")
    sets, vals = [], {"tid": tid}
    if body.status is not None:
        if body.status not in TASK_STATUS:
            raise HTTPException(422, "状态不合法")
        sets.append("status=:status")
        vals["status"] = body.status
        if body.status == "已完成":
            sets.append("progress=100")
            sets.append("done_at=NOW()")
    for f in ("title", "assignee_id", "priority", "due_date", "description"):
        v = getattr(body, f)
        if v is not None:
            sets.append(f"{f}=:{f}")
            vals[f] = v
    if body.progress is not None:
        sets.append("progress=:progress")
        vals["progress"] = body.progress
    if not sets:
        return {"ok": True}
    db.execute(text(f"UPDATE tasks SET {','.join(sets)} WHERE id=:tid"), vals)
    db.commit()
    return {"ok": True}


# ---------------------------------------------------------------- 汇报
class ReportIn(BaseModel):
    project_id: int | None = None
    type: str = "日报"
    content: str = Field(min_length=2, max_length=1000)
    progress: int | None = Field(default=None, ge=0, le=100)


@router.get("/reports")
def list_reports(scope: str = "mine", type: str | None = None, project_id: int | None = None,
                 user: User = Depends(current_user), db: Session = Depends(get_db)):
    where, params = "1=1", {}
    if scope == "team":
        if not is_manager(db, user):
            raise HTTPException(403, "只有管理者可以查看团队汇报")
        subs = subordinate_ids(db, user) or [user.id]
        where = "r.user_id IN :ids".replace(":ids", "(" + ",".join(str(int(x)) for x in subs) + ")")
    else:
        where = "r.user_id=:uid"
        params["uid"] = user.id
    if type:
        where += " AND r.type=:tp"
        params["tp"] = type
    if project_id:
        where += " AND r.project_id=:pid"
        params["pid"] = project_id
    rows = _rows(db.execute(text(f"""
        SELECT r.*, u.real_name AS user_name, p.name AS project_name,
               rv.real_name AS reviewer_name
        FROM reports r JOIN users u ON u.id=r.user_id
        LEFT JOIN projects p ON p.id=r.project_id
        LEFT JOIN users rv ON rv.id=r.reviewed_by
        WHERE {where} ORDER BY r.id DESC LIMIT 200"""), params).mappings())
    return {"total": len(rows), "items": rows, "pending": sum(1 for r in rows if not r["reviewed_by"])}


@router.post("/reports", status_code=201)
def create_report(body: ReportIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    if body.type not in ("日报", "周报", "进度"):
        raise HTTPException(422, "汇报类型不合法")
    db.execute(text("""INSERT INTO reports(user_id,project_id,type,content,progress)
                       VALUES (:u,:p,:t,:c,:g)"""),
               {"u": user.id, "p": body.project_id, "t": body.type, "c": body.content,
                "g": body.progress})
    rid = db.execute(text("SELECT LAST_INSERT_ID()")).scalar()
    if body.project_id and body.progress is not None:
        db.execute(text("UPDATE projects SET progress=:g WHERE id=:p"),
                   {"g": body.progress, "p": body.project_id})
    db.commit()
    return {"id": rid, "ok": True}


class ReviewIn(BaseModel):
    review_note: str = Field(min_length=1, max_length=300)


@router.post("/reports/{rid}/review")
def review_report(rid: int, body: ReviewIn, user: User = Depends(current_user),
                  db: Session = Depends(get_db)):
    r = db.execute(text("SELECT * FROM reports WHERE id=:i"), {"i": rid}).mappings().first()
    if not r:
        raise HTTPException(404, "汇报不存在")
    if not is_manager(db, user):
        raise HTTPException(403, "只有管理者可以点评")
    if r["user_id"] not in subordinate_ids(db, user) and r["user_id"] != user.id and user.role_code != "admin":
        raise HTTPException(403, "只能点评自己下级的汇报")
    db.execute(text("""UPDATE reports SET reviewed_by=:u, review_note=:n, reviewed_at=NOW()
                       WHERE id=:i"""), {"u": user.id, "n": body.review_note, "i": rid})
    db.commit()
    return {"ok": True}


# ---------------------------------------------------------------- 客户跟进
class FollowIn(BaseModel):
    company_id: int
    type: str = "电话"
    content: str = Field(min_length=2, max_length=500)
    next_at: date | None = None


@router.get("/followups")
def list_followups(company_id: int | None = None, user: User = Depends(current_user),
                   db: Session = Depends(get_db)):
    where, params = "1=1", {}
    if company_id:
        where += " AND f.company_id=:c"
        params["c"] = company_id
    if not is_manager(db, user):
        where += " AND f.user_id=:u"
        params["u"] = user.id
    rows = _rows(db.execute(text(f"""
        SELECT f.*, u.real_name AS user_name, c.name AS company_name
        FROM company_followups f JOIN users u ON u.id=f.user_id
        LEFT JOIN companies c ON c.id=f.company_id
        WHERE {where} ORDER BY f.id DESC LIMIT 200"""), params).mappings())
    return {"total": len(rows), "items": rows}


@router.post("/followups", status_code=201)
def add_followup(body: FollowIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    if body.type not in ("电话", "拜访", "微信", "邮件", "会议"):
        raise HTTPException(422, "跟进方式不合法")
    db.execute(text("""INSERT INTO company_followups(company_id,user_id,type,content,next_at)
                       VALUES (:c,:u,:t,:x,:n)"""),
               {"c": body.company_id, "u": user.id, "t": body.type, "x": body.content,
                "n": body.next_at})
    db.commit()
    return {"ok": True}


# ---------------------------------------------------------------- 今日待办
@router.get("/agenda")
def agenda(user: User = Depends(current_user), db: Session = Depends(get_db)):
    mine, params = [], {"uid": user.id}
    # 我的任务（未完成，按截止排序）
    tasks = _rows(db.execute(text("""
        SELECT t.id,t.title,t.status,t.due_date,DATEDIFF(t.due_date,CURDATE()) days_left,
               p.id project_id,p.name project_name,c.name customer_name
        FROM tasks t JOIN projects p ON p.id=t.project_id
        LEFT JOIN companies c ON c.id=p.customer_company_id
        WHERE t.assignee_id=:uid AND t.status<>'已完成'
        ORDER BY t.due_date IS NULL, t.due_date LIMIT 20"""), params).mappings())
    # 合同到期（我公司是服务商或客户方）
    contracts = _rows(db.execute(text("""
        SELECT ct.id,ct.contract_no,ct.title,ct.due_date,DATEDIFF(ct.due_date,CURDATE()) days_left
        FROM contracts ct
        WHERE (ct.provider_company_id=:cid OR ct.customer_company_id=:cid)
          AND ct.due_date IS NOT NULL AND ct.status NOT IN ('已完成','已终止')
        ORDER BY ct.due_date LIMIT 10"""), {"cid": user.company_id}).mappings()) if user.company_id else []
    # 待点评：下级的汇报
    pending_reports = []
    if is_manager(db, user):
        subs = subordinate_ids(db, user) or [user.id]
        ids = ",".join(str(int(x)) for x in subs)
        pending_reports = _rows(db.execute(text(f"""
            SELECT r.id,r.type,r.content,r.created_at,u.real_name user_name,p.name project_name
            FROM reports r JOIN users u ON u.id=r.user_id LEFT JOIN projects p ON p.id=r.project_id
            WHERE r.user_id IN ({ids}) AND r.reviewed_by IS NULL
            ORDER BY r.id DESC LIMIT 10""")).mappings())
    unread = db.execute(text("""
        SELECT COUNT(*) FROM messages m
        JOIN conversation_members cm ON cm.conversation_id=m.conversation_id AND cm.user_id=:u
        WHERE m.from_user_id<>:u AND (cm.last_read_at IS NULL OR m.created_at>cm.last_read_at)"""),
        {"u": user.id}).scalar() or 0
    # 待审批：员工申请加入项目
    pending_apps = []
    mgr = is_manager(db, user)
    if mgr and user.company_id:
        pending_apps = _rows(db.execute(text("""
            SELECT a.id, a.reason, a.created_at, u.real_name AS user_name, u.position AS user_position,
                   p.id AS project_id, p.name AS project_name
            FROM project_applications a
            JOIN projects p ON p.id=a.project_id
            JOIN users u ON u.id=a.user_id
            WHERE a.status='待审批' AND p.company_id=:cid
            ORDER BY a.id DESC LIMIT 20"""), {"cid": user.company_id}).mappings())
    # 待审批：员工申报的新项目
    pending_proposals = []
    if mgr and user.company_id:
        pending_proposals = _rows(db.execute(text("""
            SELECT pp.id, pp.name, pp.description, pp.created_at, u.real_name AS user_name,
                   cc.name AS customer_name
            FROM project_proposals pp JOIN users u ON u.id=pp.user_id
            LEFT JOIN companies cc ON cc.id=pp.customer_company_id
            WHERE pp.status='待审批' AND pp.company_id=:cid
            ORDER BY pp.id DESC LIMIT 20"""), {"cid": user.company_id}).mappings())
    return {"tasks": tasks, "contracts": contracts, "pending_reports": pending_reports,
            "pending_apps": pending_apps, "pending_proposals": pending_proposals,
            "unread": unread, "is_manager": mgr}


# ---------------------------------------------------------------- 显示偏好
class PrefsIn(BaseModel):
    font: str | None = None
    width: str | None = None
    density: str | None = None
    palette: str | None = None


@router.get("/me/prefs")
def get_prefs(user: User = Depends(current_user)):
    try:
        return json.loads(user.ui_prefs or "{}")
    except Exception:
        return {}


@router.put("/me/prefs")
def put_prefs(body: PrefsIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    cur = {}
    try:
        cur = json.loads(user.ui_prefs or "{}")
    except Exception:
        cur = {}
    for k, v in body.dict(exclude_none=True).items():
        cur[k] = v
    db.execute(text("UPDATE users SET ui_prefs=:p WHERE id=:u"),
               {"p": json.dumps(cur, ensure_ascii=False), "u": user.id})
    db.commit()
    return cur
