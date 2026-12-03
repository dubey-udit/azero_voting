"""Cryptographic primitives for AZERO VoteChain – Integrity Demo 2026.

Implements deterministic SHA-256 hashing, anonymous credential separation,
masked ballot commitments, append-only hash chaining, and server-side
commitment-to-tally integrity verification.
"""

from __future__ import annotations

import hashlib
import json
import secrets
from datetime import datetime, timezone
from typing import Any


def utc_now_iso() -> str:
    """Return an ISO-8601 UTC timestamp with millisecond precision."""
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def sha256_hex(value: str) -> str:
    """Compute a lowercase hexadecimal SHA-256 digest for UTF-8 text."""
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def canonical_json(payload: Any) -> str:
    """Serialize data deterministically so hashes remain reproducible."""
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def generate_anonymous_credential(election_id: str, domain_salt: str) -> dict[str, str]:
    """Create an unlinkable anonymous voting credential and nullifier hash.

    The voter identity record only records that a credential was issued; it
    never stores the credential token or nullifier hash, preserving separation
    between voter identity and cast ballot.
    """
    credential_token = f"azcred_{secrets.token_hex(24)}"
    nullifier_hash = sha256_hex(f"NULLIFIER|{election_id}|{credential_token}")
    credential_commitment = sha256_hex(f"CRED_COMMIT|{nullifier_hash}|{domain_salt}")
    return {
        "credential_token": credential_token,
        "nullifier_hash": nullifier_hash,
        "credential_commitment": credential_commitment,
    }


def derive_nullifier_hash(election_id: str, credential_token: str) -> str:
    """Derive the deterministic nullifier hash from an anonymous credential token."""
    return sha256_hex(f"NULLIFIER|{election_id}|{credential_token}")


def mask_ballot_choice(choice_id: str, blinding_salt: str) -> str:
    """Create a masked ballot hash combining the candidate choice and salt."""
    return sha256_hex(f"MASKED_CHOICE|{choice_id}|{blinding_salt}")


def create_ballot_commitment(
    election_id: str,
    nullifier_hash: str,
    masked_ballot_hash: str,
    blinding_salt: str,
) -> str:
    """Compute a tamper-evident ballot commitment hash."""
    return sha256_hex(
        f"BALLOT_COMMIT|{election_id}|{nullifier_hash}|{masked_ballot_hash}|{blinding_salt}"
    )


def compute_payload_hash(payload: dict[str, Any]) -> str:
    """Hash a canonical JSON event payload."""
    return sha256_hex(canonical_json(payload))


def compute_block_hash(
    index: int,
    prev_hash: str,
    timestamp: str,
    event_type: str,
    payload_hash: str,
) -> str:
    """Compute the append-only audit block hash linking the prior block."""
    envelope = f"{index}|{prev_hash}|{timestamp}|{event_type}|{payload_hash}"
    return sha256_hex(envelope)


def create_audit_block(
    index: int,
    prev_hash: str,
    event_type: str,
    payload: dict[str, Any],
    timestamp: str | None = None,
) -> dict[str, Any]:
    """Construct a complete append-only audit trail block."""
    ts = timestamp or utc_now_iso()
    payload_hash = compute_payload_hash(payload)
    block_hash = compute_block_hash(index, prev_hash, ts, event_type, payload_hash)
    return {
        "index": index,
        "timestamp": ts,
        "event_type": event_type,
        "prev_hash": prev_hash,
        "payload": payload,
        "payload_hash": payload_hash,
        "block_hash": block_hash,
    }


def verify_audit_chain(audit_chain: list[dict[str, Any]]) -> dict[str, Any]:
    """Verify hash continuity and payload integrity across the full audit chain."""
    if not audit_chain:
        return {
            "valid": False,
            "blocks_checked": 0,
            "broken_at_index": 0,
            "reason": "Audit chain is empty.",
        }

    expected_prev = "0" * 64
    for expected_idx, block in enumerate(audit_chain):
        if block.get("index") != expected_idx:
            return {
                "valid": False,
                "blocks_checked": expected_idx,
                "broken_at_index": expected_idx,
                "reason": f"Unexpected block index {block.get('index')} (expected {expected_idx}).",
            }
        if block.get("prev_hash") != expected_prev:
            return {
                "valid": False,
                "blocks_checked": expected_idx,
                "broken_at_index": expected_idx,
                "reason": f"Broken prev_hash link at block #{expected_idx}.",
            }
        recomputed_payload_hash = compute_payload_hash(block.get("payload", {}))
        if recomputed_payload_hash != block.get("payload_hash"):
            return {
                "valid": False,
                "blocks_checked": expected_idx,
                "broken_at_index": expected_idx,
                "reason": f"Payload hash mismatch at block #{expected_idx}.",
            }
        recomputed_block_hash = compute_block_hash(
            expected_idx,
            expected_prev,
            block.get("timestamp", ""),
            block.get("event_type", ""),
            recomputed_payload_hash,
        )
        if recomputed_block_hash != block.get("block_hash"):
            return {
                "valid": False,
                "blocks_checked": expected_idx,
                "broken_at_index": expected_idx,
                "reason": f"Block hash mismatch at block #{expected_idx}.",
            }
        expected_prev = recomputed_block_hash

    return {
        "valid": True,
        "blocks_checked": len(audit_chain),
        "broken_at_index": None,
        "tip_hash": expected_prev,
        "reason": "All audit chain links and payload hashes verified.",
    }


def run_integrity_audit(
    election_id: str,
    ballots: list[dict[str, Any]],
    audit_chain: list[dict[str, Any]],
    candidates: list[dict[str, Any]],
) -> dict[str, Any]:
    """Execute full server-side integrity audit across chain, commitments, and tallies."""
    chain_result = verify_audit_chain(audit_chain)

    seen_nullifiers: set[str] = set()
    duplicate_nullifiers: list[str] = []
    invalid_commitments: list[str] = []
    pii_leaks: list[str] = []
    tally_counts: dict[str, int] = {cand["id"]: 0 for cand in candidates}

    pii_forbidden_keys = {"voter_id", "full_name", "name", "dob", "document_number", "email"}

    ballot_commitments_in_chain = {
        blk["payload"].get("commitment_hash")
        for blk in audit_chain
        if blk.get("event_type") == "BALLOT_COMMITTED"
    }
    missing_from_chain: list[str] = []

    for ballot in ballots:
        for forbidden in pii_forbidden_keys:
            if forbidden in ballot:
                pii_leaks.append(ballot.get("commitment_hash", "unknown"))

        nullifier = ballot.get("nullifier_hash", "")
        if nullifier in seen_nullifiers:
            duplicate_nullifiers.append(nullifier)
        seen_nullifiers.add(nullifier)

        choice_id = ballot.get("choice_id", "")
        blinding_salt = ballot.get("blinding_salt", "")
        expected_masked = mask_ballot_choice(choice_id, blinding_salt)
        expected_commitment = create_ballot_commitment(
            election_id, nullifier, expected_masked, blinding_salt
        )

        if (
            ballot.get("masked_ballot_hash") != expected_masked
            or ballot.get("commitment_hash") != expected_commitment
        ):
            invalid_commitments.append(ballot.get("commitment_hash", "unknown"))

        if ballot.get("commitment_hash") not in ballot_commitments_in_chain:
            missing_from_chain.append(ballot.get("commitment_hash", "unknown"))

        if choice_id in tally_counts:
            tally_counts[choice_id] += 1

    total_ballots = len(ballots)
    total_tallied = sum(tally_counts.values())
    tally_matches = (
        total_ballots == total_tallied
        and len(invalid_commitments) == 0
        and len(missing_from_chain) == 0
    )

    checks = [
        {
            "id": "hash_chain_continuity",
            "passed": chain_result["valid"],
            "details": chain_result["reason"],
            "checked_count": chain_result["blocks_checked"],
        },
        {
            "id": "commitment_reconciliation",
            "passed": tally_matches,
            "details": (
                f"{total_ballots} ballot commitments match {total_tallied} tallied votes."
                if tally_matches
                else "Mismatch between committed ballots, audit chain, and tally."
            ),
            "checked_count": total_ballots,
        },
        {
            "id": "nullifier_uniqueness",
            "passed": len(duplicate_nullifiers) == 0,
            "details": (
                "Zero duplicate nullifiers detected."
                if not duplicate_nullifiers
                else f"Detected {len(duplicate_nullifiers)} duplicate nullifiers."
            ),
            "checked_count": len(seen_nullifiers),
        },
        {
            "id": "identity_unlinkability",
            "passed": len(pii_leaks) == 0,
            "details": (
                "Zero voter PII fields exist in ballot commitment records."
                if not pii_leaks
                else f"Detected PII fields in {len(pii_leaks)} ballot records."
            ),
            "checked_count": total_ballots,
        },
    ]

    overall_passed = all(c["passed"] for c in checks)
    return {
        "overall_passed": overall_passed,
        "audited_at": utc_now_iso(),
        "election_id": election_id,
        "tip_hash": chain_result.get("tip_hash"),
        "total_commitments": total_ballots,
        "total_tallied": total_tallied,
        "tally_by_candidate": tally_counts,
        "checks": checks,
        "invalid_commitments": invalid_commitments,
        "missing_from_chain": missing_from_chain,
        "duplicate_nullifiers": duplicate_nullifiers,
    }
