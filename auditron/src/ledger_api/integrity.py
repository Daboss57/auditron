import hashlib
import hmac
import json
from typing import Any


def canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def build_payload_fingerprint(payload: dict[str, Any]) -> str:
    return canonical_json(payload)


def compute_entry_hash(previous_hash: str | None, payload_fingerprint: str) -> str:
    base = f"{previous_hash or ''}:{payload_fingerprint}".encode("utf-8")
    return hashlib.sha256(base).hexdigest()


def sign_entry(secret: str, entry_hash: str) -> str:
    return hmac.new(secret.encode("utf-8"), entry_hash.encode("utf-8"), hashlib.sha256).hexdigest()


def verify_chain(secret: str, entries: list[dict[str, Any]]) -> bool:
    previous_hash = None
    for entry in entries:
        payload_fingerprint = build_payload_fingerprint(entry["payload"])
        expected_hash = compute_entry_hash(previous_hash, payload_fingerprint)
        expected_signature = sign_entry(secret, expected_hash)
        if entry["entry_hash"] != expected_hash or entry["signature"] != expected_signature:
            return False
        previous_hash = expected_hash
    return True
