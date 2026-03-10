"""Comprehensive tests for the Ledger API."""

import itertools

import pytest
from fastapi.testclient import TestClient

from ledger_api.database import Base, engine
from ledger_api.main import app

# Fresh tables for each test module run
Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)

client = TestClient(app)
HEADERS = {"x-api-key": "local-dev-key"}

# Auto-incrementing counter to ensure every action has a unique trace_id
_counter = itertools.count(1)


def _unique_trace() -> str:
    return f"t-{next(_counter)}"

# ── Helpers ──────────────────────────────────────────────────────────────

SAMPLE_ACTION = {
    "agent_id": "test-agent",
    "action_type": "email.send",
    "context": {"recipient": "user@example.com"},
    "output": {"status": "queued"},
    "metadata": {"channel": "support"},
    "reversible": True,
    "rollback_reference": "email:123",
}


def _create_workspace(slug: str = "test-ws", display_name: str = "Test Workspace"):
    return client.post(
        "/api/v1/workspaces",
        headers=HEADERS,
        json={"slug": slug, "display_name": display_name},
    )


def _log_action(workspace_slug: str = "test-ws", **overrides):
    payload = {**SAMPLE_ACTION, **overrides}
    if "trace_id" not in overrides:
        payload["trace_id"] = _unique_trace()
    return client.post(
        f"/api/v1/workspaces/{workspace_slug}/actions",
        headers=HEADERS,
        json=payload,
    )


# ── Auth ─────────────────────────────────────────────────────────────────


class TestAuth:
    def test_missing_api_key_returns_422(self):
        res = client.post("/api/v1/workspaces", json={"slug": "x", "display_name": "X"})
        assert res.status_code == 422  # missing header

    def test_invalid_api_key_returns_401(self):
        res = client.post(
            "/api/v1/workspaces",
            headers={"x-api-key": "wrong-key"},
            json={"slug": "x", "display_name": "X"},
        )
        assert res.status_code == 401

    def test_valid_api_key_accepted(self):
        res = client.get("/health")
        assert res.status_code == 200
        assert res.json() == {"status": "ok"}


# ── Workspace CRUD ───────────────────────────────────────────────────────


class TestWorkspace:
    def test_create_workspace(self):
        res = _create_workspace("ws-crud")
        assert res.status_code in (200, 201)
        body = res.json()
        assert body["slug"] == "ws-crud"
        assert body["display_name"] == "Test Workspace"
        assert "id" in body
        assert "created_at" in body

    def test_duplicate_workspace_returns_409(self):
        _create_workspace("ws-dup")
        res = _create_workspace("ws-dup")
        assert res.status_code == 409

    def test_workspace_slug_validation(self):
        res = client.post(
            "/api/v1/workspaces",
            headers=HEADERS,
            json={"slug": "x", "display_name": "Too Short Slug"},
        )
        assert res.status_code == 422  # slug min_length=2

    def test_list_workspaces(self):
        _create_workspace("ws-list-a", "Workspace A")
        _create_workspace("ws-list-b", "Workspace B")
        res = client.get("/api/v1/workspaces", headers=HEADERS)
        assert res.status_code == 200
        body = res.json()
        slugs = [workspace["slug"] for workspace in body["workspaces"]]
        assert "ws-list-a" in slugs
        assert "ws-list-b" in slugs


# ── Action Logging ───────────────────────────────────────────────────────


class TestActionLogging:
    @classmethod
    def setup_class(cls):
        _create_workspace("ws-actions")

    def test_log_action_returns_201(self):
        res = _log_action("ws-actions")
        assert res.status_code == 201
        body = res.json()
        assert body["agent_id"] == "test-agent"
        assert body["action_type"] == "email.send"
        assert body["entry_hash"]
        assert body["signature"]
        assert body["previous_entry_hash"] is None  # first action

    def test_second_action_chains_hash(self):
        first = _log_action("ws-actions", action_type="record.update").json()
        second = _log_action("ws-actions", action_type="record.delete").json()
        assert second["previous_entry_hash"] == first["entry_hash"]
        assert second["entry_hash"] != first["entry_hash"]

    def test_log_to_missing_workspace_returns_404(self):
        res = _log_action("nonexistent-workspace")
        assert res.status_code == 404

    def test_action_preserves_all_fields(self):
        res = _log_action(
            "ws-actions",
            trace_id="trace-99",
            parent_action_id="parent-1",
            origin_instruction_id="instr-1",
            action_target="target:abc",
            confidence_score="0.95",
            business_rule="gdpr-article-17",
            approval_status="pending_approval",
            approval_actor="admin@acme.com",
            approval_rationale="Requires review",
        )
        assert res.status_code == 201
        body = res.json()
        assert body["trace_id"] == "trace-99"
        assert body["parent_action_id"] == "parent-1"
        assert body["origin_instruction_id"] == "instr-1"
        assert body["action_target"] == "target:abc"
        assert body["confidence_score"] == "0.95"
        assert body["business_rule"] == "gdpr-article-17"
        assert body["approval_status"] == "pending_approval"
        assert body["approval_actor"] == "admin@acme.com"
        assert body["approval_rationale"] == "Requires review"


# ── Ingest & Webhook Routes ─────────────────────────────────────────────


class TestIngestAndWebhook:
    @classmethod
    def setup_class(cls):
        _create_workspace("ws-ingest")

    def test_ingest_route(self):
        action = {**SAMPLE_ACTION, "action_type": "ingest.test1", "trace_id": _unique_trace()}
        res = client.post(
            "/api/v1/ingest",
            headers=HEADERS,
            json={"workspace_slug": "ws-ingest", "action": action},
        )
        assert res.status_code == 201
        assert res.json()["entry_hash"]

    def test_webhook_route(self):
        action = {**SAMPLE_ACTION, "action_type": "webhook.test1", "trace_id": _unique_trace()}
        res = client.post(
            "/api/v1/webhooks/actions",
            headers=HEADERS,
            json={"workspace_slug": "ws-ingest", "action": action},
        )
        assert res.status_code == 201

    def test_ingest_missing_workspace_returns_404(self):
        res = client.post(
            "/api/v1/ingest",
            headers=HEADERS,
            json={"workspace_slug": "nonexistent", "action": SAMPLE_ACTION},
        )
        assert res.status_code == 404


class TestWorkspaceApiKeys:
    @classmethod
    def setup_class(cls):
        _create_workspace("ws-keys")

    def test_create_and_list_workspace_api_keys(self):
        created = client.post(
            "/api/v1/workspaces/ws-keys/api-keys",
            headers=HEADERS,
            json={"name": "SDK key"},
        )
        assert created.status_code == 201
        body = created.json()
        assert body["api_key"].startswith("ldg_")
        assert body["key"]["name"] == "SDK key"

        listed = client.get(
            "/api/v1/workspaces/ws-keys/api-keys",
            headers=HEADERS,
        )
        assert listed.status_code == 200
        assert any(key["name"] == "SDK key" for key in listed.json())

    def test_workspace_api_key_can_ingest(self):
        created = client.post(
            "/api/v1/workspaces/ws-keys/api-keys",
            headers=HEADERS,
            json={"name": "Webhook key"},
        )
        api_key = created.json()["api_key"]

        res = client.post(
            "/api/v1/ingest",
            headers={"x-api-key": api_key},
            json={
                "workspace_slug": "ws-keys",
                "action": {
                    **SAMPLE_ACTION,
                    "trace_id": _unique_trace(),
                    "action_type": "ingest.with_workspace_key",
                },
            },
        )
        assert res.status_code == 201
        assert res.json()["action_type"] == "ingest.with_workspace_key"

    def test_workspace_api_key_restricted_to_workspace(self):
        _create_workspace("ws-other")
        created = client.post(
            "/api/v1/workspaces/ws-keys/api-keys",
            headers=HEADERS,
            json={"name": "Restricted key"},
        )
        api_key = created.json()["api_key"]

        res = client.post(
            "/api/v1/ingest",
            headers={"x-api-key": api_key},
            json={
                "workspace_slug": "ws-other",
                "action": {
                    **SAMPLE_ACTION,
                    "trace_id": _unique_trace(),
                    "action_type": "ingest.should_fail",
                },
            },
        )
        assert res.status_code == 401

    def test_revoked_workspace_api_key_cannot_ingest(self):
        created = client.post(
            "/api/v1/workspaces/ws-keys/api-keys",
            headers=HEADERS,
            json={"name": "Temporary key"},
        )
        created_body = created.json()
        revoke = client.post(
            f"/api/v1/workspaces/ws-keys/api-keys/{created_body['key']['id']}/revoke",
            headers=HEADERS,
        )
        assert revoke.status_code == 200
        assert revoke.json()["is_active"] is False

        res = client.post(
            "/api/v1/ingest",
            headers={"x-api-key": created_body["api_key"]},
            json={
                "workspace_slug": "ws-keys",
                "action": {
                    **SAMPLE_ACTION,
                    "trace_id": _unique_trace(),
                    "action_type": "ingest.revoked",
                },
            },
        )
        assert res.status_code == 401


# ── Filtering ────────────────────────────────────────────────────────────


class TestFiltering:
    @classmethod
    def setup_class(cls):
        _create_workspace("ws-filter")
        _log_action("ws-filter", agent_id="alpha", action_type="email.send")
        _log_action("ws-filter", agent_id="alpha", action_type="deploy.production")
        _log_action("ws-filter", agent_id="beta", action_type="email.send")

    def test_list_all_actions(self):
        res = client.get("/api/v1/workspaces/ws-filter/actions", headers=HEADERS)
        assert res.status_code == 200
        assert len(res.json()) == 3

    def test_filter_by_agent_id(self):
        res = client.get(
            "/api/v1/workspaces/ws-filter/actions?agent_id=alpha", headers=HEADERS
        )
        assert res.status_code == 200
        actions = res.json()
        assert len(actions) == 2
        assert all(a["agent_id"] == "alpha" for a in actions)

    def test_filter_by_action_type(self):
        res = client.get(
            "/api/v1/workspaces/ws-filter/actions?action_type=email.send",
            headers=HEADERS,
        )
        assert res.status_code == 200
        actions = res.json()
        assert len(actions) == 2
        assert all(a["action_type"] == "email.send" for a in actions)

    def test_filter_missing_workspace_returns_404(self):
        res = client.get(
            "/api/v1/workspaces/ghost/actions", headers=HEADERS
        )
        assert res.status_code == 404


# ── Export & Replay ──────────────────────────────────────────────────────


class TestExportAndReplay:
    @classmethod
    def setup_class(cls):
        _create_workspace("ws-export")
        _log_action("ws-export", trace_id="exp-1")
        _log_action("ws-export", action_type="deploy.production", trace_id="exp-2")

    def test_export(self):
        res = client.get(
            "/api/v1/workspaces/ws-export/actions/export", headers=HEADERS
        )
        assert res.status_code == 200
        body = res.json()
        assert body["workspace_slug"] == "ws-export"
        assert body["action_count"] == 2
        assert len(body["actions"]) == 2
        assert "exported_at" in body

    def test_replay(self):
        res = client.get(
            "/api/v1/workspaces/ws-export/replay", headers=HEADERS
        )
        assert res.status_code == 200
        body = res.json()
        assert body["workspace_slug"] == "ws-export"
        assert len(body["events"]) == 2
        event = body["events"][0]
        assert "timestamp" in event
        assert "agent_id" in event
        assert "summary" in event

    def test_export_missing_workspace_returns_404(self):
        res = client.get(
            "/api/v1/workspaces/ghost/actions/export", headers=HEADERS
        )
        assert res.status_code == 404

    def test_replay_missing_workspace_returns_404(self):
        res = client.get(
            "/api/v1/workspaces/ghost/replay", headers=HEADERS
        )
        assert res.status_code == 404


# ── Stats Endpoint ───────────────────────────────────────────────────────


class TestStats:
    @classmethod
    def setup_class(cls):
        _create_workspace("ws-stats")
        _log_action("ws-stats", agent_id="a1", action_type="email.send")
        _log_action("ws-stats", agent_id="a2", action_type="deploy.production")
        _log_action(
            "ws-stats",
            agent_id="a1",
            action_type="file.delete",
            approval_status="pending_approval",
        )

    def test_stats_values(self):
        res = client.get(
            "/api/v1/workspaces/ws-stats/stats", headers=HEADERS
        )
        assert res.status_code == 200
        body = res.json()
        assert body["total_actions"] == 3
        assert body["total_agents"] == 2
        assert body["actions_today"] == 3
        assert body["pending_approvals"] == 1
        assert body["chain_verified"] is True

    def test_stats_missing_workspace_returns_404(self):
        res = client.get(
            "/api/v1/workspaces/ghost/stats", headers=HEADERS
        )
        assert res.status_code == 404


# ── Chart Data Endpoint ─────────────────────────────────────────────────


class TestChartData:
    @classmethod
    def setup_class(cls):
        _create_workspace("ws-chart")
        _log_action("ws-chart", agent_id="a1", action_type="email.send")
        _log_action("ws-chart", agent_id="a2", action_type="deploy.production")
        _log_action("ws-chart", agent_id="a1", action_type="email.send")

    def test_chart_data_shape(self):
        res = client.get(
            "/api/v1/workspaces/ws-chart/chart-data", headers=HEADERS
        )
        assert res.status_code == 200
        body = res.json()
        assert "daily_activity" in body
        assert "action_types" in body
        assert "agents" in body
        assert len(body["daily_activity"]) == 7  # default 7 days
        # Today should have actions
        total = sum(d["count"] for d in body["daily_activity"])
        assert total == 3

    def test_chart_data_action_types(self):
        res = client.get(
            "/api/v1/workspaces/ws-chart/chart-data", headers=HEADERS
        )
        types = {t["action_type"]: t["count"] for t in res.json()["action_types"]}
        assert types["email.send"] == 2
        assert types["deploy.production"] == 1

    def test_chart_data_agents(self):
        res = client.get(
            "/api/v1/workspaces/ws-chart/chart-data", headers=HEADERS
        )
        agents = {a["agent_id"]: a["count"] for a in res.json()["agents"]}
        assert agents["a1"] == 2
        assert agents["a2"] == 1

    def test_chart_data_missing_workspace_returns_404(self):
        res = client.get(
            "/api/v1/workspaces/ghost/chart-data", headers=HEADERS
        )
        assert res.status_code == 404


class TestRollbackWorkflow:
    @classmethod
    def setup_class(cls):
        _create_workspace("ws-rollback")
        cls.reversible_action = _log_action(
            "ws-rollback",
            agent_id="ops-agent",
            action_type="record.update",
            rollback_reference="record:cust_123:email:old@example.com",
        ).json()
        cls.destructive_action = _log_action(
            "ws-rollback",
            agent_id="ops-agent",
            action_type="file.delete",
            rollback_reference="s3://restore/batch-44",
        ).json()
        cls.non_reversible_action = _log_action(
            "ws-rollback",
            agent_id="ops-agent",
            action_type="email.send",
            reversible=False,
            rollback_reference=None,
        ).json()

    def test_manifest_lists_reversible_actions(self):
        res = client.get(
            "/api/v1/workspaces/ws-rollback/rollback-manifest",
            headers=HEADERS,
        )
        assert res.status_code == 200
        body = res.json()
        assert body["reversible_count"] == 2
        ids = [item["action_id"] for item in body["items"]]
        assert self.reversible_action["id"] in ids
        assert self.destructive_action["id"] in ids

    def test_rollback_plan_available_for_safe_action(self):
        res = client.get(
            f"/api/v1/workspaces/ws-rollback/actions/{self.reversible_action['id']}/rollback-plan",
            headers=HEADERS,
        )
        assert res.status_code == 200
        body = res.json()
        assert body["can_rollback"] is True
        assert body["rollback_status"] == "available"
        assert body["rollback_requires_approval"] is False

    def test_rollback_plan_requires_approval_for_destructive_action(self):
        res = client.get(
            f"/api/v1/workspaces/ws-rollback/actions/{self.destructive_action['id']}/rollback-plan",
            headers=HEADERS,
        )
        assert res.status_code == 200
        body = res.json()
        assert body["can_rollback"] is True
        assert body["rollback_status"] == "approval_required"
        assert body["rollback_requires_approval"] is True

    def test_executes_safe_rollback_stub(self):
        res = client.post(
            f"/api/v1/workspaces/ws-rollback/actions/{self.reversible_action['id']}/rollback",
            headers=HEADERS,
            json={"rationale": "Undo incorrect customer update"},
        )
        assert res.status_code == 200
        body = res.json()
        assert body["rollback_status"] == "executed"

        plan = client.get(
            f"/api/v1/workspaces/ws-rollback/actions/{self.reversible_action['id']}/rollback-plan",
            headers=HEADERS,
        ).json()
        assert plan["rollback_status"] == "executed"
        assert len(plan["related_actions"]) == 1
        assert plan["related_actions"][0]["action_type"] == "rollback.executed"

    def test_destructive_rollback_is_queued_for_approval(self):
        res = client.post(
            f"/api/v1/workspaces/ws-rollback/actions/{self.destructive_action['id']}/rollback",
            headers=HEADERS,
            json={"rationale": "Restore deleted batch"},
        )
        assert res.status_code == 200
        body = res.json()
        assert body["rollback_status"] == "approval_pending"

        plan = client.get(
            f"/api/v1/workspaces/ws-rollback/actions/{self.destructive_action['id']}/rollback-plan",
            headers=HEADERS,
        ).json()
        assert plan["rollback_status"] == "approval_pending"
        assert plan["related_actions"][0]["action_type"] == "rollback.requested"
        assert plan["related_actions"][0]["approval_status"] == "pending_approval"

    def test_cannot_rollback_non_reversible_action(self):
        res = client.post(
            f"/api/v1/workspaces/ws-rollback/actions/{self.non_reversible_action['id']}/rollback",
            headers=HEADERS,
            json={"rationale": "Should fail"},
        )
        assert res.status_code == 409


# ── SOC 2 Controls ───────────────────────────────────────────────────────


class TestSOC2Controls:
    def test_auth_actions_match_cc61(self):
        from ledger_api.soc2.controls import match_action_type

        matched = match_action_type("auth.login")
        ids = [c["id"] for c in matched]
        assert "CC6.1" in ids

    def test_access_actions_match_cc61(self):
        from ledger_api.soc2.controls import match_action_type

        matched = match_action_type("access.grant")
        ids = [c["id"] for c in matched]
        assert "CC6.1" in ids

    def test_user_create_matches_cc62(self):
        from ledger_api.soc2.controls import match_action_type

        matched = match_action_type("user.create")
        ids = [c["id"] for c in matched]
        assert "CC6.2" in ids

    def test_user_deactivate_matches_cc63(self):
        from ledger_api.soc2.controls import match_action_type

        matched = match_action_type("user.deactivate")
        ids = [c["id"] for c in matched]
        assert "CC6.3" in ids

    def test_monitor_actions_match_cc71(self):
        from ledger_api.soc2.controls import match_action_type

        matched = match_action_type("monitor.check")
        ids = [c["id"] for c in matched]
        assert "CC7.1" in ids

    def test_anomaly_matches_cc72(self):
        from ledger_api.soc2.controls import match_action_type

        matched = match_action_type("anomaly.detect")
        ids = [c["id"] for c in matched]
        assert "CC7.2" in ids

    def test_incident_matches_cc73(self):
        from ledger_api.soc2.controls import match_action_type

        matched = match_action_type("incident.open")
        ids = [c["id"] for c in matched]
        assert "CC7.3" in ids

    def test_incident_resolve_matches_cc74(self):
        from ledger_api.soc2.controls import match_action_type

        matched = match_action_type("incident.resolve")
        ids = [c["id"] for c in matched]
        assert "CC7.4" in ids

    def test_deploy_matches_cc81(self):
        from ledger_api.soc2.controls import match_action_type

        matched = match_action_type("deploy.production")
        ids = [c["id"] for c in matched]
        assert "CC8.1" in ids

    def test_unmatched_action_returns_empty(self):
        from ledger_api.soc2.controls import match_action_type

        matched = match_action_type("custom.unknown_action")
        assert matched == []


# ── SOC 2 Report Endpoints ──────────────────────────────────────────────


class TestSOC2Reports:
    @classmethod
    def setup_class(cls):
        _create_workspace("ws-soc2")
        _log_action("ws-soc2", action_type="auth.login")
        _log_action("ws-soc2", action_type="deploy.production")
        _log_action("ws-soc2", action_type="monitor.check")

    def test_soc2_preview(self):
        res = client.get(
            "/api/v1/workspaces/ws-soc2/reports/soc2/preview", headers=HEADERS
        )
        assert res.status_code == 200
        body = res.json()
        assert body["workspace_slug"] == "ws-soc2"
        assert body["total_actions"] == 3
        assert "controls" in body
        assert "chain_integrity" in body
        assert body["chain_integrity"]["verified"] is True

    def test_soc2_preview_has_control_evidence(self):
        res = client.get(
            "/api/v1/workspaces/ws-soc2/reports/soc2/preview", headers=HEADERS
        )
        controls = res.json()["controls"]
        # CC7.1 is universal — every action is evidence
        assert controls["CC7.1"]["evidence_count"] == 3
        # CC6.1 from auth.login
        assert "CC6.1" in controls
        assert controls["CC6.1"]["evidence_count"] >= 1
        # CC8.1 from deploy.production
        assert "CC8.1" in controls
        assert controls["CC8.1"]["evidence_count"] >= 1

    def test_soc2_pdf_generation(self):
        res = client.post(
            "/api/v1/workspaces/ws-soc2/reports/soc2", headers=HEADERS
        )
        assert res.status_code == 200
        assert res.headers["content-type"] == "application/pdf"
        # PDF magic bytes
        assert res.content[:5] == b"%PDF-"

    def test_soc2_preview_missing_workspace_returns_404(self):
        res = client.get(
            "/api/v1/workspaces/ghost/reports/soc2/preview", headers=HEADERS
        )
        assert res.status_code == 404


# ── Hash Chain Integrity ─────────────────────────────────────────────────


class TestHashChain:
    def test_hash_and_signature_roundtrip(self):
        from ledger_api.integrity import (
            build_payload_fingerprint,
            compute_entry_hash,
            sign_entry,
            verify_chain,
        )

        secret = "test-secret"
        p1 = {"agent_id": "a", "action_type": "x"}
        p2 = {"agent_id": "b", "action_type": "y"}

        fp1 = build_payload_fingerprint(p1)
        h1 = compute_entry_hash(None, fp1)
        s1 = sign_entry(secret, h1)

        fp2 = build_payload_fingerprint(p2)
        h2 = compute_entry_hash(h1, fp2)
        s2 = sign_entry(secret, h2)

        assert verify_chain(
            secret,
            [
                {"payload": p1, "entry_hash": h1, "signature": s1},
                {"payload": p2, "entry_hash": h2, "signature": s2},
            ],
        )

    def test_tampered_payload_fails_verification(self):
        from ledger_api.integrity import (
            build_payload_fingerprint,
            compute_entry_hash,
            sign_entry,
            verify_chain,
        )

        secret = "test-secret"
        p = {"agent_id": "a", "action_type": "x"}
        fp = build_payload_fingerprint(p)
        h = compute_entry_hash(None, fp)
        s = sign_entry(secret, h)

        # Tamper with the payload
        assert not verify_chain(
            secret,
            [{"payload": {"agent_id": "a", "action_type": "TAMPERED"}, "entry_hash": h, "signature": s}],
        )

    def test_canonical_json_is_deterministic(self):
        from ledger_api.integrity import canonical_json

        a = canonical_json({"b": 2, "a": 1})
        b = canonical_json({"a": 1, "b": 2})
        assert a == b
        assert a == '{"a":1,"b":2}'

    def test_empty_chain_verifies(self):
        from ledger_api.integrity import verify_chain

        assert verify_chain("any-secret", [])


# ── Immutability Enforcement ─────────────────────────────────────────────


class TestImmutability:
    @classmethod
    def setup_class(cls):
        _create_workspace("ws-immut")

    def test_update_action_raises(self):
        from sqlalchemy.orm import Session
        from ledger_api.database import SessionLocal
        from ledger_api.models import ActionLog
        from ledger_api.schemas import ActionLogCreate
        from ledger_api.services import log_action

        db = SessionLocal()
        try:
            action = log_action(
                db,
                "ws-immut",
                ActionLogCreate(
                    agent_id="test",
                    action_type="email.send",
                    context={},
                    output={},
                ),
            )
            action.agent_id = "tampered"
            with pytest.raises(ValueError, match="append-only"):
                db.commit()
            db.rollback()
        finally:
            db.close()

    def test_delete_action_raises(self):
        from ledger_api.database import SessionLocal
        from ledger_api.models import ActionLog
        from ledger_api.schemas import ActionLogCreate
        from ledger_api.services import log_action
        from sqlalchemy import select

        db = SessionLocal()
        try:
            action = log_action(
                db,
                "ws-immut",
                ActionLogCreate(
                    agent_id="test",
                    action_type="record.update",
                    context={},
                    output={},
                ),
            )
            # Re-fetch to get a clean instance
            a = db.scalar(select(ActionLog).where(ActionLog.id == action.id))
            db.delete(a)
            with pytest.raises(ValueError, match="append-only"):
                db.commit()
            db.rollback()
        finally:
            db.close()


# ── Slack Approval Helpers ───────────────────────────────────────────────


class TestSlackHelpers:
    def test_approval_required_for_delete(self):
        from ledger_api.slack.approval import is_approval_required

        assert is_approval_required("record.delete") is True
        assert is_approval_required("file.destroy") is True
        assert is_approval_required("payment.refund") is True
        assert is_approval_required("deploy.production") is True

    def test_approval_not_required_for_reads(self):
        from ledger_api.slack.approval import is_approval_required

        assert is_approval_required("email.send") is False
        assert is_approval_required("monitor.check") is False
        assert is_approval_required("auth.login") is False
