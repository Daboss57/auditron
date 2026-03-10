"""Slack approval workflow — notifications and interactive callback handling."""

import hashlib
import hmac
import json
import time
from typing import Any

import httpx

from ledger_api.config import settings


def is_approval_required(action_type: str) -> bool:
    """Check whether an action type matches any configured approval-required rules."""
    import fnmatch

    return any(
        fnmatch.fnmatch(action_type, rule) for rule in settings.slack_approval_rules
    )


def send_approval_notification(action_data: dict[str, Any]) -> bool:
    """Send an approval-required notification to Slack (synchronous).

    Uses Bot Token + channel if configured, otherwise falls back to Incoming
    Webhook.  In webhook-only mode the message includes a dashboard link
    instead of interactive buttons (Slack webhooks don't support actions blocks).
    """
    bot_token = settings.slack_bot_token
    channel = settings.slack_channel
    webhook_url = settings.slack_webhook_url

    if not webhook_url and not bot_token:
        return False

    action_id = action_data.get("action_id", "unknown")
    dashboard_link = (
        f"{settings.dashboard_url}/dashboard/actions?highlight={action_id}"
    )

    blocks: list[dict[str, Any]] = [
        {
            "type": "header",
            "text": {
                "type": "plain_text",
                "text": "AI Agent Action Requires Approval",
                "emoji": True,
            },
        },
        {
            "type": "section",
            "fields": [
                {
                    "type": "mrkdwn",
                    "text": f"*Agent:*\n{action_data.get('agent_id', 'Unknown')}",
                },
                {
                    "type": "mrkdwn",
                    "text": f"*Action:*\n{action_data.get('action_type', 'Unknown')}",
                },
                {
                    "type": "mrkdwn",
                    "text": f"*Target:*\n{action_data.get('action_target', 'N/A')}",
                },
                {
                    "type": "mrkdwn",
                    "text": f"*Rule:*\n{action_data.get('business_rule', 'N/A')}",
                },
            ],
        },
        {"type": "divider"},
        {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": f"<{dashboard_link}|View in Dashboard>",
            },
        },
    ]

    # Bot token path — interactive buttons
    if bot_token and channel:
        blocks.append(
            {
                "type": "actions",
                "elements": [
                    {
                        "type": "button",
                        "text": {"type": "plain_text", "text": "Approve", "emoji": True},
                        "style": "primary",
                        "action_id": "ledger_approve",
                        "value": json.dumps({"action_id": action_id}),
                    },
                    {
                        "type": "button",
                        "text": {"type": "plain_text", "text": "Deny", "emoji": True},
                        "style": "danger",
                        "action_id": "ledger_deny",
                        "value": json.dumps({"action_id": action_id}),
                    },
                ],
            }
        )
        with httpx.Client(timeout=10) as client:
            resp = client.post(
                "https://slack.com/api/chat.postMessage",
                headers={"Authorization": f"Bearer {bot_token}"},
                json={"channel": channel, "blocks": blocks},
            )
            return resp.is_success
    else:
        # Webhook-only — notification with dashboard link
        with httpx.Client(timeout=10) as client:
            resp = client.post(webhook_url, json={"blocks": blocks})
            return resp.is_success


def verify_slack_signature(body: bytes, timestamp: str, signature: str) -> bool:
    """Verify that an incoming request was actually sent by Slack."""
    if not settings.slack_signing_secret:
        return False
    if abs(time.time() - int(timestamp)) > 300:
        return False
    sig_basestring = f"v0:{timestamp}:{body.decode('utf-8')}"
    expected = "v0=" + hmac.new(
        settings.slack_signing_secret.encode("utf-8"),
        sig_basestring.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()
    return hmac.compare_digest(expected, signature)


def parse_interaction_payload(payload_json: str) -> dict[str, Any]:
    """Parse the JSON payload from a Slack interactive callback."""
    payload = json.loads(payload_json)
    action = payload.get("actions", [{}])[0]
    user = payload.get("user", {})
    return {
        "action_id": action.get("action_id", ""),
        "value": json.loads(action.get("value", "{}")),
        "user_id": user.get("id", ""),
        "user_name": user.get("username", ""),
    }
