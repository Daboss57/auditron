import hashlib
import fnmatch
import secrets
from datetime import datetime, timezone
from typing import Iterable

from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from ledger_api.config import settings
from ledger_api.integrity import build_payload_fingerprint, compute_entry_hash, sign_entry
from ledger_api.models import ActionLog, Workspace, WorkspaceApiKey
from ledger_api.schemas import ActionLogCreate


class WorkspaceNotFoundError(ValueError):
    pass


class WorkspaceApiKeyNotFoundError(ValueError):
    pass


class ActionLogNotFoundError(ValueError):
    pass


class RollbackNotSupportedError(ValueError):
    pass


def create_workspace(db: Session, slug: str, display_name: str) -> Workspace:
    workspace = Workspace(slug=slug, display_name=display_name)
    db.add(workspace)
    db.commit()
    db.refresh(workspace)
    return workspace


def list_workspaces(db: Session) -> list[Workspace]:
    statement = select(Workspace).order_by(Workspace.created_at.asc())
    return list(db.scalars(statement))


def get_workspace_by_slug(db: Session, workspace_slug: str) -> Workspace | None:
    statement = select(Workspace).where(Workspace.slug == workspace_slug)
    return db.scalar(statement)


def _hash_api_key(api_key: str) -> str:
    return hashlib.sha256(api_key.encode("utf-8")).hexdigest()


def create_workspace_api_key(
    db: Session,
    workspace_slug: str,
    name: str,
) -> tuple[WorkspaceApiKey, str]:
    workspace = get_workspace_by_slug(db, workspace_slug)
    if workspace is None:
        raise WorkspaceNotFoundError(workspace_slug)

    raw_key = f"ldg_{secrets.token_urlsafe(24)}"
    key = WorkspaceApiKey(
        workspace_id=workspace.id,
        name=name,
        key_prefix=raw_key[:12],
        key_hash=_hash_api_key(raw_key),
    )
    db.add(key)
    db.commit()
    db.refresh(key)
    return key, raw_key


def list_workspace_api_keys(db: Session, workspace_slug: str) -> list[WorkspaceApiKey]:
    workspace = get_workspace_by_slug(db, workspace_slug)
    if workspace is None:
        raise WorkspaceNotFoundError(workspace_slug)

    statement = (
        select(WorkspaceApiKey)
        .where(WorkspaceApiKey.workspace_id == workspace.id)
        .order_by(WorkspaceApiKey.created_at.desc())
    )
    return list(db.scalars(statement))


def revoke_workspace_api_key(db: Session, workspace_slug: str, key_id: str) -> WorkspaceApiKey:
    workspace = get_workspace_by_slug(db, workspace_slug)
    if workspace is None:
        raise WorkspaceNotFoundError(workspace_slug)

    key = db.scalar(
        select(WorkspaceApiKey).where(
            WorkspaceApiKey.id == key_id,
            WorkspaceApiKey.workspace_id == workspace.id,
        )
    )
    if key is None:
        raise WorkspaceApiKeyNotFoundError(key_id)

    key.is_active = False
    db.commit()
    db.refresh(key)
    return key


def authenticate_workspace_api_key(db: Session, workspace_slug: str, presented_key: str) -> bool:
    workspace = get_workspace_by_slug(db, workspace_slug)
    if workspace is None:
        return False

    hashed = _hash_api_key(presented_key)
    key = db.scalar(
        select(WorkspaceApiKey).where(
            WorkspaceApiKey.workspace_id == workspace.id,
            WorkspaceApiKey.key_hash == hashed,
            WorkspaceApiKey.is_active.is_(True),
        )
    )
    if key is None:
        return False

    key.last_used_at = datetime.now(timezone.utc)
    db.commit()
    return True


def _get_last_workspace_action(db: Session, workspace_id: str) -> ActionLog | None:
    statement = (
        select(ActionLog)
        .where(ActionLog.workspace_id == workspace_id)
        .order_by(ActionLog.created_at.desc())
        .limit(1)
    )
    return db.scalar(statement)


def get_action_by_id(db: Session, workspace_slug: str, action_id: str) -> ActionLog:
    workspace = get_workspace_by_slug(db, workspace_slug)
    if workspace is None:
        raise WorkspaceNotFoundError(workspace_slug)

    action = db.scalar(
        select(ActionLog).where(
            ActionLog.id == action_id,
            ActionLog.workspace_id == workspace.id,
        )
    )
    if action is None:
        raise ActionLogNotFoundError(action_id)
    return action


def _rollback_requires_approval(action: ActionLog) -> bool:
    return any(fnmatch.fnmatch(action.action_type, rule) for rule in settings.slack_approval_rules)


def _get_related_rollback_actions(db: Session, workspace_id: str, action_id: str) -> list[ActionLog]:
    statement = (
        select(ActionLog)
        .where(
            ActionLog.workspace_id == workspace_id,
            ActionLog.parent_action_id == action_id,
            ActionLog.action_type.in_(["rollback.requested", "rollback.executed", "rollback.denied"]),
        )
        .order_by(ActionLog.created_at.asc())
    )
    return list(db.scalars(statement))


def _derive_rollback_status(action: ActionLog, related_actions: list[ActionLog]) -> str:
    if not action.reversible or not action.rollback_reference:
        return "not_supported"
    if not related_actions:
        return "approval_required" if _rollback_requires_approval(action) else "available"

    latest = related_actions[-1]
    if latest.action_type == "rollback.executed":
        return "executed"
    if latest.action_type == "rollback.denied":
        return "denied"
    return "approval_pending"


def list_rollback_manifest(db: Session, workspace_slug: str) -> list[dict]:
    workspace = get_workspace_by_slug(db, workspace_slug)
    if workspace is None:
        raise WorkspaceNotFoundError(workspace_slug)

    actions = list_actions(db, workspace_slug)
    manifest: list[dict] = []
    for action in actions:
        if not action.reversible:
            continue
        related = _get_related_rollback_actions(db, workspace.id, action.id)
        status = _derive_rollback_status(action, related)
        latest = related[-1] if related else None
        manifest.append(
            {
                "action_id": action.id,
                "created_at": action.created_at,
                "agent_id": action.agent_id,
                "action_type": action.action_type,
                "action_target": action.action_target,
                "business_rule": action.business_rule,
                "reversible": action.reversible,
                "rollback_reference": action.rollback_reference,
                "approval_status": action.approval_status,
                "rollback_status": status,
                "rollback_requires_approval": _rollback_requires_approval(action),
                "latest_rollback_action_id": latest.id if latest else None,
                "latest_rollback_status": latest.approval_status if latest else None,
            }
        )
    return manifest


def build_rollback_plan(db: Session, workspace_slug: str, action_id: str) -> dict:
    action = get_action_by_id(db, workspace_slug, action_id)
    workspace = get_workspace_by_slug(db, workspace_slug)
    assert workspace is not None
    related = _get_related_rollback_actions(db, workspace.id, action.id)
    status = _derive_rollback_status(action, related)

    if not action.reversible:
        reason = "This action is not marked reversible."
    elif not action.rollback_reference:
        reason = "This action has no rollback reference, so no compensating stub can be generated."
    elif status == "executed":
        reason = "A rollback stub has already been executed for this action."
    elif status == "approval_pending":
        reason = "A rollback request is pending approval."
    elif status == "approval_required":
        reason = "This rollback is guarded and must be approved before execution."
    else:
        reason = "This action can be rolled back with a compensating stub."

    return {
        "action": action,
        "can_rollback": status in {"available", "approval_required"},
        "rollback_status": status,
        "rollback_requires_approval": _rollback_requires_approval(action),
        "rollback_reference": action.rollback_reference,
        "reason": reason,
        "related_actions": related,
    }


def create_rollback_stub(
    db: Session,
    workspace_slug: str,
    action_id: str,
    rationale: str | None = None,
) -> tuple[ActionLog, str]:
    plan = build_rollback_plan(db, workspace_slug, action_id)
    action: ActionLog = plan["action"]
    rollback_status: str = plan["rollback_status"]
    if rollback_status == "not_supported":
        raise RollbackNotSupportedError(action_id)
    if rollback_status in {"executed", "approval_pending"}:
        raise RollbackNotSupportedError(action_id)

    requires_approval = plan["rollback_requires_approval"]
    rollback_action = log_action(
        db,
        workspace_slug,
        ActionLogCreate(
            trace_id=f"rollback-{action.id}",
            parent_action_id=action.id,
            agent_id="ledger-remediation",
            action_type="rollback.requested" if requires_approval else "rollback.executed",
            action_target=action.action_target,
            business_rule=action.business_rule,
            context={
                "original_action_id": action.id,
                "original_action_type": action.action_type,
                "rollback_reference": action.rollback_reference,
            },
            output={
                "status": "approval_pending" if requires_approval else "stub_executed",
                "mode": "stub",
            },
            metadata={
                "rationale": rationale,
                "stub": True,
            },
            reversible=False,
            rollback_reference=None,
            approval_status="pending_approval" if requires_approval else "approved",
            approval_actor="system" if not requires_approval else None,
            approval_rationale=rationale,
        ),
    )
    return rollback_action, ("approval_pending" if requires_approval else "executed")


def log_action(db: Session, workspace_slug: str, action_in: ActionLogCreate) -> ActionLog:
    workspace = get_workspace_by_slug(db, workspace_slug)
    if workspace is None:
        raise WorkspaceNotFoundError(workspace_slug)

    last_action = _get_last_workspace_action(db, workspace.id)
    payload = action_in.model_dump(mode="json")
    payload_fingerprint = build_payload_fingerprint(payload)
    previous_hash = last_action.entry_hash if last_action else None
    entry_hash = compute_entry_hash(previous_hash, payload_fingerprint)
    signature = sign_entry(settings.ledger_signing_secret, entry_hash)
    action_metadata = payload.pop("metadata")

    action = ActionLog(
        workspace_id=workspace.id,
        action_metadata=action_metadata,
        previous_entry_hash=previous_hash,
        entry_hash=entry_hash,
        signature=signature,
        **payload,
    )

    db.add(action)
    db.commit()
    db.refresh(action)
    return action


def list_actions(
    db: Session,
    workspace_slug: str,
    agent_id: str | None = None,
    action_type: str | None = None,
    from_time: datetime | None = None,
    to_time: datetime | None = None,
) -> list[ActionLog]:
    workspace = get_workspace_by_slug(db, workspace_slug)
    if workspace is None:
        raise WorkspaceNotFoundError(workspace_slug)

    statement: Select[tuple[ActionLog]] = select(ActionLog).where(ActionLog.workspace_id == workspace.id)
    if agent_id:
        statement = statement.where(ActionLog.agent_id == agent_id)
    if action_type:
        statement = statement.where(ActionLog.action_type == action_type)
    if from_time:
        statement = statement.where(ActionLog.created_at >= from_time)
    if to_time:
        statement = statement.where(ActionLog.created_at <= to_time)

    statement = statement.order_by(ActionLog.created_at.asc())
    return list(db.scalars(statement))


def build_replay(actions: Iterable[ActionLog]) -> list[dict]:
    replay = []
    for action in actions:
        replay.append(
            {
                "timestamp": action.created_at,
                "agent_id": action.agent_id,
                "action_type": action.action_type,
                "action_target": action.action_target,
                "business_rule": action.business_rule,
                "approval_status": action.approval_status,
                "reversible": action.reversible,
                "summary": {
                    "context": action.context,
                    "output": action.output,
                    "metadata": action.action_metadata,
                },
            }
        )
    return replay
