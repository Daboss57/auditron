from ledger_api.integrity import build_payload_fingerprint, compute_entry_hash, sign_entry, verify_chain


def test_hash_and_signature_chain_verifies():
    secret = "test-secret"
    payload_one = {"agent_id": "agent-1", "action_type": "email.send"}
    payload_two = {"agent_id": "agent-1", "action_type": "record.update"}

    fingerprint_one = build_payload_fingerprint(payload_one)
    first_hash = compute_entry_hash(None, fingerprint_one)
    first_signature = sign_entry(secret, first_hash)

    fingerprint_two = build_payload_fingerprint(payload_two)
    second_hash = compute_entry_hash(first_hash, fingerprint_two)
    second_signature = sign_entry(secret, second_hash)

    assert verify_chain(
        secret,
        [
            {"payload": payload_one, "entry_hash": first_hash, "signature": first_signature},
            {"payload": payload_two, "entry_hash": second_hash, "signature": second_signature},
        ],
    )


def test_chain_verification_fails_on_tamper():
    secret = "test-secret"
    payload = {"agent_id": "agent-1", "action_type": "email.send"}
    fingerprint = build_payload_fingerprint(payload)
    entry_hash = compute_entry_hash(None, fingerprint)
    signature = sign_entry(secret, entry_hash)

    assert not verify_chain(
        secret,
        [
            {
                "payload": {"agent_id": "agent-1", "action_type": "email.delete"},
                "entry_hash": entry_hash,
                "signature": signature,
            }
        ],
    )
