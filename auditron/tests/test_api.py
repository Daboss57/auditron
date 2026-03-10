from fastapi.testclient import TestClient

from ledger_api.main import app


client = TestClient(app)
headers = {"x-api-key": "local-dev-key"}


def test_workspace_creation_and_action_ingestion_and_export():
    workspace_response = client.post(
        "/api/v1/workspaces",
        headers=headers,
        json={"slug": "acme", "display_name": "Acme"},
    )
    assert workspace_response.status_code in (200, 201)

    action_response = client.post(
        "/api/v1/workspaces/acme/actions",
        headers=headers,
        json={
            "agent_id": "agent-1",
            "action_type": "email.send",
            "context": {"recipient": "user@example.com"},
            "output": {"status": "queued"},
            "metadata": {"channel": "support"},
            "reversible": True,
            "rollback_reference": "email:123",
        },
    )
    assert action_response.status_code == 201
    action_body = action_response.json()
    assert action_body["entry_hash"]
    assert action_body["signature"]

    export_response = client.get("/api/v1/workspaces/acme/actions/export", headers=headers)
    assert export_response.status_code == 200
    export_body = export_response.json()
    assert export_body["action_count"] >= 1

    replay_response = client.get("/api/v1/workspaces/acme/replay", headers=headers)
    assert replay_response.status_code == 200
    replay_body = replay_response.json()
    assert len(replay_body["events"]) >= 1