"""Gather evidence from action logs for SOC 2 compliance controls."""

from collections import defaultdict
from datetime import datetime
from typing import Any

from sqlalchemy.orm import Session

from ledger_api.config import settings
from ledger_api.integrity import verify_chain
from ledger_api.models import ActionLog
from ledger_api.services import list_actions
from ledger_api.soc2.controls import CONTROLS, UNIVERSAL_CONTROL_IDS, match_action_type


def _action_to_payload(action: ActionLog) -> dict[str, Any]:
    """Reconstruct the original payload dict used for hash computation."""
    return {
        "trace_id": action.trace_id,
        "parent_action_id": action.parent_action_id,
        "origin_instruction_id": action.origin_instruction_id,
        "agent_id": action.agent_id,
        "action_type": action.action_type,
        "action_target": action.action_target,
        "confidence_score": action.confidence_score,
        "business_rule": action.business_rule,
        "context": action.context,
        "output": action.output,
        "metadata": action.action_metadata,
        "reversible": action.reversible,
        "rollback_reference": action.rollback_reference,
        "approval_status": action.approval_status,
        "approval_actor": action.approval_actor,
        "approval_rationale": action.approval_rationale,
    }


def gather_evidence(
    db: Session,
    workspace_slug: str,
    from_time: datetime | None = None,
    to_time: datetime | None = None,
) -> dict[str, Any]:
    """Gather and structure SOC 2 evidence from the action log."""
    actions = list_actions(db, workspace_slug, from_time=from_time, to_time=to_time)

    control_evidence: dict[str, list[dict[str, Any]]] = defaultdict(list)

    for action in actions:
        matched = match_action_type(action.action_type)
        # Every action is evidence for universal controls
        for ctrl_id in UNIVERSAL_CONTROL_IDS:
            if ctrl_id not in [c["id"] for c in matched]:
                matched.append(CONTROLS[ctrl_id])

        entry = {
            "action_id": action.id,
            "agent_id": action.agent_id,
            "action_type": action.action_type,
            "action_target": action.action_target,
            "timestamp": action.created_at.isoformat() if action.created_at else None,
            "approval_status": action.approval_status,
            "approval_actor": action.approval_actor,
            "reversible": action.reversible,
            "entry_hash": action.entry_hash,
        }

        for ctrl in matched:
            control_evidence[ctrl["id"]].append(entry)

    # Build chain for integrity verification
    chain_entries = [
        {
            "payload": _action_to_payload(a),
            "entry_hash": a.entry_hash,
            "signature": a.signature,
        }
        for a in actions
    ]

    chain_verified = (
        verify_chain(settings.ledger_signing_secret, chain_entries)
        if chain_entries
        else True
    )

    return {
        "workspace_slug": workspace_slug,
        "period": {
            "from": from_time.isoformat() if from_time else None,
            "to": to_time.isoformat() if to_time else None,
        },
        "total_actions": len(actions),
        "all_controls": list(CONTROLS.keys()),
        "controls": {
            ctrl_id: {
                "control": CONTROLS[ctrl_id],
                "evidence_count": len(entries),
                "evidence": entries[:50],
            }
            for ctrl_id, entries in sorted(control_evidence.items())
        },
        "chain_integrity": {
            "verified": chain_verified,
            "total_entries": len(chain_entries),
        },
        "generated_at": datetime.now().isoformat(),
    }
