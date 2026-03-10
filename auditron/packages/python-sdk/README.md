# Auditron Python SDK

`auditron-sdk` is the public Python client for sending immutable Auditron action events from agent runtimes.

## Install

```bash
pip install auditron-sdk
```

## Usage

```python
from auditron import AuditronClient

with AuditronClient(
    base_url="https://api.your-domain.com",
    api_key="ldg_...",
    workspace_slug="acme",
) as client:
    client.log_action(
        agent_id="support-agent",
        action_type="ticket.reply",
        context={"ticket_id": "1234"},
        output={"status": "sent"},
    )
```

## CLI

```bash
auditron doctor --base-url https://api.your-domain.com
auditron log-action --base-url https://api.your-domain.com --api-key ldg_... --workspace acme --agent-id support-agent --action-type ticket.reply --context '{"ticket_id":"1234"}' --output '{"status":"sent"}'
```