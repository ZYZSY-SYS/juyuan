from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from ..core.security import create_token, verify_password
from ..models.models import User
from .deps import current_user, get_db

router = APIRouter(prefix="/api/auth", tags=["auth"])


class LoginIn(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=6, max_length=64)


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: dict


@router.post("/login", response_model=TokenOut)
def login(body: LoginIn, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.username == body.username))
    if not user or not verify_password(body.password, user.password_hash):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "用户名或密码错误")
    token = create_token(user.id, user.role_code, user.department_id)
    has_sub = db.execute(text("SELECT 1 FROM users WHERE supervisor_id=:u AND is_active=1 LIMIT 1"),
                         {"u": user.id}).first() is not None
    is_manager = bool(user.role_code == "admin" or user.is_owner or has_sub)
    return {"access_token": token,
            "user": {"id": user.id, "name": user.real_name, "role": user.role_code,
                     "department_id": user.department_id,
                     "company_id": user.company_id,
                     "account_type": user.account_type or "worker",
                     "is_manager": is_manager,
                     "is_owner": bool(user.is_owner),
                     "perms": (user.perms or "").split(",") if user.perms else []}}


@router.get("/me")
def me(user: User = Depends(current_user)):
    return {"id": user.id, "username": user.username, "name": user.real_name,
            "role": user.role_code, "department_id": user.department_id,
            "company_id": user.company_id,
            "account_type": user.account_type or "worker",
            "is_manager": bool(user.role_code == "admin" or user.is_owner)}