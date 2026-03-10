"""initial schema

Revision ID: 20260309_0001
Revises:
Create Date: 2026-03-09 00:00:00
"""

from alembic import op
import sqlalchemy as sa


revision = "20260309_0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "workspaces",
        sa.Column("id", sa.String(length=36), primary_key=True, nullable=False),
        sa.Column("slug", sa.String(length=100), nullable=False),
        sa.Column("display_name", sa.String(length=200), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_workspaces_slug", "workspaces", ["slug"], unique=True)

    op.create_table(
        "workspace_api_keys",
        sa.Column("id", sa.String(length=36), primary_key=True, nullable=False),
        sa.Column("workspace_id", sa.String(length=36), sa.ForeignKey("workspaces.id"), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("key_prefix", sa.String(length=24), nullable=False),
        sa.Column("key_hash", sa.String(length=64), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("last_used_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_workspace_api_keys_workspace_id", "workspace_api_keys", ["workspace_id"], unique=False)
    op.create_index("ix_workspace_api_keys_key_prefix", "workspace_api_keys", ["key_prefix"], unique=False)
    op.create_index("ix_workspace_api_keys_key_hash", "workspace_api_keys", ["key_hash"], unique=True)

    op.create_table(
        "action_logs",
        sa.Column("id", sa.String(length=36), primary_key=True, nullable=False),
        sa.Column("workspace_id", sa.String(length=36), sa.ForeignKey("workspaces.id"), nullable=False),
        sa.Column("trace_id", sa.String(length=100), nullable=True),
        sa.Column("parent_action_id", sa.String(length=36), nullable=True),
        sa.Column("origin_instruction_id", sa.String(length=100), nullable=True),
        sa.Column("agent_id", sa.String(length=100), nullable=False),
        sa.Column("action_type", sa.String(length=100), nullable=False),
        sa.Column("action_target", sa.String(length=255), nullable=True),
        sa.Column("confidence_score", sa.String(length=50), nullable=True),
        sa.Column("business_rule", sa.String(length=255), nullable=True),
        sa.Column("context", sa.JSON(), nullable=False),
        sa.Column("output", sa.JSON(), nullable=False),
        sa.Column("metadata", sa.JSON(), nullable=False),
        sa.Column("reversible", sa.Boolean(), nullable=False),
        sa.Column("rollback_reference", sa.Text(), nullable=True),
        sa.Column("approval_status", sa.String(length=50), nullable=True),
        sa.Column("approval_actor", sa.String(length=255), nullable=True),
        sa.Column("approval_rationale", sa.Text(), nullable=True),
        sa.Column("previous_entry_hash", sa.String(length=64), nullable=True),
        sa.Column("entry_hash", sa.String(length=64), nullable=False),
        sa.Column("signature", sa.String(length=64), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_action_logs_workspace_id", "action_logs", ["workspace_id"], unique=False)
    op.create_index("ix_action_logs_trace_id", "action_logs", ["trace_id"], unique=False)
    op.create_index("ix_action_logs_parent_action_id", "action_logs", ["parent_action_id"], unique=False)
    op.create_index("ix_action_logs_origin_instruction_id", "action_logs", ["origin_instruction_id"], unique=False)
    op.create_index("ix_action_logs_agent_id", "action_logs", ["agent_id"], unique=False)
    op.create_index("ix_action_logs_action_type", "action_logs", ["action_type"], unique=False)
    op.create_index("ix_action_logs_created_at", "action_logs", ["created_at"], unique=False)
    op.create_index("ix_action_logs_entry_hash", "action_logs", ["entry_hash"], unique=True)


def downgrade() -> None:
    op.drop_index("ix_action_logs_entry_hash", table_name="action_logs")
    op.drop_index("ix_action_logs_created_at", table_name="action_logs")
    op.drop_index("ix_action_logs_action_type", table_name="action_logs")
    op.drop_index("ix_action_logs_agent_id", table_name="action_logs")
    op.drop_index("ix_action_logs_origin_instruction_id", table_name="action_logs")
    op.drop_index("ix_action_logs_parent_action_id", table_name="action_logs")
    op.drop_index("ix_action_logs_trace_id", table_name="action_logs")
    op.drop_index("ix_action_logs_workspace_id", table_name="action_logs")
    op.drop_table("action_logs")

    op.drop_index("ix_workspace_api_keys_key_hash", table_name="workspace_api_keys")
    op.drop_index("ix_workspace_api_keys_key_prefix", table_name="workspace_api_keys")
    op.drop_index("ix_workspace_api_keys_workspace_id", table_name="workspace_api_keys")
    op.drop_table("workspace_api_keys")

    op.drop_index("ix_workspaces_slug", table_name="workspaces")
    op.drop_table("workspaces")