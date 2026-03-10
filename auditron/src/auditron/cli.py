from __future__ import annotations

import argparse
import json
import sys

import httpx

from auditron.client import AuditronClient


def _json_object(value: str) -> dict:
    try:
        parsed = json.loads(value)
    except json.JSONDecodeError as exc:
        raise argparse.ArgumentTypeError(f"Invalid JSON: {exc}") from exc
    if not isinstance(parsed, dict):
        raise argparse.ArgumentTypeError("Expected a JSON object")
    return parsed


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="auditron")
    subparsers = parser.add_subparsers(dest="command", required=True)

    doctor = subparsers.add_parser("doctor", help="Verify API connectivity")
    doctor.add_argument("--base-url", required=True)

    log_action = subparsers.add_parser("log-action", help="Send an action event")
    log_action.add_argument("--base-url", required=True)
    log_action.add_argument("--api-key", required=True)
    log_action.add_argument("--workspace", required=True)
    log_action.add_argument("--agent-id", required=True)
    log_action.add_argument("--action-type", required=True)
    log_action.add_argument("--action-target")
    log_action.add_argument("--business-rule")
    log_action.add_argument("--reversible", action="store_true")
    log_action.add_argument("--rollback-reference")
    log_action.add_argument("--context", default="{}", type=_json_object)
    log_action.add_argument("--output", default="{}", type=_json_object)
    log_action.add_argument("--metadata", default="{}", type=_json_object)

    return parser


def _run_doctor(base_url: str) -> int:
    response = httpx.get(f"{base_url.rstrip('/')}/health", timeout=5.0)
    response.raise_for_status()
    payload = response.json()
    print(json.dumps({"status": "ok", "health": payload}, indent=2))
    return 0


def _run_log_action(args: argparse.Namespace) -> int:
    with AuditronClient(
        base_url=args.base_url,
        api_key=args.api_key,
        workspace_slug=args.workspace,
    ) as client:
        payload = client.log_action(
            agent_id=args.agent_id,
            action_type=args.action_type,
            action_target=args.action_target,
            business_rule=args.business_rule,
            context=args.context,
            output=args.output,
            metadata=args.metadata,
            reversible=args.reversible,
            rollback_reference=args.rollback_reference,
        )
    print(json.dumps(payload, indent=2, default=str))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "doctor":
            return _run_doctor(args.base_url)
        if args.command == "log-action":
            return _run_log_action(args)
        parser.error("Unknown command")
        return 2
    except httpx.HTTPError as exc:
        print(f"auditron error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())