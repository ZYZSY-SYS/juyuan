from sqlalchemy import Date, DateTime, Integer, Numeric, String, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True)
    password_hash: Mapped[str] = mapped_column(String(100))
    real_name: Mapped[str] = mapped_column(String(50))
    role_code: Mapped[str] = mapped_column(String(20))
    department_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    company_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    company_role: Mapped[str | None] = mapped_column(String(10), nullable=True)
    is_owner: Mapped[int] = mapped_column(Integer, default=0)
    perms: Mapped[str | None] = mapped_column(String(200), nullable=True)
    email: Mapped[str | None] = mapped_column(String(100), nullable=True)
    position: Mapped[str | None] = mapped_column(String(30), nullable=True)
    is_active: Mapped[int] = mapped_column(Integer, default=1)
    account_type: Mapped[str | None] = mapped_column(String(10), default="worker")
    supervisor_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    dept_name: Mapped[str | None] = mapped_column(String(50), nullable=True)
    ui_prefs: Mapped[str | None] = mapped_column(String(500), nullable=True)


class Customer(Base):
    __tablename__ = "customers"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(50))
    company: Mapped[str | None] = mapped_column(String(100), nullable=True)
    phone: Mapped[str] = mapped_column(String(20))
    industry: Mapped[str | None] = mapped_column(String(50), nullable=True)
    source: Mapped[str | None] = mapped_column(String(30), nullable=True)
    level: Mapped[str] = mapped_column(String(20), default="C")
    owner_id: Mapped[int] = mapped_column(Integer)
    department_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    company_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    company_role: Mapped[str | None] = mapped_column(String(10), nullable=True)
    is_owner: Mapped[int] = mapped_column(Integer, default=0)
    perms: Mapped[str | None] = mapped_column(String(200), nullable=True)
    email: Mapped[str | None] = mapped_column(String(100), nullable=True)
    position: Mapped[str | None] = mapped_column(String(30), nullable=True)
    created_at: Mapped[str] = mapped_column(DateTime, server_default=func.now())


class FollowUp(Base):
    __tablename__ = "follow_ups"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    customer_id: Mapped[int] = mapped_column(Integer)
    user_id: Mapped[int] = mapped_column(Integer)
    content: Mapped[str] = mapped_column(String(500))
    next_follow_at: Mapped[str | None] = mapped_column(Date, nullable=True)
    created_at: Mapped[str] = mapped_column(DateTime, server_default=func.now())