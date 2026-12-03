"""MongoDB-compatible persistence layer for AZERO VoteChain – Vote for One.

Uses PyMongo when MONGODB_URI is set and pymongo is installed; otherwise
operates seamlessly on a structured local MongoDB-style JSON document store
at data/votechain_mongodb.json so the demo runs out-of-the-box with zero setup.
"""

from __future__ import annotations

import base64
import copy
import hashlib
import hmac
import json
import math
import os
import re
import secrets
import tempfile
import threading
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from crypto.votechain_crypto import (
    create_audit_block,
    create_ballot_commitment,
    generate_anonymous_credential,
    mask_ballot_choice,
    run_integrity_audit,
    sha256_hex,
    utc_now_iso,
)
from db.gemini_helpdesk import (
    ALLOWED_ACTION_IDS,
    is_voting_system_query,
    query_gemini_voting_assistant,
)
from db.helpdesk_i18n import (
    ACTION_LABELS,
    INTENT_KEYWORDS,
    SUPPORTED_HELPDESK_LANGS,
    localize_helpdesk_report,
)

try:
    from pymongo import MongoClient  # type: ignore

    HAS_PYMONGO = True
except ImportError:
    MongoClient = None
    HAS_PYMONGO = False


DEFAULT_ELECTION_ID = "AZERO-VOTE-2026-GENESIS"


def _auth_signing_secret() -> bytes:
    """Return HMAC signing key shared across serverless containers."""
    secret = os.environ.get("VOTECHAIN_AUTH_SECRET", "azero-votechain-demo-hmac-2026-v1")
    return secret.encode("utf-8")


def _sign_stateless_token(prefix: str, payload: dict[str, Any]) -> str:
    """Create a compact HMAC-SHA256 signed token verifiable across stateless instances."""
    raw = json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")
    b64 = base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")
    sig = hmac.new(_auth_signing_secret(), f"{prefix}.{b64}".encode("utf-8"), hashlib.sha256).hexdigest()[:32]
    return f"{prefix}.{b64}.{sig}"


def _verify_stateless_token(prefix: str, token: str) -> dict[str, Any] | None:
    """Verify and decode a compact HMAC-SHA256 signed token."""
    if not token or not token.startswith(f"{prefix}."):
        return None
    parts = token.split(".")
    if len(parts) != 3 or parts[0] != prefix:
        return None
    _, b64, sig = parts
    expected_sig = hmac.new(
        _auth_signing_secret(), f"{prefix}.{b64}".encode("utf-8"), hashlib.sha256
    ).hexdigest()[:32]
    if not secrets.compare_digest(sig, expected_sig):
        return None
    try:
        padded = b64 + ("=" * ((4 - len(b64) % 4) % 4))
        data = json.loads(base64.urlsafe_b64decode(padded.encode("ascii")).decode("utf-8"))
        return data if isinstance(data, dict) else None
    except Exception:
        return None

SEED_CANDIDATES = [
    {
        "id": "cand_civic_open",
        "name": "Meera Deshmukh",
        "party": "Open Civic Digital Alliance",
        "symbol": "shield",
        "color": "#00E5A3",
        "platform": "Open-source public infrastructure, verifiable digital identity, and citizen data sovereignty.",
    },
    {
        "id": "cand_green_grid",
        "name": "Rohan Kulkarni",
        "party": "Sustainable Urban Grid Front",
        "symbol": "leaf",
        "color": "#38BDF8",
        "platform": "Decentralized clean microgrids, smart public transit, and zero-emission municipal services.",
    },
    {
        "id": "cand_edu_commons",
        "name": "Dr. Kavita Iyer",
        "party": "Knowledge & Health Commons",
        "symbol": "book",
        "color": "#A78BFA",
        "platform": "Universal multilingual digital classrooms, rural telehealth clinics, and open research grants.",
    },
    {
        "id": "cand_nota",
        "name": "None of the Above (NOTA)",
        "party": "Statutory Ballot Option",
        "symbol": "check",
        "color": "#94A3B8",
        "platform": "Record an anonymous vote of non-preference while maintaining full turnout auditability.",
    },
]

SEED_SEATS = [
    {
        "seat_code": "KA-BLR-01",
        "seat_name": "Bengaluru Central",
        "region": "Karnataka",
        "allowed_geo": {"lat": 12.9716, "lng": 77.5946, "radius_km": 25.0},
        "candidates": [
            {
                "id": "cand_civic_open",
                "name": "Meera Deshmukh",
                "party": "Open Civic Digital Alliance",
                "color": "#00E5A3",
            },
            {
                "id": "cand_green_grid",
                "name": "Rohan Kulkarni",
                "party": "Sustainable Urban Grid Front",
                "color": "#38BDF8",
            },
            {
                "id": "cand_edu_commons",
                "name": "Dr. Kavita Iyer",
                "party": "Knowledge & Health Commons",
                "color": "#A78BFA",
            },
            {
                "id": "cand_nota",
                "name": "None of the Above (NOTA)",
                "party": "Statutory Ballot Option",
                "color": "#94A3B8",
            },
        ],
    },
    {
        "seat_code": "WB-KOL-04",
        "seat_name": "Kolkata South",
        "region": "West Bengal",
        "allowed_geo": {"lat": 22.5179, "lng": 88.3639, "radius_km": 25.0},
        "candidates": [
            {
                "id": "cand_civic_open",
                "name": "Subhashish Roy",
                "party": "Open Civic Digital Alliance",
                "color": "#00E5A3",
            },
            {
                "id": "cand_green_grid",
                "name": "Rituparna Sen",
                "party": "Sustainable Urban Grid Front",
                "color": "#38BDF8",
            },
            {
                "id": "cand_edu_commons",
                "name": "Arjun Mukherjee",
                "party": "Knowledge & Health Commons",
                "color": "#A78BFA",
            },
            {
                "id": "cand_nota",
                "name": "None of the Above (NOTA)",
                "party": "Statutory Ballot Option",
                "color": "#94A3B8",
            },
        ],
    },
    {
        "seat_code": "TS-HYD-02",
        "seat_name": "Hyderabad Jubilee",
        "region": "Telangana",
        "allowed_geo": {"lat": 17.4326, "lng": 78.4071, "radius_km": 25.0},
        "candidates": [
            {
                "id": "cand_civic_open",
                "name": "Srinivas Rao",
                "party": "Open Civic Digital Alliance",
                "color": "#00E5A3",
            },
            {
                "id": "cand_green_grid",
                "name": "Divya Reddy",
                "party": "Sustainable Urban Grid Front",
                "color": "#38BDF8",
            },
            {
                "id": "cand_edu_commons",
                "name": "Pranav Varma",
                "party": "Knowledge & Health Commons",
                "color": "#A78BFA",
            },
            {
                "id": "cand_nota",
                "name": "None of the Above (NOTA)",
                "party": "Statutory Ballot Option",
                "color": "#94A3B8",
            },
        ],
    },
    {
        "seat_code": "DL-NDL-01",
        "seat_name": "New Delhi Metro",
        "region": "Delhi NCR",
        "allowed_geo": {"lat": 28.6139, "lng": 77.2090, "radius_km": 25.0},
        "candidates": [
            {
                "id": "cand_civic_open",
                "name": "Vikramaditya Kapoor",
                "party": "Open Civic Digital Alliance",
                "color": "#00E5A3",
            },
            {
                "id": "cand_green_grid",
                "name": "Anjali Mehta",
                "party": "Sustainable Urban Grid Front",
                "color": "#38BDF8",
            },
            {
                "id": "cand_edu_commons",
                "name": "Harshvardhan Joshi",
                "party": "Knowledge & Health Commons",
                "color": "#A78BFA",
            },
            {
                "id": "cand_nota",
                "name": "None of the Above (NOTA)",
                "party": "Statutory Ballot Option",
                "color": "#94A3B8",
            },
        ],
    },
    {
        "seat_code": "MH-PUN-03",
        "seat_name": "Pune West",
        "region": "Maharashtra",
        "allowed_geo": {"lat": 18.5204, "lng": 73.8567, "radius_km": 25.0},
        "candidates": [
            {
                "id": "cand_civic_open",
                "name": "Nikhil Joshi",
                "party": "Open Civic Digital Alliance",
                "color": "#00E5A3",
            },
            {
                "id": "cand_green_grid",
                "name": "Sneha Patwardhan",
                "party": "Sustainable Urban Grid Front",
                "color": "#38BDF8",
            },
            {
                "id": "cand_edu_commons",
                "name": "Omkar Kulkarni",
                "party": "Knowledge & Health Commons",
                "color": "#A78BFA",
            },
            {
                "id": "cand_nota",
                "name": "None of the Above (NOTA)",
                "party": "Statutory Ballot Option",
                "color": "#94A3B8",
            },
        ],
    },
]

PRIOR_ROUND_SEAT_TALLIES = {
    "KA-BLR-01": {"cand_civic_open": 2, "cand_green_grid": 2, "cand_edu_commons": 1, "cand_nota": 0},
    "WB-KOL-04": {"cand_civic_open": 1, "cand_green_grid": 2, "cand_edu_commons": 1, "cand_nota": 0},
    "TS-HYD-02": {"cand_civic_open": 2, "cand_green_grid": 1, "cand_edu_commons": 1, "cand_nota": 0},
    "DL-NDL-01": {"cand_civic_open": 2, "cand_green_grid": 1, "cand_edu_commons": 1, "cand_nota": 0},
    "MH-PUN-03": {"cand_civic_open": 1, "cand_green_grid": 1, "cand_edu_commons": 1, "cand_nota": 0},
}

# Pre-seeded verified voter ballots across all 5 seats (26 ballots total, 4 showcase voters left unvoted).
SEED_PRE_VOTED_BALLOTS = [
    # KA-BLR-01 (Bengaluru Central: 3 civic_open, 2 green_grid, 1 edu_commons)
    ("IND-2026-5520", "KA-BLR-01", "cand_civic_open", "2026-12-02T10:14:12.000Z"),
    ("IND-2026-2001", "KA-BLR-01", "cand_civic_open", "2026-12-02T10:18:20.000Z"),
    ("IND-2026-2002", "KA-BLR-01", "cand_civic_open", "2026-12-02T10:24:05.000Z"),
    ("IND-2026-2003", "KA-BLR-01", "cand_green_grid", "2026-12-02T10:29:41.000Z"),
    ("IND-2026-2004", "KA-BLR-01", "cand_green_grid", "2026-12-02T10:33:11.000Z"),
    ("IND-2026-2005", "KA-BLR-01", "cand_edu_commons", "2026-12-02T10:37:52.000Z"),
    # WB-KOL-04 (Kolkata South: 4 green_grid, 1 civic_open, 1 edu_commons)
    ("IND-2026-2006", "WB-KOL-04", "cand_green_grid", "2026-12-02T10:42:10.000Z"),
    ("IND-2026-2007", "WB-KOL-04", "cand_green_grid", "2026-12-02T10:45:19.000Z"),
    ("IND-2026-2008", "WB-KOL-04", "cand_green_grid", "2026-12-02T10:49:33.000Z"),
    ("IND-2026-2009", "WB-KOL-04", "cand_green_grid", "2026-12-02T10:52:07.000Z"),
    ("IND-2026-2010", "WB-KOL-04", "cand_civic_open", "2026-12-02T10:56:44.000Z"),
    ("IND-2026-2011", "WB-KOL-04", "cand_edu_commons", "2026-12-02T10:59:12.000Z"),
    # TS-HYD-02 (Hyderabad Jubilee: 2 edu_commons vs 2 civic_open [TIED!], 1 green_grid)
    ("IND-2026-2012", "TS-HYD-02", "cand_edu_commons", "2026-12-02T11:01:15.000Z"),
    ("IND-2026-2013", "TS-HYD-02", "cand_edu_commons", "2026-12-02T11:02:40.000Z"),
    ("IND-2026-2014", "TS-HYD-02", "cand_civic_open", "2026-12-02T11:03:58.000Z"),
    ("IND-2026-2015", "TS-HYD-02", "cand_civic_open", "2026-12-02T11:05:11.000Z"),
    ("IND-2026-2016", "TS-HYD-02", "cand_green_grid", "2026-12-02T11:06:29.000Z"),
    # DL-NDL-01 (New Delhi Metro: 3 civic_open, 1 green_grid, 1 edu_commons)
    ("IND-2026-2017", "DL-NDL-01", "cand_civic_open", "2026-12-02T11:07:10.000Z"),
    ("IND-2026-2018", "DL-NDL-01", "cand_civic_open", "2026-12-02T11:07:50.000Z"),
    ("IND-2026-2019", "DL-NDL-01", "cand_civic_open", "2026-12-02T11:08:12.000Z"),
    ("IND-2026-2020", "DL-NDL-01", "cand_green_grid", "2026-12-02T11:08:25.000Z"),
    ("IND-2026-2021", "DL-NDL-01", "cand_edu_commons", "2026-12-02T11:08:36.000Z"),
    # MH-PUN-03 (Pune West: 2 green_grid, 1 civic_open, 1 edu_commons)
    ("IND-2026-3308", "MH-PUN-03", "cand_green_grid", "2026-12-02T11:08:45.000Z"),
    ("IND-2026-2022", "MH-PUN-03", "cand_green_grid", "2026-12-02T11:10:02.000Z"),
    ("IND-2026-2023", "MH-PUN-03", "cand_civic_open", "2026-12-02T11:12:18.000Z"),
    ("IND-2026-2024", "MH-PUN-03", "cand_edu_commons", "2026-12-02T11:15:30.000Z"),
]

SEED_VOTERS = [
    {
        "voter_id": "IND-2026-8841",
        "full_name": "Aarav Sharma",
        "dob": "1994-05-14",
        "document_type": "National Digital Voter ID",
        "constituency": "Bengaluru Central",
        "constituency_code": "KA-BLR-01",
        "allowed_geo": {"lat": 12.9716, "lng": 77.5946, "radius_km": 25.0},
        "eligible": True,
        "preferred_lang": "en",
    },
    {
        "voter_id": "IND-2026-4419",
        "full_name": "Ananya Chatterjee",
        "dob": "1991-11-22",
        "document_type": "National Digital Voter ID",
        "constituency": "Kolkata South",
        "constituency_code": "WB-KOL-04",
        "allowed_geo": {"lat": 22.5179, "lng": 88.3639, "radius_km": 25.0},
        "eligible": True,
        "preferred_lang": "bn",
    },
    {
        "voter_id": "IND-2026-7732",
        "full_name": "Karthik Reddy",
        "dob": "1989-08-03",
        "document_type": "National Digital Voter ID",
        "constituency": "Hyderabad Jubilee",
        "constituency_code": "TS-HYD-02",
        "allowed_geo": {"lat": 17.4326, "lng": 78.4071, "radius_km": 25.0},
        "eligible": True,
        "preferred_lang": "te",
    },
    {
        "voter_id": "IND-2026-1095",
        "full_name": "Priya Verma",
        "dob": "1996-02-19",
        "document_type": "National Digital Voter ID",
        "constituency": "New Delhi Metro",
        "constituency_code": "DL-NDL-01",
        "allowed_geo": {"lat": 28.6139, "lng": 77.2090, "radius_km": 25.0},
        "eligible": True,
        "preferred_lang": "hi",
    },
    {
        "voter_id": "IND-2026-5520",
        "full_name": "Siddharth Rao",
        "dob": "1987-09-10",
        "document_type": "National Digital Voter ID",
        "constituency": "Bengaluru Central",
        "constituency_code": "KA-BLR-01",
        "allowed_geo": {"lat": 12.9716, "lng": 77.5946, "radius_km": 25.0},
        "eligible": True,
        "preferred_lang": "en",
    },
    {
        "voter_id": "IND-2026-3308",
        "full_name": "Neha Deshpande",
        "dob": "1993-07-28",
        "document_type": "National Digital Voter ID",
        "constituency": "Pune West",
        "constituency_code": "MH-PUN-03",
        "allowed_geo": {"lat": 18.5204, "lng": 73.8567, "radius_km": 25.0},
        "eligible": True,
        "preferred_lang": "en",
    },
]

SEED_ADMIN_USERS = [
    {
        "admin_id": "ADM-2026-01",
        "full_name": "R. K. Menon",
        "role": "Chief Returning Officer",
        "mobile_number": "+919876543210",
        "constituency_scope": "National Election Core",
        "active": True,
    },
    {
        "admin_id": "ADM-2026-02",
        "full_name": "S. Banerjee",
        "role": "Deputy Election Officer",
        "mobile_number": "+919811223344",
        "constituency_scope": "Eastern Zone Operations",
        "active": True,
    },
    {
        "admin_id": "ADM-2026-03",
        "full_name": "M. Nair",
        "role": "Integrity Operations Admin",
        "mobile_number": "+919900112233",
        "constituency_scope": "Southern Zone Operations",
        "active": True,
    },
]

SEED_AUDITOR_USERS = [
    {
        "auditor_id": "AUD-2026-01",
        "full_name": "Dr. A. Sengupta",
        "role": "Lead Election Auditor",
        "mobile_number": "+919820112233",
        "constituency_scope": "Independent Audit Board",
        "active": True,
    },
    {
        "auditor_id": "AUD-2026-02",
        "full_name": "P. Krishnamurthy",
        "role": "Cryptographic Verifier",
        "mobile_number": "+919845001122",
        "constituency_scope": "Zero-Knowledge Verification Unit",
        "active": True,
    },
    {
        "auditor_id": "AUD-2026-03",
        "full_name": "N. Kulkarni",
        "role": "Public Observer Liaison",
        "mobile_number": "+919765432109",
        "constituency_scope": "Civic Transparency Observatory",
        "active": True,
    },
]

SECTOR_AUTH_CONFIG = {
    "admin": {
        "users_col": "admin_users",
        "challenges_col": "admin_otp_challenges",
        "sessions_col": "admin_sessions",
        "id_field": "admin_id",
        "token_prefix": "azadm_",
        "sector_label": "Election Admin",
        "otp_domain": "ADMIN_OTP",
        "deny_event": "ADMIN_LOGIN_DENIED",
        "otp_event": "ADMIN_OTP_REQUESTED",
        "auth_event": "ADMIN_AUTHENTICATED",
    },
    "auditor": {
        "users_col": "auditor_users",
        "challenges_col": "auditor_otp_challenges",
        "sessions_col": "auditor_sessions",
        "id_field": "auditor_id",
        "token_prefix": "azaud_",
        "sector_label": "Auditor Explorer",
        "otp_domain": "AUDITOR_OTP",
        "deny_event": "AUDITOR_LOGIN_DENIED",
        "otp_event": "AUDITOR_OTP_REQUESTED",
        "auth_event": "AUDITOR_AUTHENTICATED",
    },
}


def normalize_mobile(raw: str) -> str:
    """Normalize mobile numbers to E.164-like format (+91XXXXXXXXXX for 10-digit numbers)."""
    cleaned = re.sub(r"[\s\-()]+", "", str(raw or "").strip())
    if not cleaned:
        return ""
    if cleaned.startswith("+"):
        digits = "+" + re.sub(r"\D", "", cleaned[1:])
        return digits if len(digits) >= 11 else ""
    digits = re.sub(r"\D", "", cleaned)
    if len(digits) == 10:
        return f"+91{digits}"
    if len(digits) >= 11:
        return f"+{digits}"
    return ""


def mask_mobile(mobile: str) -> str:
    """Mask middle digits of a mobile number for privacy-safe display."""
    if len(mobile) <= 6:
        return "******"
    return f"{mobile[:3]}******{mobile[-4:]}"


def _iso_after_seconds(seconds: int) -> str:
    dt = datetime.now(timezone.utc) + timedelta(seconds=seconds)
    return dt.isoformat(timespec="milliseconds").replace("+00:00", "Z")


def _parse_iso(ts: str) -> datetime:
    return datetime.fromisoformat(ts.replace("Z", "+00:00"))


def _haversine_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """Compute great-circle distance in kilometers between two GPS coordinates."""
    r_km = 6371.0
    d_lat = math.radians(lat2 - lat1)
    d_lng = math.radians(lng2 - lng1)
    a = (
        math.sin(d_lat / 2) ** 2
        + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(d_lng / 2) ** 2
    )
    return 2 * r_km * math.asin(min(1.0, math.sqrt(a)))


class VoteChainStore:
    """Thread-safe document store backed by PyMongo or local MongoDB-compatible JSON."""

    def __init__(self, data_file: Path | None = None) -> None:
        self._lock = threading.RLock()
        if data_file is not None:
            self.data_file = data_file
        elif os.environ.get("VOTECHAIN_DATA_FILE", "").strip():
            self.data_file = Path(os.environ["VOTECHAIN_DATA_FILE"].strip())
        elif os.environ.get("VERCEL") or os.environ.get("AWS_LAMBDA_FUNCTION_NAME"):
            self.data_file = Path(tempfile.gettempdir()) / "votechain_mongodb.json"
        else:
            self.data_file = (
                Path(__file__).resolve().parent.parent / "data" / "votechain_mongodb.json"
            )
        try:
            self.data_file.parent.mkdir(parents=True, exist_ok=True)
            if data_file is None and not os.access(self.data_file.parent, os.W_OK):
                raise PermissionError("Target data directory is read-only")
        except OSError:
            self.data_file = Path(tempfile.gettempdir()) / "votechain_mongodb.json"
            self.data_file.parent.mkdir(parents=True, exist_ok=True)
        self.mongo_uri = os.environ.get("MONGODB_URI", "").strip()
        self.mongo_db_name = os.environ.get("MONGODB_DB", "azero_votechain_2026").strip()
        self._mongo_client = None
        self._mongo_db = None
        self.storage_mode = "mongodb_compatible_local"

        if self.mongo_uri and HAS_PYMONGO:
            try:
                self._mongo_client = MongoClient(self.mongo_uri, serverSelectionTimeoutMS=2500)
                self._mongo_client.admin.command("ping")
                self._mongo_db = self._mongo_client[self.mongo_db_name]
                self.storage_mode = "mongodb_live"
            except Exception:
                self._mongo_client = None
                self._mongo_db = None
                self.storage_mode = "mongodb_compatible_local"

        self._ensure_initialized()

    def _build_seed_state(self) -> dict[str, Any]:
        """Create deterministic, rich initial election data for live demonstrations."""
        election_id = DEFAULT_ELECTION_ID
        domain_salt = secrets.token_hex(16)

        genesis_time = "2026-12-02T09:00:00.000Z"
        audit_chain: list[dict[str, Any]] = []

        b0 = create_audit_block(
            index=0,
            prev_hash="0" * 64,
            event_type="ELECTION_GENESIS",
            payload={
                "election_id": election_id,
                "title": "Civic Digital Governance Council Election 2026",
                "mode": "INTEGRITY_DEMO_SIMULATION",
                "contract_target": "aleph_zero_ink_stub_v1",
                "candidate_count": len(SEED_CANDIDATES),
            },
            timestamp=genesis_time,
        )
        audit_chain.append(b0)

        voters_docs: list[dict[str, Any]] = []
        for v in SEED_VOTERS:
            doc = copy.deepcopy(v)
            doc["verified"] = False
            doc["credential_issued"] = False
            doc["verified_at"] = None
            doc["credential_issued_at"] = None
            doc["showcase_preset"] = True
            voters_docs.append(doc)

        seat_lookup = {s["seat_code"]: s for s in SEED_SEATS}
        existing_ids = {v["voter_id"] for v in voters_docs}
        for idx_num, (voter_id, seat_code, _choice, _ts) in enumerate(SEED_PRE_VOTED_BALLOTS, start=1):
            if voter_id not in existing_ids:
                seat_meta = seat_lookup[seat_code]
                voters_docs.append(
                    {
                        "voter_id": voter_id,
                        "full_name": f"Verified Elector #{idx_num:02d}",
                        "dob": "1990-01-15",
                        "document_type": "National Digital Voter ID",
                        "constituency": seat_meta["seat_name"],
                        "constituency_code": seat_code,
                        "allowed_geo": copy.deepcopy(seat_meta["allowed_geo"]),
                        "eligible": True,
                        "preferred_lang": "en",
                        "verified": False,
                        "credential_issued": False,
                        "verified_at": None,
                        "credential_issued_at": None,
                        "showcase_preset": False,
                    }
                )
                existing_ids.add(voter_id)

        issued_nullifiers: list[dict[str, Any]] = []
        ballots: list[dict[str, Any]] = []
        duplicate_attempts: list[dict[str, Any]] = []

        for voter_id, seat_code, choice_id, ts in SEED_PRE_VOTED_BALLOTS:
            seat_meta = seat_lookup[seat_code]
            for voter in voters_docs:
                if voter["voter_id"] == voter_id:
                    voter["verified"] = True
                    voter["credential_issued"] = True
                    voter["verified_at"] = ts
                    voter["credential_issued_at"] = ts
                    break

            cred = generate_anonymous_credential(election_id, domain_salt)
            cred_block = create_audit_block(
                index=len(audit_chain),
                prev_hash=audit_chain[-1]["block_hash"],
                event_type="CREDENTIAL_ISSUED",
                payload={
                    "election_id": election_id,
                    "seat_code": seat_code,
                    "credential_commitment": cred["credential_commitment"],
                    "identity_linked": False,
                },
                timestamp=ts,
            )
            audit_chain.append(cred_block)

            blinding_salt = secrets.token_hex(16)
            masked_hash = mask_ballot_choice(choice_id, blinding_salt)
            commitment_hash = create_ballot_commitment(
                election_id, cred["nullifier_hash"], masked_hash, blinding_salt
            )

            issued_nullifiers.append(
                {
                    "nullifier_hash": cred["nullifier_hash"],
                    "credential_commitment": cred["credential_commitment"],
                    "seat_code": seat_code,
                    "constituency": seat_meta["seat_name"],
                    "spent": True,
                    "issued_at": ts,
                    "spent_at": ts,
                }
            )

            ballot_block = create_audit_block(
                index=len(audit_chain),
                prev_hash=audit_chain[-1]["block_hash"],
                event_type="BALLOT_COMMITTED",
                payload={
                    "election_id": election_id,
                    "seat_code": seat_code,
                    "nullifier_prefix": cred["nullifier_hash"][:16],
                    "masked_ballot_hash": masked_hash,
                    "commitment_hash": commitment_hash,
                },
                timestamp=ts,
            )
            audit_chain.append(ballot_block)

            ballots.append(
                {
                    "election_id": election_id,
                    "seat_code": seat_code,
                    "constituency": seat_meta["seat_name"],
                    "nullifier_hash": cred["nullifier_hash"],
                    "choice_id": choice_id,
                    "blinding_salt": blinding_salt,
                    "masked_ballot_hash": masked_hash,
                    "commitment_hash": commitment_hash,
                    "block_index": ballot_block["index"],
                    "block_hash": ballot_block["block_hash"],
                    "committed_at": ts,
                }
            )

        # Pre-seed blocked duplicate & GPS-fraud attempts across regions for telemetry demonstration
        seed_dups = [
            (
                "IND-2026-5520",
                "CREDENTIAL_RECLAIM",
                "KA-BLR-01",
                "Bengaluru Central",
                {"lat": 12.9716, "lng": 77.5946},
                "Credential already issued for this verified voter record.",
                "2026-12-02T11:21:09.000Z",
            ),
            (
                "IND-2026-2002",
                "DOUBLE_VOTE_NULLIFIER",
                "KA-BLR-01",
                "Bengaluru Central",
                {"lat": 12.9752, "lng": 77.5991},
                "Duplicate ballot rejected: anonymous credential nullifier already spent.",
                "2026-12-02T11:24:40.000Z",
            ),
            (
                "IND-2026-2018",
                "GPS_GEOFENCE_MISMATCH",
                "DL-NDL-01",
                "New Delhi Metro",
                {"lat": 19.0760, "lng": 72.8777},
                "GPS verification blocked: coordinates outside New Delhi Metro geofence.",
                "2026-12-02T11:28:15.000Z",
            ),
            (
                "IND-2026-2007",
                "CREDENTIAL_RECLAIM",
                "WB-KOL-04",
                "Kolkata South",
                {"lat": 22.5179, "lng": 88.3639},
                "Duplicate credential claim rejected: voter already claimed one-time credential.",
                "2026-12-02T11:31:02.000Z",
            ),
        ]
        for subject, attempt_type, scode, cname, coords, reason, dts in seed_dups:
            dup_ref = sha256_hex(subject)[:16]
            dup_block = create_audit_block(
                index=len(audit_chain),
                prev_hash=audit_chain[-1]["block_hash"],
                event_type="DUPLICATE_ATTEMPT_REJECTED",
                payload={
                    "election_id": election_id,
                    "seat_code": scode,
                    "attempt_type": attempt_type,
                    "masked_subject_ref": dup_ref,
                    "reason": reason,
                },
                timestamp=dts,
            )
            audit_chain.append(dup_block)
            duplicate_attempts.append(
                {
                    "id": f"dup_{secrets.token_hex(6)}",
                    "attempt_type": attempt_type,
                    "masked_subject_ref": dup_ref,
                    "seat_code": scode,
                    "constituency": cname,
                    "geo_coords": coords,
                    "reason": reason,
                    "blocked_at": dts,
                    "block_index": dup_block["index"],
                    "block_hash": dup_block["block_hash"],
                }
            )

        return {
            "election_config": {
                "election_id": election_id,
                "title": "Civic Digital Governance Council Election 2026",
                "state": "active",
                "domain_salt": domain_salt,
                "created_at": genesis_time,
                "updated_at": audit_chain[-1]["timestamp"],
                "candidates": copy.deepcopy(SEED_CANDIDATES),
                "seats": copy.deepcopy(SEED_SEATS),
                "prior_round_tallies": copy.deepcopy(PRIOR_ROUND_SEAT_TALLIES),
            },
            "voters": voters_docs,
            "issued_nullifiers": issued_nullifiers,
            "ballots": ballots,
            "audit_chain": audit_chain,
            "duplicate_attempts": duplicate_attempts,
            "admin_users": copy.deepcopy(SEED_ADMIN_USERS),
            "admin_otp_challenges": [],
            "admin_sessions": [],
            "auditor_users": copy.deepcopy(SEED_AUDITOR_USERS),
            "auditor_otp_challenges": [],
            "auditor_sessions": [],
        }

    def _ensure_initialized(self) -> None:
        with self._lock:
            if self._mongo_db is not None:
                cfg = self._mongo_db["election_config"].find_one({}, {"_id": 0})
                if not cfg or "seats" not in cfg:
                    self._write_state(self._build_seed_state())
                else:
                    if self._mongo_db["admin_users"].count_documents({}) == 0:
                        self._mongo_db["admin_users"].insert_many(copy.deepcopy(SEED_ADMIN_USERS))
                    if self._mongo_db["auditor_users"].count_documents({}) == 0:
                        self._mongo_db["auditor_users"].insert_many(copy.deepcopy(SEED_AUDITOR_USERS))
                return
            if not self.data_file.exists():
                self._write_state(self._build_seed_state())
                return
            with self.data_file.open("r", encoding="utf-8") as fh:
                existing = json.load(fh)
            # Upgrade legacy local store lacking multi-seat or GPS-hotspot telemetry while preserving sessions.
            has_seat_dups = any(d.get("seat_code") for d in existing.get("duplicate_attempts", []))
            if not existing.get("election_config", {}).get("seats") or not has_seat_dups:
                upgraded = self._build_seed_state()
                upgraded["admin_sessions"] = existing.get("admin_sessions", [])
                upgraded["auditor_sessions"] = existing.get("auditor_sessions", [])
                self._write_state(upgraded)
                return
            changed = False
            for col_name, seed in (
                ("admin_users", SEED_ADMIN_USERS),
                ("auditor_users", SEED_AUDITOR_USERS),
            ):
                if col_name not in existing or not existing[col_name]:
                    existing[col_name] = copy.deepcopy(seed)
                    changed = True
            for key in (
                "admin_otp_challenges",
                "admin_sessions",
                "auditor_otp_challenges",
                "auditor_sessions",
            ):
                if key not in existing:
                    existing[key] = []
                    changed = True
            if changed:
                self._write_state(existing)

    def _read_state(self) -> dict[str, Any]:
        with self._lock:
            if self._mongo_db is not None:
                cfg = self._mongo_db["election_config"].find_one({}, {"_id": 0})
                voters = list(self._mongo_db["voters"].find({}, {"_id": 0}))
                nullifiers = list(self._mongo_db["issued_nullifiers"].find({}, {"_id": 0}))
                ballots = list(self._mongo_db["ballots"].find({}, {"_id": 0}))
                audit_chain = list(
                    self._mongo_db["audit_chain"].find({}, {"_id": 0}).sort("index", 1)
                )
                duplicates = list(self._mongo_db["duplicate_attempts"].find({}, {"_id": 0}))
                admin_users = list(self._mongo_db["admin_users"].find({}, {"_id": 0}))
                admin_otps = list(self._mongo_db["admin_otp_challenges"].find({}, {"_id": 0}))
                admin_sessions = list(self._mongo_db["admin_sessions"].find({}, {"_id": 0}))
                auditor_users = list(self._mongo_db["auditor_users"].find({}, {"_id": 0}))
                auditor_otps = list(self._mongo_db["auditor_otp_challenges"].find({}, {"_id": 0}))
                auditor_sessions = list(self._mongo_db["auditor_sessions"].find({}, {"_id": 0}))
                return {
                    "election_config": cfg,
                    "voters": voters,
                    "issued_nullifiers": nullifiers,
                    "ballots": ballots,
                    "audit_chain": audit_chain,
                    "duplicate_attempts": duplicates,
                    "admin_users": admin_users,
                    "admin_otp_challenges": admin_otps,
                    "admin_sessions": admin_sessions,
                    "auditor_users": auditor_users,
                    "auditor_otp_challenges": auditor_otps,
                    "auditor_sessions": auditor_sessions,
                }

            with self.data_file.open("r", encoding="utf-8") as fh:
                return json.load(fh)

    def _write_state(self, state: dict[str, Any]) -> None:
        with self._lock:
            if self._mongo_db is not None:
                collections = (
                    "election_config",
                    "voters",
                    "issued_nullifiers",
                    "ballots",
                    "audit_chain",
                    "duplicate_attempts",
                    "admin_users",
                    "admin_otp_challenges",
                    "admin_sessions",
                    "auditor_users",
                    "auditor_otp_challenges",
                    "auditor_sessions",
                )
                for col_name in collections:
                    self._mongo_db[col_name].delete_many({})
                self._mongo_db["election_config"].insert_one(copy.deepcopy(state["election_config"]))
                for col_name in collections[1:]:
                    docs = state.get(col_name) or []
                    if docs:
                        self._mongo_db[col_name].insert_many(copy.deepcopy(docs))
                return

            tmp_path = self.data_file.with_suffix(".tmp")
            with tmp_path.open("w", encoding="utf-8") as fh:
                json.dump(state, fh, indent=2, ensure_ascii=False)
            tmp_path.replace(self.data_file)

    def reset_demo(self) -> dict[str, Any]:
        """Reset election collections back to seed while keeping active sector sessions valid."""
        with self._lock:
            current = self._read_state()
            fresh = self._build_seed_state()
            fresh["admin_sessions"] = current.get("admin_sessions", [])
            fresh["auditor_sessions"] = current.get("auditor_sessions", [])
            self._write_state(fresh)
            return self.get_overview()

    def get_overview(self) -> dict[str, Any]:
        """Return non-sensitive overview telemetry across modules."""
        with self._lock:
            state = self._read_state()
            cfg = state["election_config"]
            voters = state["voters"]
            ballots = state["ballots"]
            dups = state["duplicate_attempts"]
            audit_chain = state["audit_chain"]

            eligible_count = sum(1 for v in voters if v.get("eligible"))
            verified_count = sum(1 for v in voters if v.get("verified"))
            credentials_issued = sum(1 for v in voters if v.get("credential_issued"))
            ballots_count = len(ballots)
            turnout_pct = round((ballots_count / eligible_count) * 100, 1) if eligible_count else 0.0

            audit = run_integrity_audit(
                cfg["election_id"], ballots, audit_chain, cfg["candidates"]
            )

            return {
                "storage_mode": self.storage_mode,
                "storage_collection_names": [
                    "election_config",
                    "voters",
                    "issued_nullifiers",
                    "ballots",
                    "audit_chain",
                    "duplicate_attempts",
                    "admin_users",
                    "admin_otp_challenges",
                    "admin_sessions",
                    "auditor_users",
                    "auditor_otp_challenges",
                    "auditor_sessions",
                ],
                "election": {
                    "election_id": cfg["election_id"],
                    "title": cfg["title"],
                    "state": cfg["state"],
                    "created_at": cfg["created_at"],
                    "updated_at": cfg["updated_at"],
                    "candidates": cfg["candidates"],
                    "seats": cfg.get("seats", []),
                },
                "metrics": {
                    "eligible_voters": eligible_count,
                    "verified_voters": verified_count,
                    "credentials_issued": credentials_issued,
                    "committed_ballots": ballots_count,
                    "rejected_duplicates": len(dups),
                    "turnout_percent": turnout_pct,
                    "audit_blocks": len(audit_chain),
                    "audit_passed": audit["overall_passed"],
                },
                "tally": audit["tally_by_candidate"],
                "tip_hash": audit["tip_hash"],
            }

    def list_voters(self) -> list[dict[str, Any]]:
        """List registered voters without any linkage to cast ballots."""
        with self._lock:
            state = self._read_state()
            return [
                {
                    "voter_id": v["voter_id"],
                    "full_name": v["full_name"],
                    "dob": v["dob"],
                    "document_type": v["document_type"],
                    "constituency": v["constituency"],
                    "constituency_code": v["constituency_code"],
                    "allowed_geo": v["allowed_geo"],
                    "eligible": v["eligible"],
                    "preferred_lang": v.get("preferred_lang", "en"),
                    "verified": v.get("verified", False),
                    "credential_issued": v.get("credential_issued", False),
                    "verified_at": v.get("verified_at"),
                    "credential_issued_at": v.get("credential_issued_at"),
                    "showcase_preset": bool(v.get("showcase_preset", True)),
                    "ballot_linkage": "UNLINKED_BY_DESIGN",
                }
                for v in state["voters"]
            ]

    def register_voter(self, payload: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        """Add a new eligible voter document into the MongoDB voters collection."""
        with self._lock:
            voter_id = str(payload.get("voter_id", "")).strip().upper()
            full_name = str(payload.get("full_name", "")).strip()
            dob = str(payload.get("dob", "")).strip()
            constituency = str(payload.get("constituency", "Bengaluru Central")).strip()
            constituency_code = str(payload.get("constituency_code", "KA-BLR-01")).strip().upper()

            if not voter_id or not full_name or not dob:
                return 400, {"error": "voter_id, full_name, and dob are required."}

            state = self._read_state()
            if any(v["voter_id"].upper() == voter_id for v in state["voters"]):
                return 409, {"error": f"Voter {voter_id} already exists in MongoDB registry."}

            now = utc_now_iso()
            new_voter = {
                "voter_id": voter_id,
                "full_name": full_name,
                "dob": dob,
                "document_type": str(payload.get("document_type", "National Digital Voter ID")),
                "constituency": constituency,
                "constituency_code": constituency_code,
                "allowed_geo": {"lat": 12.9716, "lng": 77.5946, "radius_km": 30.0},
                "eligible": True,
                "preferred_lang": str(payload.get("preferred_lang", "en")),
                "verified": False,
                "credential_issued": False,
                "verified_at": None,
                "credential_issued_at": None,
                "showcase_preset": True,
            }
            state["voters"].append(new_voter)

            seats = state["election_config"].setdefault("seats", copy.deepcopy(SEED_SEATS))
            if not any(s["seat_code"] == constituency_code for s in seats):
                seats.append(
                    {
                        "seat_code": constituency_code,
                        "seat_name": constituency,
                        "region": "Registered Constituency",
                        "allowed_geo": {"lat": 12.9716, "lng": 77.5946, "radius_km": 30.0},
                        "candidates": [
                            {
                                "id": c["id"],
                                "name": c["name"],
                                "party": c["party"],
                                "color": c["color"],
                            }
                            for c in state["election_config"]["candidates"]
                        ],
                    }
                )
                prior = state["election_config"].setdefault("prior_round_tallies", {})
                prior[constituency_code] = {
                    c["id"]: 0 for c in state["election_config"]["candidates"]
                }

            block = create_audit_block(
                index=len(state["audit_chain"]),
                prev_hash=state["audit_chain"][-1]["block_hash"],
                event_type="VOTER_REGISTERED",
                payload={
                    "election_id": state["election_config"]["election_id"],
                    "voter_ref_hash": sha256_hex(voter_id)[:16],
                    "constituency_code": constituency_code,
                },
                timestamp=now,
            )
            state["audit_chain"].append(block)
            self._write_state(state)
            return 201, {"voter": new_voter, "audit_block": block}

    def verify_voter_eligibility(self, payload: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        """Verify voter document, simulated OCR, liveness, and GPS checks against MongoDB."""
        with self._lock:
            voter_id = str(payload.get("voter_id", "")).strip().upper()
            full_name = str(payload.get("full_name", "")).strip()
            dob = str(payload.get("dob", "")).strip()
            ocr_passed = bool(payload.get("ocr_verified", False))
            liveness_passed = bool(payload.get("liveness_verified", False))
            gps_passed = bool(payload.get("gps_verified", False))
            geo_coords = payload.get("geo_coords") or {}
            raw_blinks = payload.get("liveness_blink_count")
            blink_count: int | None = None
            if raw_blinks is not None:
                try:
                    blink_count = int(raw_blinks)
                except (TypeError, ValueError):
                    blink_count = 0

            state = self._read_state()
            cfg = state["election_config"]

            voter = next(
                (v for v in state["voters"] if v["voter_id"].upper() == voter_id), None
            )
            if not voter:
                return 404, {
                    "verified": False,
                    "error": "UniqueID Number not found in MongoDB voter registry.",
                    "checks": {"mongodb_match": False},
                }

            if not voter.get("eligible"):
                return 403, {
                    "verified": False,
                    "error": "Voter record is marked ineligible for this election.",
                    "checks": {"mongodb_match": True, "eligible": False},
                }

            name_match = voter["full_name"].lower() == full_name.lower() if full_name else True
            dob_match = voter["dob"] == dob if dob else True

            if not (name_match and dob_match):
                return 400, {
                    "verified": False,
                    "error": "Submitted documentation fields do not match MongoDB voter record.",
                    "checks": {
                        "mongodb_match": True,
                        "name_match": name_match,
                        "dob_match": dob_match,
                    },
                }

            if not (ocr_passed and liveness_passed and gps_passed):
                return 400, {
                    "verified": False,
                    "error": (
                        f"Liveness selfie requires 2 eye blinks ({blink_count}/2 recorded)."
                        if (ocr_passed and gps_passed and not liveness_passed and blink_count is not None and blink_count < 2)
                        else "Complete all simulated verification stages (OCR, Liveness, GPS) before proceeding."
                    ),
                    "checks": {
                        "mongodb_match": True,
                        "ocr_verified": ocr_passed,
                        "liveness_verified": liveness_passed,
                        "liveness_blink_count": blink_count,
                        "required_blinks": 2,
                        "gps_verified": gps_passed,
                    },
                }

            if blink_count is not None and blink_count < 2:
                return 400, {
                    "verified": False,
                    "error": f"Liveness selfie rejected: please blink 2 times ({blink_count}/2 recorded) before approval.",
                    "checks": {
                        "mongodb_match": True,
                        "ocr_verified": ocr_passed,
                        "liveness_verified": False,
                        "liveness_blink_count": blink_count,
                        "required_blinks": 2,
                        "gps_verified": gps_passed,
                    },
                }

            allowed_geo = voter.get("allowed_geo", {"lat": 12.9716, "lng": 77.5946, "radius_km": 25.0})
            submitted_geo = geo_coords if ("lat" in geo_coords and "lng" in geo_coords) else allowed_geo
            distance_km = round(
                _haversine_km(
                    float(submitted_geo["lat"]),
                    float(submitted_geo["lng"]),
                    float(allowed_geo["lat"]),
                    float(allowed_geo["lng"]),
                ),
                2,
            )
            if distance_km > float(allowed_geo.get("radius_km", 25.0)):
                now = utc_now_iso()
                masked_ref = sha256_hex(voter_id)[:16]
                reason = (
                    f"GPS geofence check failed: location is {distance_km} km outside authorized "
                    f"{voter['constituency']} zone (limit {allowed_geo.get('radius_km', 25.0)} km)."
                )
                dup_block = create_audit_block(
                    index=len(state["audit_chain"]),
                    prev_hash=state["audit_chain"][-1]["block_hash"],
                    event_type="DUPLICATE_ATTEMPT_REJECTED",
                    payload={
                        "election_id": cfg["election_id"],
                        "seat_code": voter.get("constituency_code", "KA-BLR-01"),
                        "attempt_type": "GPS_GEOFENCE_MISMATCH",
                        "masked_subject_ref": masked_ref,
                        "distance_km": distance_km,
                        "reason": reason,
                    },
                    timestamp=now,
                )
                state["audit_chain"].append(dup_block)
                dup_record = {
                    "id": f"dup_{secrets.token_hex(6)}",
                    "attempt_type": "GPS_GEOFENCE_MISMATCH",
                    "masked_subject_ref": masked_ref,
                    "seat_code": voter.get("constituency_code", "KA-BLR-01"),
                    "constituency": voter["constituency"],
                    "geo_coords": {
                        "lat": float(submitted_geo["lat"]),
                        "lng": float(submitted_geo["lng"]),
                    },
                    "reason": reason,
                    "blocked_at": now,
                    "block_index": dup_block["index"],
                    "block_hash": dup_block["block_hash"],
                }
                state["duplicate_attempts"].append(dup_record)
                self._write_state(state)
                return 403, {
                    "verified": False,
                    "error": reason,
                    "fraud_flagged": True,
                    "checks": {"mongodb_match": True, "gps_verified": False, "distance_km": distance_km},
                }

            now = utc_now_iso()
            voter["verified"] = True
            voter["verified_at"] = now
            voter["last_verified_geo"] = {
                "lat": float(submitted_geo["lat"]),
                "lng": float(submitted_geo["lng"]),
                "distance_km": distance_km,
            }
            self._write_state(state)

            return 200, {
                "verified": True,
                "already_has_credential": bool(voter.get("credential_issued")),
                "election_state": cfg["state"],
                "voter": {
                    "voter_id": voter["voter_id"],
                    "full_name": voter["full_name"],
                    "constituency": voter["constituency"],
                    "constituency_code": voter["constituency_code"],
                    "document_type": voter["document_type"],
                    "verified_at": now,
                },
                "checks": {
                    "mongodb_match": True,
                    "ocr_verified": True,
                    "liveness_verified": True,
                    "liveness_blink_count": blink_count if blink_count is not None else 2,
                    "gps_verified": True,
                    "geo_coords": geo_coords or voter["allowed_geo"],
                    "simulation_notice": "OCR, liveness, and GPS checks are simulated for Vote for One.",
                },
            }

    def issue_anonymous_credential(self, payload: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        """Issue one unlinkable anonymous credential per verified eligible voter."""
        with self._lock:
            voter_id = str(payload.get("voter_id", "")).strip().upper()
            state = self._read_state()
            cfg = state["election_config"]
            now = utc_now_iso()

            if cfg["state"] != "active":
                return 409, {
                    "error": f"Credential issuance paused: election is currently '{cfg['state']}'.",
                    "election_state": cfg["state"],
                }

            voter = next(
                (v for v in state["voters"] if v["voter_id"].upper() == voter_id), None
            )
            if not voter:
                return 404, {"error": "Voter not found in MongoDB registry."}

            if not voter.get("verified"):
                return 403, {"error": "Voter must complete eligibility verification first."}

            if voter.get("credential_issued"):
                masked_ref = sha256_hex(voter_id)[:16]
                reason = "Duplicate credential claim rejected: voter already received a one-time anonymous credential."
                dup_block = create_audit_block(
                    index=len(state["audit_chain"]),
                    prev_hash=state["audit_chain"][-1]["block_hash"],
                    event_type="DUPLICATE_ATTEMPT_REJECTED",
                    payload={
                        "election_id": cfg["election_id"],
                        "attempt_type": "CREDENTIAL_RECLAIM",
                        "masked_subject_ref": masked_ref,
                        "reason": reason,
                    },
                    timestamp=now,
                )
                state["audit_chain"].append(dup_block)
                dup_record = {
                    "id": f"dup_{secrets.token_hex(6)}",
                    "attempt_type": "CREDENTIAL_RECLAIM",
                    "masked_subject_ref": masked_ref,
                    "seat_code": voter.get("constituency_code", "KA-BLR-01"),
                    "constituency": voter["constituency"],
                    "geo_coords": voter.get("last_verified_geo") or voter.get("allowed_geo"),
                    "reason": reason,
                    "blocked_at": now,
                    "block_index": dup_block["index"],
                    "block_hash": dup_block["block_hash"],
                }
                state["duplicate_attempts"].append(dup_record)
                self._write_state(state)
                return 409, {
                    "error": reason,
                    "duplicate_rejected": True,
                    "duplicate_record": dup_record,
                    "audit_block": dup_block,
                }

            cred = generate_anonymous_credential(cfg["election_id"], cfg["domain_salt"])
            seat_code = voter.get("constituency_code", "KA-BLR-01")
            constituency = voter.get("constituency", "Bengaluru Central")

            # Mark voter record ONLY with issuance boolean; do NOT store credential_token or nullifier_hash here.
            voter["credential_issued"] = True
            voter["credential_issued_at"] = now

            state["issued_nullifiers"].append(
                {
                    "nullifier_hash": cred["nullifier_hash"],
                    "credential_commitment": cred["credential_commitment"],
                    "seat_code": seat_code,
                    "constituency": constituency,
                    "spent": False,
                    "issued_at": now,
                    "spent_at": None,
                }
            )

            cred_block = create_audit_block(
                index=len(state["audit_chain"]),
                prev_hash=state["audit_chain"][-1]["block_hash"],
                event_type="CREDENTIAL_ISSUED",
                payload={
                    "election_id": cfg["election_id"],
                    "seat_code": seat_code,
                    "credential_commitment": cred["credential_commitment"],
                    "identity_linked": False,
                },
                timestamp=now,
            )
            state["audit_chain"].append(cred_block)
            self._write_state(state)

            return 201, {
                "election_id": cfg["election_id"],
                "credential_token": cred["credential_token"],
                "nullifier_hash": cred["nullifier_hash"],
                "credential_commitment": cred["credential_commitment"],
                "seat_code": seat_code,
                "constituency": constituency,
                "issued_at": now,
                "audit_block": cred_block,
                "privacy_guarantee": "Voter identity marked issued in MongoDB without storing credential token or nullifier.",
            }

    def cast_masked_ballot(self, payload: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        """Cast an anonymous masked ballot using a one-time nullifier credential."""
        with self._lock:
            nullifier_hash = str(payload.get("nullifier_hash", "")).strip()
            choice_id = str(payload.get("choice_id", "")).strip()
            client_salt = str(payload.get("blinding_salt", "")).strip() or secrets.token_hex(16)

            state = self._read_state()
            cfg = state["election_config"]
            now = utc_now_iso()

            if cfg["state"] != "active":
                return 409, {
                    "error": f"Ballot submission rejected: election state is '{cfg['state']}'.",
                    "election_state": cfg["state"],
                }

            valid_choices = {c["id"] for c in cfg["candidates"]}
            if choice_id not in valid_choices:
                return 400, {"error": "Invalid ballot candidate selection."}

            nullifier_doc = next(
                (n for n in state["issued_nullifiers"] if n["nullifier_hash"] == nullifier_hash),
                None,
            )
            if not nullifier_doc:
                return 403, {"error": "Unrecognized anonymous voting credential."}

            if nullifier_doc.get("spent"):
                masked_ref = nullifier_hash[:16]
                seat_code = nullifier_doc.get("seat_code", "KA-BLR-01")
                constituency = nullifier_doc.get("constituency", "Bengaluru Central")
                seat_meta = next(
                    (s for s in cfg.get("seats", []) if s["seat_code"] == seat_code), None
                )
                reason = "Duplicate ballot rejected: anonymous credential nullifier has already been spent."
                dup_block = create_audit_block(
                    index=len(state["audit_chain"]),
                    prev_hash=state["audit_chain"][-1]["block_hash"],
                    event_type="DUPLICATE_ATTEMPT_REJECTED",
                    payload={
                        "election_id": cfg["election_id"],
                        "seat_code": seat_code,
                        "attempt_type": "DOUBLE_VOTE_NULLIFIER",
                        "masked_subject_ref": masked_ref,
                        "reason": reason,
                    },
                    timestamp=now,
                )
                state["audit_chain"].append(dup_block)
                dup_record = {
                    "id": f"dup_{secrets.token_hex(6)}",
                    "attempt_type": "DOUBLE_VOTE_NULLIFIER",
                    "masked_subject_ref": masked_ref,
                    "seat_code": seat_code,
                    "constituency": constituency,
                    "geo_coords": seat_meta["allowed_geo"] if seat_meta else None,
                    "reason": reason,
                    "blocked_at": now,
                    "block_index": dup_block["index"],
                    "block_hash": dup_block["block_hash"],
                }
                state["duplicate_attempts"].append(dup_record)
                self._write_state(state)
                return 409, {
                    "error": reason,
                    "duplicate_rejected": True,
                    "duplicate_record": dup_record,
                    "audit_block": dup_block,
                }

            masked_ballot_hash = mask_ballot_choice(choice_id, client_salt)
            commitment_hash = create_ballot_commitment(
                cfg["election_id"], nullifier_hash, masked_ballot_hash, client_salt
            )

            nullifier_doc["spent"] = True
            nullifier_doc["spent_at"] = now
            seat_code = nullifier_doc.get("seat_code", "KA-BLR-01")
            constituency = nullifier_doc.get("constituency", "Bengaluru Central")

            ballot_block = create_audit_block(
                index=len(state["audit_chain"]),
                prev_hash=state["audit_chain"][-1]["block_hash"],
                event_type="BALLOT_COMMITTED",
                payload={
                    "election_id": cfg["election_id"],
                    "seat_code": seat_code,
                    "nullifier_prefix": nullifier_hash[:16],
                    "masked_ballot_hash": masked_ballot_hash,
                    "commitment_hash": commitment_hash,
                },
                timestamp=now,
            )
            state["audit_chain"].append(ballot_block)

            ballot_doc = {
                "election_id": cfg["election_id"],
                "seat_code": seat_code,
                "constituency": constituency,
                "nullifier_hash": nullifier_hash,
                "choice_id": choice_id,
                "blinding_salt": client_salt,
                "masked_ballot_hash": masked_ballot_hash,
                "commitment_hash": commitment_hash,
                "block_index": ballot_block["index"],
                "block_hash": ballot_block["block_hash"],
                "committed_at": now,
            }
            state["ballots"].append(ballot_doc)
            self._write_state(state)

            receipt = {
                "receipt_id": f"RCPT-{commitment_hash[:12].upper()}",
                "election_id": cfg["election_id"],
                "election_title": cfg["title"],
                "seat_code": seat_code,
                "constituency": constituency,
                "commitment_hash": commitment_hash,
                "masked_ballot_hash": masked_ballot_hash,
                "nullifier_prefix": nullifier_hash[:16],
                "block_index": ballot_block["index"],
                "block_hash": ballot_block["block_hash"],
                "committed_at": now,
                "privacy_guarantee": "No voter name, UniqueID Number, or personal identity stored with this ballot (seat-level aggregate code only).",
            }
            return 201, {"receipt": receipt, "audit_block": ballot_block}

    def set_election_state(self, new_state: str) -> tuple[int, dict[str, Any]]:
        """Transition election lifecycle state among active, paused, and concluded."""
        normalized = str(new_state).strip().lower()
        if normalized not in {"active", "paused", "concluded"}:
            return 400, {"error": "State must be one of: active, paused, concluded."}

        with self._lock:
            state = self._read_state()
            cfg = state["election_config"]
            previous_state = cfg["state"]
            if previous_state == normalized:
                return 200, {"election": cfg, "changed": False}

            now = utc_now_iso()
            cfg["state"] = normalized
            cfg["updated_at"] = now

            block = create_audit_block(
                index=len(state["audit_chain"]),
                prev_hash=state["audit_chain"][-1]["block_hash"],
                event_type="ELECTION_STATE_CHANGED",
                payload={
                    "election_id": cfg["election_id"],
                    "from_state": previous_state,
                    "to_state": normalized,
                },
                timestamp=now,
            )
            state["audit_chain"].append(block)
            self._write_state(state)
            return 200, {"election": cfg, "changed": True, "audit_block": block}

    def list_duplicate_attempts(self) -> list[dict[str, Any]]:
        """Return blocked duplicate voting and credential attempts newest-first."""
        with self._lock:
            state = self._read_state()
            return list(reversed(state["duplicate_attempts"]))

    @staticmethod
    def _compute_margins_for_counts(
        counts: dict[str, int], election_state: str
    ) -> dict[str, tuple[int, str]]:
        """Compute signed margin (+/- votes) and winning/losing/tied status for one seat."""
        if not counts:
            return {}
        ordered = sorted(counts.values(), reverse=True)
        top_votes = ordered[0]
        second_votes = ordered[1] if len(ordered) > 1 else 0
        top_count = sum(1 for v in counts.values() if v == top_votes)
        is_concluded = election_state == "concluded"

        out: dict[str, tuple[int, str]] = {}
        for cid, votes in counts.items():
            if top_votes == 0:
                out[cid] = (0, "tied")
            elif votes == top_votes:
                if top_count > 1:
                    out[cid] = (0, "tied")
                else:
                    margin = top_votes - second_votes
                    out[cid] = (margin, "won" if is_concluded else "winning")
            else:
                margin = votes - top_votes
                out[cid] = (margin, "lost" if is_concluded else "losing")
        return out

    def get_seat_results(self) -> dict[str, Any]:
        """Aggregate committed ballots per seat/area with winning/losing margins & deltas."""
        with self._lock:
            state = self._read_state()
            cfg = state["election_config"]
            ballots = state["ballots"]
            voters = state["voters"]
            election_state = cfg["state"]
            seats_cfg = cfg.get("seats") or copy.deepcopy(SEED_SEATS)
            prior_tallies = cfg.get("prior_round_tallies") or {}

            # Aggregate real ballot counts by (seat_code, choice_id)
            seat_ballot_counts: dict[str, dict[str, int]] = {}
            for b in ballots:
                scode = b.get("seat_code", "KA-BLR-01")
                cid = b.get("choice_id", "")
                seat_ballot_counts.setdefault(scode, {})
                seat_ballot_counts[scode][cid] = seat_ballot_counts[scode].get(cid, 0) + 1

            seat_eligible_counts: dict[str, int] = {}
            for v in voters:
                if v.get("eligible"):
                    scode = v.get("constituency_code", "KA-BLR-01")
                    seat_eligible_counts[scode] = seat_eligible_counts.get(scode, 0) + 1

            seats_output: list[dict[str, Any]] = []
            seats_leading_by_party: dict[str, int] = {}
            closest_seat: dict[str, Any] | None = None

            for seat in seats_cfg:
                scode = seat["seat_code"]
                cands = seat.get("candidates") or cfg["candidates"]
                raw_counts = seat_ballot_counts.get(scode, {})
                counts = {c["id"]: raw_counts.get(c["id"], 0) for c in cands}

                prior_seat_raw = prior_tallies.get(scode, {})
                prior_counts = {c["id"]: prior_seat_raw.get(c["id"], 0) for c in cands}

                curr_margins = self._compute_margins_for_counts(counts, election_state)
                prior_margins = self._compute_margins_for_counts(prior_counts, election_state)

                total_seat_votes = sum(counts.values())
                eligible_in_seat = seat_eligible_counts.get(scode, total_seat_votes)

                cand_rows: list[dict[str, Any]] = []
                for c in cands:
                    cid = c["id"]
                    votes = counts[cid]
                    prior_votes = prior_counts[cid]
                    margin, status = curr_margins[cid]
                    prior_margin, _ = prior_margins[cid]
                    vote_delta = votes - prior_votes
                    margin_delta = margin - prior_margin
                    trend = (
                        "exceeding"
                        if margin_delta > 0
                        else ("decreasing" if margin_delta < 0 else "steady")
                    )
                    share_pct = (
                        round((votes / total_seat_votes) * 100, 1) if total_seat_votes else 0.0
                    )
                    cand_rows.append(
                        {
                            "id": cid,
                            "name": c["name"],
                            "party": c["party"],
                            "color": c["color"],
                            "votes": votes,
                            "prior_votes": prior_votes,
                            "vote_delta": vote_delta,
                            "share_pct": share_pct,
                            "margin": margin,
                            "prior_margin": prior_margin,
                            "margin_delta": margin_delta,
                            "trend": trend,
                            "status": status,
                        }
                    )

                cand_rows.sort(key=lambda r: (-r["votes"], -r["margin"], r["name"]))
                leader = cand_rows[0] if cand_rows else None
                runner_up = cand_rows[1] if len(cand_rows) > 1 else None

                seat_status = "tied"
                lead_margin = 0
                if leader and leader["status"] in ("winning", "won"):
                    seat_status = leader["status"]
                    lead_margin = leader["margin"]
                    seats_leading_by_party[leader["party"]] = (
                        seats_leading_by_party.get(leader["party"], 0) + 1
                    )
                elif leader and leader["votes"] == 0:
                    seat_status = "pending"

                seat_summary = {
                    "seat_code": scode,
                    "seat_name": seat["seat_name"],
                    "region": seat.get("region", ""),
                    "total_votes": total_seat_votes,
                    "eligible_voters": eligible_in_seat,
                    "turnout_percent": (
                        round((total_seat_votes / eligible_in_seat) * 100, 1)
                        if eligible_in_seat
                        else 0.0
                    ),
                    "seat_status": seat_status,
                    "lead_margin": lead_margin,
                    "leader_name": leader["name"] if leader else None,
                    "leader_party": leader["party"] if leader else None,
                    "runner_up_name": runner_up["name"] if runner_up else None,
                    "candidates": cand_rows,
                }
                seats_output.append(seat_summary)

                if total_seat_votes > 0:
                    if closest_seat is None or lead_margin < closest_seat["lead_margin"]:
                        closest_seat = {
                            "seat_code": scode,
                            "seat_name": seat["seat_name"],
                            "lead_margin": lead_margin,
                            "seat_status": seat_status,
                            "leader_name": seat_summary["leader_name"],
                        }

            return {
                "election_id": cfg["election_id"],
                "election_title": cfg["title"],
                "election_state": election_state,
                "total_seats": len(seats_output),
                "total_votes_cast": len(ballots),
                "seats_leading_by_party": seats_leading_by_party,
                "closest_seat": closest_seat,
                "seats": seats_output,
                "integrity_verified": True,
                "updated_at": utc_now_iso(),
            }

    def get_gps_telemetry(self) -> dict[str, Any]:
        """Compute GPS-tracked voting distribution, fraud hotspots, and seat vote percentages."""
        with self._lock:
            state = self._read_state()
            cfg = state["election_config"]
            ballots = state["ballots"]
            voters = state["voters"]
            dups = state["duplicate_attempts"]
            seats_cfg = cfg.get("seats") or copy.deepcopy(SEED_SEATS)

            votes_by_seat: dict[str, int] = {}
            for b in ballots:
                scode = b.get("seat_code", "KA-BLR-01")
                votes_by_seat[scode] = votes_by_seat.get(scode, 0) + 1

            eligible_by_seat: dict[str, int] = {}
            for v in voters:
                if v.get("eligible"):
                    scode = v.get("constituency_code", "KA-BLR-01")
                    eligible_by_seat[scode] = eligible_by_seat.get(scode, 0) + 1

            fraud_by_seat: dict[str, int] = {}
            fraud_breakdown_by_seat: dict[str, dict[str, int]] = {}
            for d in dups:
                scode = d.get("seat_code")
                if not scode:
                    # Fallback lookup by constituency name if legacy record
                    cname = d.get("constituency", "")
                    matched = next((s for s in seats_cfg if s["seat_name"] == cname), None)
                    scode = matched["seat_code"] if matched else "KA-BLR-01"
                fraud_by_seat[scode] = fraud_by_seat.get(scode, 0) + 1
                atype = d.get("attempt_type", "DUPLICATE_ATTEMPT")
                fraud_breakdown_by_seat.setdefault(scode, {})
                fraud_breakdown_by_seat[scode][atype] = (
                    fraud_breakdown_by_seat[scode].get(atype, 0) + 1
                )

            total_votes = len(ballots)
            total_eligible = sum(eligible_by_seat.values())
            total_fraud = len(dups)

            max_votes = max((votes_by_seat.get(s["seat_code"], 0) for s in seats_cfg), default=0)
            max_fraud = max((fraud_by_seat.get(s["seat_code"], 0) for s in seats_cfg), default=0)

            areas: list[dict[str, Any]] = []
            for seat in seats_cfg:
                scode = seat["seat_code"]
                v_cast = votes_by_seat.get(scode, 0)
                elig = eligible_by_seat.get(scode, v_cast)
                f_count = fraud_by_seat.get(scode, 0)
                turnout_pct = round((v_cast / elig) * 100, 1) if elig else 0.0
                share_pct = round((v_cast / total_votes) * 100, 1) if total_votes else 0.0
                fraud_share_pct = round((f_count / total_fraud) * 100, 1) if total_fraud else 0.0
                geo = seat.get("allowed_geo", {"lat": 12.9716, "lng": 77.5946, "radius_km": 25.0})

                areas.append(
                    {
                        "seat_code": scode,
                        "seat_name": seat["seat_name"],
                        "region": seat.get("region", ""),
                        "gps": {
                            "lat": geo["lat"],
                            "lng": geo["lng"],
                            "radius_km": geo.get("radius_km", 25.0),
                        },
                        "votes_cast": v_cast,
                        "eligible_voters": elig,
                        "turnout_percent": turnout_pct,
                        "share_of_total_votes_percent": share_pct,
                        "duplicate_fraud_attempts": f_count,
                        "fraud_share_percent": fraud_share_pct,
                        "fraud_breakdown": fraud_breakdown_by_seat.get(scode, {}),
                        "is_highest_voting": max_votes > 0 and v_cast == max_votes,
                        "is_highest_fraud": max_fraud > 0 and f_count == max_fraud,
                    }
                )

            highest_voting = max(areas, key=lambda a: (a["votes_cast"], a["turnout_percent"]), default=None)
            highest_fraud = max(areas, key=lambda a: (a["duplicate_fraud_attempts"], a["votes_cast"]), default=None)

            return {
                "election_id": cfg["election_id"],
                "total_votes_cast": total_votes,
                "total_eligible_voters": total_eligible,
                "overall_turnout_percent": (
                    round((total_votes / total_eligible) * 100, 1) if total_eligible else 0.0
                ),
                "total_fraud_attempts": total_fraud,
                "highest_voting_region": highest_voting,
                "most_fraud_area": highest_fraud,
                "areas": areas,
                "updated_at": utc_now_iso(),
            }

    def get_explorer_data(self) -> dict[str, Any]:
        """Return append-only audit trail, commitment hashes, and audit verification."""
        with self._lock:
            state = self._read_state()
            cfg = state["election_config"]
            audit = run_integrity_audit(
                cfg["election_id"],
                state["ballots"],
                state["audit_chain"],
                cfg["candidates"],
            )
            # Public commitment ledger intentionally omits choice_id and blinding_salt
            # to illustrate privacy-preserving commitment verification.
            public_commitments = [
                {
                    "commitment_hash": b["commitment_hash"],
                    "masked_ballot_hash": b["masked_ballot_hash"],
                    "nullifier_prefix": b["nullifier_hash"][:16],
                    "block_index": b["block_index"],
                    "block_hash": b["block_hash"],
                    "committed_at": b["committed_at"],
                }
                for b in reversed(state["ballots"])
            ]
            return {
                "election_id": cfg["election_id"],
                "election_state": cfg["state"],
                "candidates": cfg["candidates"],
                "audit_summary": audit,
                "commitments": public_commitments,
                "audit_chain": list(reversed(state["audit_chain"])),
            }

    def verify_receipt(self, commitment_hash: str) -> dict[str, Any]:
        """Verify whether a receipt commitment exists cleanly in ballots and audit chain."""
        query = str(commitment_hash).strip().lower()
        with self._lock:
            state = self._read_state()
            cfg = state["election_config"]
            ballot = next(
                (b for b in state["ballots"] if b["commitment_hash"].lower() == query),
                None,
            )
            chain_block = next(
                (
                    blk
                    for blk in state["audit_chain"]
                    if blk.get("event_type") == "BALLOT_COMMITTED"
                    and blk.get("payload", {}).get("commitment_hash", "").lower() == query
                ),
                None,
            )
            if not ballot or not chain_block:
                return {
                    "found": False,
                    "verified": False,
                    "commitment_hash": query,
                    "message": "No matching ballot commitment found in the audit chain.",
                }

            expected_masked = mask_ballot_choice(ballot["choice_id"], ballot["blinding_salt"])
            expected_commitment = create_ballot_commitment(
                cfg["election_id"],
                ballot["nullifier_hash"],
                expected_masked,
                ballot["blinding_salt"],
            )
            valid = expected_commitment == ballot["commitment_hash"]
            return {
                "found": True,
                "verified": valid,
                "commitment_hash": ballot["commitment_hash"],
                "masked_ballot_hash": ballot["masked_ballot_hash"],
                "nullifier_prefix": ballot["nullifier_hash"][:16],
                "block_index": chain_block["index"],
                "block_hash": chain_block["block_hash"],
                "committed_at": ballot["committed_at"],
                "message": (
                    "Receipt verified against ballot commitment and append-only audit block."
                    if valid
                    else "Commitment verification mismatch detected!"
                ),
            }

    def simulate_tamper_detection(self) -> dict[str, Any]:
        """Run an in-memory non-destructive simulation proving audit checks detect tampering."""
        with self._lock:
            state = self._read_state()
            cfg = state["election_config"]
            ballots_copy = copy.deepcopy(state["ballots"])
            chain_copy = copy.deepcopy(state["audit_chain"])

            if not ballots_copy:
                return {
                    "simulated": False,
                    "message": "No ballots available to simulate tamper detection.",
                }

            # Mutate a ballot choice in memory ONLY without updating its commitment hash
            target = ballots_copy[0]
            other_choice = next(
                c["id"] for c in cfg["candidates"] if c["id"] != target["choice_id"]
            )
            target["choice_id"] = other_choice

            tamper_audit = run_integrity_audit(
                cfg["election_id"], ballots_copy, chain_copy, cfg["candidates"]
            )
            return {
                "simulated": True,
                "tamper_detected": not tamper_audit["overall_passed"],
                "tampered_commitment": target["commitment_hash"],
                "audit_report": tamper_audit,
                "message": "In-memory tamper check altered one ballot choice; server-side audit caught the commitment mismatch immediately without altering persisted election data.",
            }

    # =========================================================================
    # SHARED SECTOR MOBILE + OTP AUTHENTICATION (ADMIN & AUDITOR)
    # =========================================================================

    def _sector_cfg(self, sector: str) -> dict[str, str]:
        if sector not in SECTOR_AUTH_CONFIG:
            raise ValueError(f"Unsupported auth sector: {sector}")
        return SECTOR_AUTH_CONFIG[sector]

    def list_sector_directory(self, sector: str) -> list[dict[str, Any]]:
        """Return registered MongoDB officers for a given sector ('admin' or 'auditor')."""
        cfg = self._sector_cfg(sector)
        id_field = cfg["id_field"]
        with self._lock:
            state = self._read_state()
            return [
                {
                    "user_id": usr[id_field],
                    id_field: usr[id_field],
                    "full_name": usr["full_name"],
                    "role": usr["role"],
                    "constituency_scope": usr.get("constituency_scope", ""),
                    "mobile_number": usr["mobile_number"],
                    "masked_mobile": mask_mobile(usr["mobile_number"]),
                    "active": bool(usr.get("active", True)),
                }
                for usr in state.get(cfg["users_col"], [])
            ]

    def list_admin_directory(self) -> list[dict[str, Any]]:
        """Return registered MongoDB admin officers."""
        return self.list_sector_directory("admin")

    def list_auditor_directory(self) -> list[dict[str, Any]]:
        """Return registered MongoDB auditor officers."""
        return self.list_sector_directory("auditor")

    def _dispatch_otp_sms(
        self, mobile_number: str, otp_code: str, sector_label: str
    ) -> tuple[str, str]:
        """Dispatch OTP via configured SMS gateway/webhook or Integrity Demo simulator."""
        twilio_sid = os.environ.get("TWILIO_ACCOUNT_SID", "").strip()
        twilio_token = os.environ.get("TWILIO_AUTH_TOKEN", "").strip()
        twilio_from = os.environ.get("TWILIO_FROM_NUMBER", "").strip()
        webhook_url = os.environ.get("ADMIN_SMS_WEBHOOK_URL", "").strip()

        message = f"[AZERO VoteChain] Your {sector_label} login OTP is {otp_code}. Valid for 5 minutes."

        if twilio_sid and twilio_token and twilio_from:
            import base64

            url = f"https://api.twilio.com/2010-04-01/Accounts/{twilio_sid}/Messages.json"
            form_data = urllib.parse.urlencode(
                {"To": mobile_number, "From": twilio_from, "Body": message}
            ).encode("utf-8")
            auth_b64 = base64.b64encode(f"{twilio_sid}:{twilio_token}".encode("utf-8")).decode("ascii")
            req = urllib.request.Request(
                url,
                data=form_data,
                headers={"Authorization": f"Basic {auth_b64}"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=8) as resp:
                if 200 <= resp.status < 300:
                    return "live_sms_twilio", "Dispatched via Twilio SMS Gateway."

        if webhook_url:
            body = json.dumps({"to": mobile_number, "message": message}).encode("utf-8")
            req = urllib.request.Request(
                webhook_url,
                data=body,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=8) as resp:
                if 200 <= resp.status < 300:
                    return "live_sms_webhook", "Dispatched via configured SMS webhook."

        return (
            "demo_simulated_sms",
            "Integrity Demo SMS Simulator active (configure TWILIO_* or ADMIN_SMS_WEBHOOK_URL for live carrier SMS).",
        )

    def request_sector_otp(self, sector: str, raw_mobile: str) -> tuple[int, dict[str, Any]]:
        """Check MongoDB sector collection for mobile number and issue a 6-digit OTP if registered."""
        scfg = self._sector_cfg(sector)
        id_field = scfg["id_field"]
        users_col = scfg["users_col"]
        challenges_col = scfg["challenges_col"]

        normalized = normalize_mobile(raw_mobile)
        if not normalized:
            return 400, {
                "registered": False,
                "error": "Enter a valid 10-digit or E.164 mobile number (e.g. +919876543210).",
            }

        with self._lock:
            state = self._read_state()
            ecfg = state["election_config"]
            now = utc_now_iso()

            sector_user = next(
                (
                    usr
                    for usr in state.get(users_col, [])
                    if normalize_mobile(usr.get("mobile_number", "")) == normalized
                ),
                None,
            )

            if not sector_user or not sector_user.get("active", True):
                masked = mask_mobile(normalized)
                block = create_audit_block(
                    index=len(state["audit_chain"]),
                    prev_hash=state["audit_chain"][-1]["block_hash"],
                    event_type=scfg["deny_event"],
                    payload={
                        "election_id": ecfg["election_id"],
                        "sector": sector,
                        "masked_mobile": masked,
                        "mobile_ref_hash": sha256_hex(normalized)[:16],
                        "reason": f"Mobile number not registered in MongoDB {users_col} collection.",
                    },
                    timestamp=now,
                )
                state["audit_chain"].append(block)
                self._write_state(state)
                return 404, {
                    "registered": False,
                    "error": f"Mobile number {masked} is not registered in the MongoDB {users_col} collection. OTP not sent.",
                    "audit_block": block,
                }

            otp_code = f"{secrets.randbelow(900000) + 100000:06d}"
            nonce = secrets.token_hex(8)
            ttl_seconds = 300
            expires_at = _iso_after_seconds(ttl_seconds)
            exp_ts = int(datetime.now(timezone.utc).timestamp()) + ttl_seconds
            otp_hash = sha256_hex(f"{scfg['otp_domain']}|{nonce}|{normalized}|{otp_code}")
            challenge_id = _sign_stateless_token(
                "otp1",
                {
                    "s": sector,
                    "u": sector_user[id_field],
                    "m": normalized,
                    "n": nonce,
                    "h": otp_hash,
                    "e": exp_ts,
                },
            )

            challenges = [
                ch
                for ch in state.get(challenges_col, [])
                if ch.get("mobile_number") != normalized
            ]
            challenges.append(
                {
                    "challenge_id": challenge_id,
                    "nonce": nonce,
                    "user_id": sector_user[id_field],
                    "mobile_number": normalized,
                    "otp_hash": otp_hash,
                    "attempts": 0,
                    "max_attempts": 5,
                    "verified": False,
                    "created_at": now,
                    "expires_at": expires_at,
                }
            )
            state[challenges_col] = challenges

            try:
                delivery_mode, delivery_note = self._dispatch_otp_sms(
                    normalized, otp_code, scfg["sector_label"]
                )
            except Exception as exc:
                return 502, {
                    "registered": True,
                    "error": f"Configured SMS gateway failed to deliver OTP: {exc}",
                }

            masked = mask_mobile(normalized)
            audit_block = create_audit_block(
                index=len(state["audit_chain"]),
                prev_hash=state["audit_chain"][-1]["block_hash"],
                event_type=scfg["otp_event"],
                payload={
                    "election_id": ecfg["election_id"],
                    "sector": sector,
                    "user_id": sector_user[id_field],
                    "masked_mobile": masked,
                    "challenge_id": challenge_id,
                    "delivery_mode": delivery_mode,
                },
                timestamp=now,
            )
            state["audit_chain"].append(audit_block)
            self._write_state(state)

            officer_preview = {
                "user_id": sector_user[id_field],
                id_field: sector_user[id_field],
                "full_name": sector_user["full_name"],
                "role": sector_user["role"],
            }
            response: dict[str, Any] = {
                "registered": True,
                "otp_sent": True,
                "sector": sector,
                "challenge_id": challenge_id,
                "masked_mobile": masked,
                "officer_preview": officer_preview,
                "admin_preview": officer_preview,
                "expires_in_seconds": ttl_seconds,
                "expires_at": expires_at,
                "delivery_mode": delivery_mode,
                "delivery_note": delivery_note,
                "audit_block": audit_block,
            }
            if delivery_mode == "demo_simulated_sms":
                response["demo_otp_preview"] = otp_code
            return 200, response

    def verify_sector_otp(
        self, sector: str, raw_mobile: str, challenge_id: str, otp_code: str
    ) -> tuple[int, dict[str, Any]]:
        """Verify 6-digit OTP and issue an authenticated sector session token."""
        scfg = self._sector_cfg(sector)
        id_field = scfg["id_field"]
        users_col = scfg["users_col"]
        challenges_col = scfg["challenges_col"]
        sessions_col = scfg["sessions_col"]

        normalized = normalize_mobile(raw_mobile)
        cleaned_otp = re.sub(r"\D", "", str(otp_code or "").strip())
        cleaned_challenge = str(challenge_id or "").strip()

        if not normalized or not cleaned_challenge or len(cleaned_otp) != 6:
            return 400, {"error": "Valid mobile number, challenge_id, and 6-digit OTP are required."}

        with self._lock:
            state = self._read_state()
            ecfg = state["election_config"]
            now = utc_now_iso()

            challenge = next(
                (
                    ch
                    for ch in state.get(challenges_col, [])
                    if ch.get("challenge_id") == cleaned_challenge
                    and ch.get("mobile_number") == normalized
                ),
                None,
            )
            if not challenge:
                signed_ch = _verify_stateless_token("otp1", cleaned_challenge)
                if (
                    signed_ch
                    and signed_ch.get("s") == sector
                    and signed_ch.get("m") == normalized
                ):
                    exp_iso = (
                        datetime.fromtimestamp(int(signed_ch.get("e", 0)), timezone.utc)
                        .isoformat()
                        .replace("+00:00", "Z")
                    )
                    challenge = {
                        "challenge_id": cleaned_challenge,
                        "nonce": signed_ch.get("n", ""),
                        "user_id": signed_ch.get("u", ""),
                        "mobile_number": normalized,
                        "otp_hash": signed_ch.get("h", ""),
                        "attempts": 0,
                        "max_attempts": 5,
                        "verified": False,
                        "created_at": now,
                        "expires_at": exp_iso,
                    }
                    state.setdefault(challenges_col, []).append(challenge)
            if not challenge:
                return 404, {"error": "OTP challenge not found. Request a new OTP."}

            if challenge.get("verified"):
                return 409, {"error": "This OTP challenge has already been used. Request a new OTP."}

            if datetime.now(timezone.utc) > _parse_iso(challenge["expires_at"]):
                return 410, {"error": "OTP expired. Please request a fresh OTP."}

            if challenge.get("attempts", 0) >= challenge.get("max_attempts", 5):
                return 429, {"error": "Maximum OTP verification attempts exceeded. Request a new OTP."}

            hash_nonce = challenge.get("nonce") or cleaned_challenge
            expected_hash = sha256_hex(
                f"{scfg['otp_domain']}|{hash_nonce}|{normalized}|{cleaned_otp}"
            )
            if not secrets.compare_digest(expected_hash, challenge["otp_hash"]):
                challenge["attempts"] = challenge.get("attempts", 0) + 1
                remaining = max(0, challenge.get("max_attempts", 5) - challenge["attempts"])
                self._write_state(state)
                return 401, {
                    "error": f"Invalid OTP code. {remaining} attempt(s) remaining.",
                    "attempts_remaining": remaining,
                }

            target_uid = challenge.get("user_id") or challenge.get("admin_id")
            sector_user = next(
                (usr for usr in state.get(users_col, []) if usr[id_field] == target_uid),
                None,
            )
            if not sector_user:
                return 404, {"error": f"User record no longer exists in MongoDB {users_col}."}

            challenge["verified"] = True
            challenge["verified_at"] = now

            ttl_session = 7200
            session_exp_ts = int(datetime.now(timezone.utc).timestamp()) + ttl_session
            expires_at = _iso_after_seconds(ttl_session)
            masked = mask_mobile(normalized)
            session_token = _sign_stateless_token(
                f"{scfg['token_prefix']}v1",
                {
                    "s": sector,
                    "u": sector_user[id_field],
                    "n": sector_user["full_name"],
                    "r": sector_user["role"],
                    "m": masked,
                    "e": session_exp_ts,
                    "j": secrets.token_hex(8),
                },
            )
            token_hash = sha256_hex(session_token)

            sessions = [
                s
                for s in state.get(sessions_col, [])
                if datetime.now(timezone.utc) <= _parse_iso(s["expires_at"])
            ]
            sessions.append(
                {
                    "token_hash": token_hash,
                    "user_id": sector_user[id_field],
                    id_field: sector_user[id_field],
                    "full_name": sector_user["full_name"],
                    "role": sector_user["role"],
                    "masked_mobile": masked,
                    "created_at": now,
                    "expires_at": expires_at,
                }
            )
            state[sessions_col] = sessions

            audit_block = create_audit_block(
                index=len(state["audit_chain"]),
                prev_hash=state["audit_chain"][-1]["block_hash"],
                event_type=scfg["auth_event"],
                payload={
                    "election_id": ecfg["election_id"],
                    "sector": sector,
                    "user_id": sector_user[id_field],
                    "role": sector_user["role"],
                    "masked_mobile": masked,
                },
                timestamp=now,
            )
            state["audit_chain"].append(audit_block)
            self._write_state(state)

            officer_profile = {
                "user_id": sector_user[id_field],
                id_field: sector_user[id_field],
                "full_name": sector_user["full_name"],
                "role": sector_user["role"],
                "constituency_scope": sector_user.get("constituency_scope", ""),
                "masked_mobile": masked,
            }
            return 200, {
                "authenticated": True,
                "sector": sector,
                "session_token": session_token,
                "expires_at": expires_at,
                "officer": officer_profile,
                "admin": officer_profile,
                "audit_block": audit_block,
            }

    def validate_sector_session(self, sector: str, session_token: str) -> dict[str, Any] | None:
        """Return sector officer profile if Bearer token is valid and unexpired."""
        scfg = self._sector_cfg(sector)
        id_field = scfg["id_field"]
        token = str(session_token or "").strip()
        if not token:
            return None
        token_hash = sha256_hex(token)
        with self._lock:
            state = self._read_state()
            if token_hash in state.get("revoked_session_hashes", []):
                return None
            session = next(
                (s for s in state.get(scfg["sessions_col"], []) if s.get("token_hash") == token_hash),
                None,
            )
            if session:
                if datetime.now(timezone.utc) > _parse_iso(session["expires_at"]):
                    return None
                uid = session.get("user_id") or session.get(id_field)
                return {
                    "user_id": uid,
                    id_field: uid,
                    "full_name": session["full_name"],
                    "role": session["role"],
                    "masked_mobile": session["masked_mobile"],
                    "expires_at": session["expires_at"],
                }

            signed_sess = _verify_stateless_token(f"{scfg['token_prefix']}v1", token)
            if (
                signed_sess
                and signed_sess.get("s") == sector
                and int(signed_sess.get("e", 0)) >= int(datetime.now(timezone.utc).timestamp())
            ):
                uid = signed_sess.get("u", "")
                exp_iso = (
                    datetime.fromtimestamp(int(signed_sess.get("e", 0)), timezone.utc)
                    .isoformat()
                    .replace("+00:00", "Z")
                )
                return {
                    "user_id": uid,
                    id_field: uid,
                    "full_name": signed_sess.get("n", ""),
                    "role": signed_sess.get("r", ""),
                    "masked_mobile": signed_sess.get("m", ""),
                    "expires_at": exp_iso,
                }
            return None

    def logout_sector_session(self, sector: str, session_token: str) -> dict[str, Any]:
        """Revoke an active sector session token."""
        scfg = self._sector_cfg(sector)
        sessions_col = scfg["sessions_col"]
        token = str(session_token or "").strip()
        token_hash = sha256_hex(token) if token else ""
        with self._lock:
            state = self._read_state()
            before = len(state.get(sessions_col, []))
            state[sessions_col] = [
                s for s in state.get(sessions_col, []) if s.get("token_hash") != token_hash
            ]
            removed = before != len(state[sessions_col])
            revoked_list = state.setdefault("revoked_session_hashes", [])
            if token_hash and token_hash not in revoked_list:
                revoked_list.append(token_hash)
                state["revoked_session_hashes"] = revoked_list[-200:]
                removed = True
            if removed:
                self._write_state(state)
            return {"logged_out": True, "sector": sector, "revoked": removed}

    # Backwards-compatible wrappers for Admin sector callers
    def request_admin_otp(self, raw_mobile: str) -> tuple[int, dict[str, Any]]:
        return self.request_sector_otp("admin", raw_mobile)

    def verify_admin_otp(
        self, raw_mobile: str, challenge_id: str, otp_code: str
    ) -> tuple[int, dict[str, Any]]:
        return self.verify_sector_otp("admin", raw_mobile, challenge_id, otp_code)

    def validate_admin_session(self, session_token: str) -> dict[str, Any] | None:
        return self.validate_sector_session("admin", session_token)

    def logout_admin_session(self, session_token: str) -> dict[str, Any]:
        return self.logout_sector_session("admin", session_token)

    def diagnose_voting_issue(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Diagnose live voter pipeline problems and return localized Help Desk resolutions."""
        raw_query = str(payload.get("query", "")).strip()
        lang = str(payload.get("lang", "en")).strip().lower() or "en"
        query = raw_query.lower()
        last_error = str(payload.get("last_error", "")).strip().lower()
        combined_text = f"{query} {last_error}".strip()
        step = int(payload.get("step", 1) or 1)
        voter_id = str(payload.get("voter_id", "")).strip().upper()
        full_name = str(payload.get("full_name", "")).strip()
        dob = str(payload.get("dob", "")).strip()
        ocr_verified = bool(payload.get("ocr_verified", False))
        liveness_verified = bool(payload.get("liveness_verified", False))
        gps_verified = bool(payload.get("gps_verified", False))
        has_credential = bool(payload.get("has_credential", False))
        has_receipt = bool(payload.get("has_receipt", False))
        selected_choice_id = str(payload.get("selected_choice_id") or "").strip()
        geo_coords = payload.get("geo_coords") or {}

        with self._lock:
            state = self._read_state()

        cfg = state["election_config"]
        election_state = cfg["state"]
        voters = state["voters"]

        exact_voter = next(
            (v for v in voters if v["voter_id"].upper() == voter_id), None
        ) if voter_id else None

        norm_input = re.sub(r"[^A-Z0-9]", "", voter_id)
        norm_match = (
            next(
                (v for v in voters if re.sub(r"[^A-Z0-9]", "", v["voter_id"].upper()) == norm_input),
                None,
            )
            if (norm_input and not exact_voter)
            else None
        )

        voter_found = bool(exact_voter)
        eligible = bool(exact_voter.get("eligible")) if exact_voter else False
        credential_issued = bool(exact_voter.get("credential_issued")) if exact_voter else False

        name_matches = (
            exact_voter["full_name"].lower() == full_name.lower()
            if (exact_voter and full_name)
            else False
        )
        dob_matches = (
            exact_voter["dob"] == dob
            if (exact_voter and dob)
            else False
        )

        allowed_geo = (
            exact_voter.get("allowed_geo", {"lat": 12.9716, "lng": 77.5946, "radius_km": 25.0})
            if exact_voter
            else {"lat": 12.9716, "lng": 77.5946, "radius_km": 25.0}
        )
        gps_in_zone = True
        distance_km = 0.0
        if "lat" in geo_coords and "lng" in geo_coords and exact_voter:
            try:
                distance_km = round(
                    _haversine_km(
                        float(geo_coords["lat"]),
                        float(geo_coords["lng"]),
                        float(allowed_geo["lat"]),
                        float(allowed_geo["lng"]),
                    ),
                    2,
                )
                gps_in_zone = distance_km <= float(allowed_geo.get("radius_km", 25.0))
            except (TypeError, ValueError):
                gps_in_zone = False

        missing_keys = [
            key
            for ok, key in ((ocr_verified, "ocr"), (liveness_verified, "liveness"), (gps_verified, "gps"))
            if not ok
        ]
        missing_checks = [
            {"ocr": "OCR Scan", "liveness": "Liveness Check", "gps": "GPS Validation"}[k]
            for k in missing_keys
        ]
        mismatch_keys: list[str] = []
        if exact_voter and not name_matches:
            mismatch_keys.append("full_name")
        if exact_voter and not dob_matches:
            mismatch_keys.append("dob")

        diagnostics = {
            "step": step,
            "election_state": election_state,
            "voter_id_entered": voter_id,
            "voter_found": voter_found,
            "formatted_voter_id_hint": norm_match["voter_id"] if norm_match else None,
            "eligible": eligible,
            "name_matches": name_matches if exact_voter else None,
            "dob_matches": dob_matches if exact_voter else None,
            "ocr_verified": ocr_verified,
            "liveness_verified": liveness_verified,
            "gps_verified": gps_verified,
            "missing_checks": missing_checks,
            "gps_in_zone": gps_in_zone,
            "distance_km": distance_km,
            "allowed_radius_km": float(allowed_geo.get("radius_km", 25.0)),
            "seat_code": exact_voter.get("constituency_code") if exact_voter else None,
            "constituency": exact_voter.get("constituency") if exact_voter else None,
            "credential_issued": credential_issued,
            "has_credential": has_credential,
            "has_receipt": has_receipt,
        }

        zone_label = (
            f"{diagnostics['constituency']} ({diagnostics['seat_code']})"
            if diagnostics["constituency"]
            else None
        )
        fmt_params = {
            "voter_id": exact_voter["voter_id"] if exact_voter else voter_id,
            "hint": norm_match["voter_id"] if norm_match else "",
            "distance": distance_km,
            "radius": diagnostics["allowed_radius_km"],
            "zone": zone_label,
            "missing_keys": missing_keys,
            "mismatch_keys": mismatch_keys,
        }

        respond = lambda code, sev, acts: localize_helpdesk_report(
            lang, code, sev, acts, fmt_params, diagnostics
        )
        kw = lambda intent, src: any(w in src for w in INTENT_KEYWORDS.get(intent, ()))

        # Try Google Gemini Voting-Only AI Assistant if GEMINI_API_KEY is configured (.env / Vercel Env)
        seat_summaries = [
            f"{s.get('seat_code')}: {s.get('seat_name')}"
            for s in cfg.get("seats", [])
        ]
        gemini_context = {
            "election": {
                "election_id": cfg.get("election_id"),
                "title": cfg.get("title"),
                "state": election_state,
                "seats": seat_summaries,
                "eligible_voters": len(voters),
                "committed_ballots": len(state.get("ballots", [])),
                "rejected_duplicates": len(state.get("duplicate_attempts", [])),
            },
            "session": diagnostics,
        }
        gemini_reply = query_gemini_voting_assistant(
            query=raw_query,
            last_error=last_error,
            lang=lang,
            context_snapshot=gemini_context,
        )
        if gemini_reply:
            clean_lang = lang if lang in SUPPORTED_HELPDESK_LANGS else "en"
            if not gemini_reply.get("in_scope", True):
                out_report = respond("OUT_OF_SCOPE_VOTING_ONLY", "warning", [])
                if str(gemini_reply.get("diagnosis", "")).strip():
                    out_report["diagnosis"] = str(gemini_reply["diagnosis"]).strip()
                out_report["ai_provider"] = "gemini"
                out_report["ai_model"] = gemini_reply.get("model", "")
                return out_report

            act_dict = ACTION_LABELS.get(clean_lang, ACTION_LABELS["en"])
            rec_actions = []
            for idx, aid in enumerate(gemini_reply.get("recommended_action_ids") or []):
                if aid in ALLOWED_ACTION_IDS:
                    rec_actions.append(
                        {
                            "id": aid,
                            "label": act_dict.get(aid) or ACTION_LABELS["en"].get(aid) or aid,
                            "kind": "primary" if idx == 0 else "secondary",
                        }
                    )
            sev = str(gemini_reply.get("severity", "info")).lower()
            if sev not in ("info", "warning", "blocker"):
                sev = "info"
            steps = [
                str(s).strip()
                for s in (gemini_reply.get("resolution_steps") or [])
                if str(s).strip()
            ]
            return {
                "lang": clean_lang,
                "issue_code": "GEMINI_VOTING_ASSISTANT",
                "title": str(gemini_reply.get("title") or "AZERO VoteChain AI Assistant").strip(),
                "severity": sev,
                "diagnosis": str(gemini_reply.get("diagnosis") or "").strip(),
                "resolution_steps": steps,
                "auto_actions": rec_actions[:3],
                "integrity_note": respond("SYSTEM_HEALTHY", "info", [])["integrity_note"],
                "diagnostics": diagnostics,
                "ai_provider": "gemini",
                "ai_model": gemini_reply.get("model", ""),
            }

        # Strict voting-only fallback guard when Gemini key is absent or offline
        if raw_query and not is_voting_system_query(raw_query, last_error):
            return respond("OUT_OF_SCOPE_VOTING_ONLY", "warning", [])

        # 1. Duplicate-vote / nullifier / credential-reclaim errors take priority
        if kw("double_vote", combined_text):
            actions = [
                {"id": "switch_eligible_profile", "kind": "primary"},
                {"id": "reset_voter_session", "kind": "secondary"},
            ]
            if has_receipt:
                actions.insert(0, {"id": "verify_receipt_explorer", "kind": "primary"})
            return respond("DOUBLE_VOTE_OR_NULLIFIER_SPENT", "blocker", actions)

        if (
            kw("credential_duplicate", query)
            or any(w in last_error for w in ("duplicate credential", "already received"))
            or (
                exact_voter
                and credential_issued
                and not has_credential
                and not has_receipt
                and not kw("receipt", query)
            )
        ):
            return respond(
                "CREDENTIAL_ALREADY_ISSUED",
                "blocker",
                [
                    {"id": "switch_eligible_profile", "kind": "primary"},
                    {"id": "reset_voter_session", "kind": "secondary"},
                ],
            )

        # 2. Explicit user questions override generic "pending checks"
        if kw("camera", query) or any(w in last_error for w in ("camera", "webcam")):
            return respond(
                "CAMERA_LIVENESS_BLOCKED",
                "warning",
                [{"id": "use_sandbox_liveness", "kind": "primary"}],
            )

        if kw("accessibility", query):
            return respond(
                "ACCESSIBILITY_LANGUAGE",
                "info",
                [
                    {"id": "enable_readable_mode", "kind": "primary"},
                ],
            )

        if kw("salt", query):
            return respond(
                "SALT_PRIVACY_QUESTION",
                "info",
                [
                    {"id": "regenerate_salt", "kind": "primary"},
                    {"id": "jump_to_step3", "kind": "secondary"},
                ],
            )

        if kw("receipt", query):
            actions = [{"id": "view_seat_results", "kind": "secondary"}]
            if has_receipt:
                actions.insert(0, {"id": "verify_receipt_explorer", "kind": "primary"})
            return respond("RECEIPT_VERIFICATION", "info", actions)

        if kw("ocr", query):
            return respond(
                "OCR_SCAN_ISSUE",
                "warning",
                [
                    {"id": "run_missing_checks", "kind": "primary"},
                    {"id": "sync_profile_fields", "kind": "secondary"},
                ],
            )

        # 3. Live system & backend error root-cause checks
        if election_state == "paused" or kw("paused", combined_text):
            return respond(
                "ELECTION_PAUSED",
                "blocker",
                [{"id": "run_diagnostics", "kind": "secondary"}],
            )

        if election_state == "concluded" or kw("concluded", combined_text):
            actions = [{"id": "view_seat_results", "kind": "primary"}]
            if has_receipt:
                actions.append({"id": "verify_receipt_explorer", "kind": "secondary"})
            return respond("ELECTION_CONCLUDED", "blocker", actions)

        if not gps_in_zone or kw("gps", combined_text):
            return respond(
                "GPS_GEOFENCE_MISMATCH",
                "blocker" if not gps_in_zone else "warning",
                [
                    {"id": "recalibrate_gps", "kind": "primary"},
                    {"id": "verify_and_proceed", "kind": "secondary"},
                ],
            )

        if norm_match:
            return respond(
                "VOTER_ID_FORMAT",
                "warning",
                [{"id": "fix_voter_id_format", "kind": "primary"}],
            )

        if kw("mismatch", query):
            return respond(
                "DOCUMENT_MISMATCH",
                "warning",
                [
                    {"id": "sync_profile_fields", "kind": "primary"},
                    {"id": "verify_and_proceed", "kind": "secondary"},
                ],
            )

        if not voter_found or kw("not_found", combined_text):
            return respond(
                "VOTER_NOT_FOUND",
                "blocker",
                [{"id": "switch_eligible_profile", "kind": "primary"}],
            )

        if exact_voter and (not eligible or kw("ineligible", combined_text)):
            return respond(
                "VOTER_INELIGIBLE",
                "blocker",
                [{"id": "switch_eligible_profile", "kind": "primary"}],
            )

        if (exact_voter and (not name_matches or not dob_matches)) or kw("mismatch", combined_text):
            return respond(
                "DOCUMENT_MISMATCH",
                "warning",
                [
                    {"id": "sync_profile_fields", "kind": "primary"},
                    {"id": "verify_and_proceed", "kind": "secondary"},
                ],
            )

        if step == 1 and missing_keys:
            return respond(
                "INCOMPLETE_CHECKS",
                "warning",
                [
                    {"id": "run_missing_checks", "kind": "primary"},
                    {"id": "verify_and_proceed", "kind": "secondary"},
                ],
            )

        if step == 3 and not has_credential:
            return respond(
                "MISSING_CREDENTIAL_IN_SESSION",
                "warning",
                [{"id": "reset_voter_session", "kind": "primary"}],
            )

        if step == 3 and not selected_choice_id:
            return respond(
                "BALLOT_CANDIDATE_MISSING",
                "info",
                [{"id": "regenerate_salt", "kind": "secondary"}],
            )

        if step == 4 or has_receipt:
            return respond(
                "RECEIPT_VERIFICATION",
                "info",
                [
                    {"id": "verify_receipt_explorer", "kind": "primary"},
                    {"id": "view_seat_results", "kind": "secondary"},
                ],
            )

        next_action = (
            {"id": "verify_and_proceed", "kind": "primary"}
            if step == 1
            else {"id": "jump_to_step3", "kind": "primary"}
        )
        return respond("SYSTEM_HEALTHY", "info", [next_action])
