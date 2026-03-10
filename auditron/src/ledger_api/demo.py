from __future__ import annotations

import random
from datetime import datetime, timedelta, timezone
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ledger_api.models import ActionLog
from ledger_api.schemas import ActionLogCreate
from ledger_api.services import create_workspace, get_workspace_by_slug, log_action

WORKSPACE_SLUG = "acme"
WORKSPACE_NAME = "Acme Corp"

AGENTS = [
    "support-agent",
    "billing-agent",
    "deploy-agent",
    "data-agent",
    "security-agent",
]

ACTION_TEMPLATES: list[dict[str, Any]] = [
    {
        "action_type": "auth.login",
        "action_target": "user:admin@acme.com",
        "context": {"ip": "203.0.113.42", "method": "sso"},
        "output": {"granted": True},
        "metadata": {"provider": "okta"},
        "reversible": False,
    },
    {
        "action_type": "auth.mfa_verify",
        "action_target": "user:admin@acme.com",
        "context": {"factor": "totp"},
        "output": {"verified": True},
        "metadata": {},
        "reversible": False,
    },
    {
        "action_type": "access.grant",
        "action_target": "role:billing-admin",
        "context": {"user": "finance@acme.com"},
        "output": {"role_id": "r-42"},
        "metadata": {"approved_by": "cto"},
        "reversible": True,
        "rollback_reference": "access:r-42",
    },
    {
        "action_type": "permission.update",
        "action_target": "policy:data-export",
        "context": {"old": "deny", "new": "allow"},
        "output": {"policy_version": 3},
        "metadata": {},
        "reversible": True,
    },
    {
        "action_type": "token.create",
        "action_target": "api-key:sdk-prod",
        "context": {"scope": "read:actions"},
        "output": {"key_prefix": "lk_prod_"},
        "metadata": {"expires_in": "90d"},
        "reversible": True,
        "rollback_reference": "token:lk_prod_abc",
    },
    {
        "action_type": "user.deactivate",
        "action_target": "user:former-employee@acme.com",
        "context": {"reason": "offboarding"},
        "output": {"deactivated": True},
        "metadata": {"ticket": "HR-1234"},
        "reversible": True,
    },
    {
        "action_type": "api_key.revoke",
        "action_target": "api-key:old-sdk",
        "context": {"reason": "rotation"},
        "output": {"revoked": True},
        "metadata": {},
        "reversible": False,
    },
    {
        "action_type": "monitor.check",
        "action_target": "service:payments-api",
        "context": {"latency_ms": 142},
        "output": {"healthy": True},
        "metadata": {"region": "us-east-1"},
        "reversible": False,
    },
    {
        "action_type": "audit.export",
        "action_target": "workspace:acme",
        "context": {"format": "csv", "rows": 1500},
        "output": {"file_size_kb": 240},
        "metadata": {},
        "reversible": False,
    },
    {
        "action_type": "health.check",
        "action_target": "service:email-gateway",
        "context": {"check": "smtp"},
        "output": {"status": "ok"},
        "metadata": {},
        "reversible": False,
    },
    {
        "action_type": "anomaly.detect",
        "action_target": "agent:data-agent",
        "context": {"type": "unusual_volume", "count": 3200},
        "output": {"severity": "medium"},
        "metadata": {"baseline": 800},
        "reversible": False,
    },
    {
        "action_type": "alert.trigger",
        "action_target": "rule:high-value-refund",
        "context": {"amount": 4999.99},
        "output": {"notified": ["ops@acme.com"]},
        "metadata": {},
        "reversible": False,
    },
    {
        "action_type": "incident.open",
        "action_target": "INC-2024-007",
        "context": {"title": "Elevated API errors"},
        "output": {"priority": "P2"},
        "metadata": {"pager": True},
        "reversible": False,
    },
    {
        "action_type": "rollback.execute",
        "action_target": "deploy:v2.3.1",
        "context": {"reason": "error rate spike"},
        "output": {"rolled_back_to": "v2.3.0"},
        "metadata": {},
        "reversible": False,
    },
    {
        "action_type": "incident.resolve",
        "action_target": "INC-2024-007",
        "context": {"resolution": "config fix applied"},
        "output": {"duration_min": 37},
        "metadata": {},
        "reversible": False,
    },
    {
        "action_type": "notification.send",
        "action_target": "channel:ops-alerts",
        "context": {"message": "Incident resolved"},
        "output": {"delivered": True},
        "metadata": {"platform": "slack"},
        "reversible": False,
    },
    {
        "action_type": "deploy.production",
        "action_target": "service:payments-api",
        "context": {"version": "v2.4.0", "commit": "abc1234"},
        "output": {"status": "success"},
        "metadata": {"ci_build": 4521},
        "reversible": True,
        "rollback_reference": "deploy:v2.3.1",
    },
    {
        "action_type": "config.update",
        "action_target": "feature-flag:new-checkout",
        "context": {"old_value": False, "new_value": True},
        "output": {"propagated": True},
        "metadata": {"environment": "production"},
        "reversible": True,
    },
    {
        "action_type": "migration.run",
        "action_target": "db:users",
        "context": {"migration": "add_mfa_column"},
        "output": {"rows_affected": 12400},
        "metadata": {"duration_s": 2.3},
        "reversible": True,
        "rollback_reference": "migration:20240601_rollback",
    },
    {
        "action_type": "release.publish",
        "action_target": "sdk:v3.0.0",
        "context": {"changelog_items": 14},
        "output": {"published": True},
        "metadata": {"registry": "npm"},
        "reversible": False,
    },
    {
        "action_type": "email.send",
        "action_target": "user:customer@example.com",
        "context": {"template": "welcome", "recipient": "customer@example.com"},
        "output": {"status": "delivered"},
        "metadata": {"campaign": "onboarding"},
        "reversible": False,
    },
    {
        "action_type": "payment.refund",
        "action_target": "txn:ch_abc123",
        "context": {"amount": 49.99, "currency": "usd"},
        "output": {"refund_id": "re_xyz"},
        "metadata": {"reason": "customer_request"},
        "reversible": False,
        "approval_status": "approved",
        "approval_actor": "finance-lead",
    },
    {
        "action_type": "data.export",
        "action_target": "dataset:customer-analytics",
        "context": {"format": "parquet", "rows": 50000},
        "output": {"file_url": "s3://exports/analytics.parquet"},
        "metadata": {"requester": "data-team"},
        "reversible": False,
    },
    {
        "action_type": "file.delete",
        "action_target": "s3://uploads/temp/batch-42",
        "context": {"file_count": 230},
        "output": {"deleted": True},
        "metadata": {"policy": "30-day-retention"},
        "reversible": False,
        "approval_status": "pending_approval",
    },
    {
        "action_type": "record.update",
        "action_target": "customer:cust_001",
        "context": {"field": "email", "old": "old@example.com", "new": "new@example.com"},
        "output": {"updated": True},
        "metadata": {"source": "support-ticket"},
        "reversible": True,
        "rollback_reference": "record:cust_001:email:old@example.com",
    },
]

BUSINESS_RULES = [
    "customer-data-policy-v2",
    "pci-dss-requirement-3.4",
    "gdpr-article-17",
    "internal-sla-response-time",
    "change-management-policy",
    None,
    None,
    None,
]


def seed_demo_workspace(
    db: Session,
    workspace_slug: str = WORKSPACE_SLUG,
    display_name: str = WORKSPACE_NAME,
    action_count: int = 60,
) -> dict[str, Any]:
    workspace = get_workspace_by_slug(db, workspace_slug)
    created_workspace = False
    if workspace is None:
        workspace = create_workspace(db, workspace_slug, display_name)
        created_workspace = True

    existing_actions = db.scalar(
        select(func.count(ActionLog.id)).where(ActionLog.workspace_id == workspace.id)
    ) or 0
    if existing_actions > 0:
        return {
            "workspace_slug": workspace_slug,
            "workspace_created": created_workspace,
            "seeded": False,
            "action_count": existing_actions,
        }

    now = datetime.now(timezone.utc)
    random.seed(7)

    for index in range(action_count):
        template = random.choice(ACTION_TEMPLATES)
        action = log_action(
            db,
            workspace_slug,
            ActionLogCreate(
                trace_id=f"demo-{index:04d}",
                agent_id=random.choice(AGENTS),
                action_type=template["action_type"],
                action_target=template.get("action_target"),
                confidence_score=str(round(random.uniform(0.72, 0.99), 2)),
                business_rule=random.choice(BUSINESS_RULES),
                context=template.get("context", {}),
                output=template.get("output", {}),
                metadata=template.get("metadata", {}),
                reversible=template.get("reversible", False),
                rollback_reference=template.get("rollback_reference"),
                approval_status=template.get("approval_status"),
                approval_actor=template.get("approval_actor"),
                approval_rationale=template.get("approval_rationale"),
            ),
        )
        created_at = now - timedelta(
            days=random.uniform(0, 7),
            hours=random.uniform(0, 23),
            minutes=random.uniform(0, 59),
        )
        db.execute(
            ActionLog.__table__.update()
            .where(ActionLog.__table__.c.id == action.id)
            .values(created_at=created_at)
        )
        db.commit()

    return {
        "workspace_slug": workspace_slug,
        "workspace_created": created_workspace,
        "seeded": True,
        "action_count": action_count,
    }