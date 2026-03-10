from __future__ import annotations

from typing import Any

import httpx


class AuditronClient:
    def __init__(self, base_url: str, api_key: str, workspace_slug: str, timeout: float = 5.0):
        self.base_url = base_url.rstrip("/")
        self.workspace_slug = workspace_slug
        self.session = httpx.Client(
            base_url=self.base_url,
            timeout=timeout,
            headers={"x-api-key": api_key},
        )

    def log_action(
        self,
        *,
        agent_id: str,
        action_type: str,
        context: dict[str, Any],
        output: dict[str, Any],
        metadata: dict[str, Any] | None = None,
        trace_id: str | None = None,
        parent_action_id: str | None = None,
        origin_instruction_id: str | None = None,
        action_target: str | None = None,
        confidence_score: str | None = None,
        business_rule: str | None = None,
        reversible: bool = False,
        rollback_reference: str | None = None,
        approval_status: str | None = None,
        approval_actor: str | None = None,
        approval_rationale: str | None = None,
    ) -> dict[str, Any]:
        response = self.session.post(
            f"/api/v1/workspaces/{self.workspace_slug}/actions",
            json={
                "trace_id": trace_id,
                "parent_action_id": parent_action_id,
                "origin_instruction_id": origin_instruction_id,
                "agent_id": agent_id,
                "action_type": action_type,
                "action_target": action_target,
                "confidence_score": confidence_score,
                "business_rule": business_rule,
                "context": context,
                "output": output,
                "metadata": metadata or {},
                "reversible": reversible,
                "rollback_reference": rollback_reference,
                "approval_status": approval_status,
                "approval_actor": approval_actor,
                "approval_rationale": approval_rationale,
            },
        )
        response.raise_for_status()
        return response.json()

    def close(self) -> None:
        self.session.close()

    def __enter__(self) -> "AuditronClient":
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.close()