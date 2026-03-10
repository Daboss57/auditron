import uuid
from datetime import datetime, timezone

from sqlalchemy import JSON, Boolean, DateTime, ForeignKey, String, Text, event
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ledger_api.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Workspace(Base):
    __tablename__ = "workspaces"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    slug: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    display_name: Mapped[str] = mapped_column(String(200))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    actions: Mapped[list["ActionLog"]] = relationship(back_populates="workspace")
    api_keys: Mapped[list["WorkspaceApiKey"]] = relationship(back_populates="workspace")


class WorkspaceApiKey(Base):
    __tablename__ = "workspace_api_keys"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    workspace_id: Mapped[str] = mapped_column(ForeignKey("workspaces.id"), index=True)
    name: Mapped[str] = mapped_column(String(120))
    key_prefix: Mapped[str] = mapped_column(String(24), index=True)
    key_hash: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    last_used_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    workspace: Mapped[Workspace] = relationship(back_populates="api_keys")


class ActionLog(Base):
    __tablename__ = "action_logs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    workspace_id: Mapped[str] = mapped_column(ForeignKey("workspaces.id"), index=True)
    trace_id: Mapped[str | None] = mapped_column(String(100), index=True, nullable=True)
    parent_action_id: Mapped[str | None] = mapped_column(String(36), index=True, nullable=True)
    origin_instruction_id: Mapped[str | None] = mapped_column(String(100), index=True, nullable=True)
    agent_id: Mapped[str] = mapped_column(String(100), index=True)
    action_type: Mapped[str] = mapped_column(String(100), index=True)
    action_target: Mapped[str | None] = mapped_column(String(255), nullable=True)
    confidence_score: Mapped[str | None] = mapped_column(String(50), nullable=True)
    business_rule: Mapped[str | None] = mapped_column(String(255), nullable=True)
    context: Mapped[dict] = mapped_column(JSON)
    output: Mapped[dict] = mapped_column(JSON)
    action_metadata: Mapped[dict] = mapped_column("metadata", JSON, default=dict)
    reversible: Mapped[bool] = mapped_column(Boolean, default=False)
    rollback_reference: Mapped[str | None] = mapped_column(Text, nullable=True)
    approval_status: Mapped[str | None] = mapped_column(String(50), nullable=True)
    approval_actor: Mapped[str | None] = mapped_column(String(255), nullable=True)
    approval_rationale: Mapped[str | None] = mapped_column(Text, nullable=True)
    previous_entry_hash: Mapped[str | None] = mapped_column(String(64), nullable=True)
    entry_hash: Mapped[str] = mapped_column(String(64), unique=True)
    signature: Mapped[str] = mapped_column(String(64))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)

    workspace: Mapped[Workspace] = relationship(back_populates="actions")


def _block_mutation(mapper, connection, target):
    raise ValueError("Action logs are append-only and cannot be modified or deleted")


event.listen(ActionLog, "before_update", _block_mutation)
event.listen(ActionLog, "before_delete", _block_mutation)
