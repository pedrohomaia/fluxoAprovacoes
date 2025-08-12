from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Text, Integer, DateTime, ForeignKey, JSON, Boolean
from sqlalchemy.sql import func
from .db import Base
import uuid

def gen_uuid():
    return str(uuid.uuid4())

class User(Base):
    __tablename__ = "users"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=gen_uuid)
    email: Mapped[str] = mapped_column(String, unique=True, index=True)
    name: Mapped[str] = mapped_column(String)
    role: Mapped[str] = mapped_column(String)  # requester, manager, finance, admin
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

class ApprovalFlow(Base):
    __tablename__ = "approval_flow"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=gen_uuid)
    name: Mapped[str] = mapped_column(String)
    version: Mapped[int] = mapped_column(Integer, default=1)
    steps: Mapped[list["ApprovalStep"]] = relationship(back_populates="flow", cascade="all, delete-orphan", order_by="ApprovalStep.step_order")

class ApprovalStep(Base):
    __tablename__ = "approval_step"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=gen_uuid)
    flow_id: Mapped[str] = mapped_column(String, ForeignKey("approval_flow.id", ondelete="CASCADE"))
    step_order: Mapped[int] = mapped_column(Integer)
    approver_role: Mapped[str] = mapped_column(String)  # manager, finance
    sla_hours: Mapped[int] = mapped_column(Integer, default=24)
    flow: Mapped["ApprovalFlow"] = relationship(back_populates="steps")

class RequestModel(Base):
    __tablename__ = "request"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=gen_uuid)
    type: Mapped[str] = mapped_column(String)  # maintenance, purchase
    title: Mapped[str] = mapped_column(String)
    payload: Mapped[dict] = mapped_column(JSON)
    requester_id: Mapped[str] = mapped_column(String, ForeignKey("users.id"))
    flow_id: Mapped[str] = mapped_column(String, ForeignKey("approval_flow.id"))
    current_step: Mapped[int] = mapped_column(Integer, default=1)
    status: Mapped[str] = mapped_column(String, default="draft")  # draft,in_review,approved,rejected,cancelled
    created_at: Mapped["DateTime"] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped["DateTime"] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    version: Mapped[int] = mapped_column(Integer, default=0)

class ApprovalDecision(Base):
    __tablename__ = "approval_decision"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=gen_uuid)
    request_id: Mapped[str] = mapped_column(String, ForeignKey("request.id", ondelete="CASCADE"))
    step_order: Mapped[int] = mapped_column(Integer)
    decided_by: Mapped[str | None] = mapped_column(String, ForeignKey("users.id"))
    decision: Mapped[str] = mapped_column(String)  # approved, rejected
    comment: Mapped[str | None] = mapped_column(Text)
    decided_at: Mapped["DateTime"] = mapped_column(DateTime(timezone=True), server_default=func.now())

class WebhookSubscription(Base):
    __tablename__ = "webhook_subscription"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=gen_uuid)
    event: Mapped[str] = mapped_column(String)
    target_url: Mapped[str] = mapped_column(String)
    secret: Mapped[str] = mapped_column(String)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

class AuditLog(Base):
    __tablename__ = "audit_log"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    request_id: Mapped[str | None] = mapped_column(String)
    actor_id: Mapped[str | None] = mapped_column(String)
    action: Mapped[str] = mapped_column(String)
    meta: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped["DateTime"] = mapped_column(DateTime(timezone=True), server_default=func.now())

