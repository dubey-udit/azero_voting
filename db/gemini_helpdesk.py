"""Gemini AI integration tailored exclusively for the AZERO VoteChain voting system.

Loads GEMINI_API_KEY from the project root .env file (if present) or process
environment variables (e.g., Vercel Environment Variables), injects live voting
platform context, and enforces strict voting-system-only scope.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from db.helpdesk_i18n import INTENT_KEYWORDS

ROOT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_GEMINI_MODEL = "gemini-2.5-flash"

LANG_NAMES = {
    "en": "English",
    "hi": "Hindi",
    "bn": "Bengali",
    "te": "Telugu",
    "ta": "Tamil",
    "mr": "Marathi",
}

ALLOWED_ACTION_IDS = {
    "run_diagnostics",
    "fix_voter_id_format",
    "sync_profile_fields",
    "run_missing_checks",
    "use_sandbox_liveness",
    "recalibrate_gps",
    "verify_and_proceed",
    "regenerate_salt",
    "jump_to_step3",
    "switch_eligible_profile",
    "reset_voter_session",
    "verify_receipt_explorer",
    "view_seat_results",
    "enable_readable_mode",
}

VOTING_SCOPE_TERMS = (
    # Core voting / platform nouns & verbs
    "vote",
    "voter",
    "voting",
    "ballot",
    "election",
    "candidate",
    "nota",
    "constituency",
    "seat",
    "margin",
    "result",
    "results",
    "tally",
    "turnout",
    "winner",
    "leading",
    "lead",
    # Modules & verification steps
    "azero",
    "votechain",
    "uniqueid",
    "unique id",
    "ocr",
    "liveness",
    "blink",
    "eye",
    "camera",
    "webcam",
    "selfie",
    "gps",
    "geofence",
    "location",
    "zone",
    "mongodb",
    "dob",
    "birth",
    "name",
    "eligibility",
    "eligible",
    "credential",
    "nullifier",
    "salt",
    "blinding",
    "mask",
    "masked",
    "commitment",
    "receipt",
    "rcpt",
    "duplicate",
    "double",
    "fraud",
    "admin",
    "auditor",
    "explorer",
    "otp",
    "hash",
    "block",
    "chain",
    "audit",
    "tamper",
    "ink!",
    "aleph",
    "contract",
    "architecture",
    "privacy",
    "anonymous",
    "anonymity",
    "step 1",
    "step 2",
    "step 3",
    "step 4",
    "paused",
    "concluded",
    "active",
    "help",
    "diagnose",
    "language",
    "readable",
    "hindi",
    "bengali",
    "telugu",
    "tamil",
    "marathi",
    # Non-English voting terms (hi/bn/te/ta/mr)
    "मत",
    "मतदान",
    "मतदाता",
    "चुनाव",
    "उम्मीदवार",
    "रसीद",
    "ভোট",
    "ভোটার",
    "নির্বাচন",
    "ব্যালট",
    "রসিদ",
    "ఓటు",
    "ఓటర్",
    "ఎన్నిక",
    "బ్యాలెట్",
    "రసీదు",
    "வாக்கு",
    "வாக்காளர்",
    "தேர்தல்",
    "ரசீது",
    "मतपत्रिका",
    "निवडणूक",
    "पावती",
)


def load_dotenv_file(env_path: Path | None = None) -> None:
    """Load key=value pairs from .env into os.environ without overriding existing vars."""
    target = env_path or (ROOT_DIR / ".env")
    if not target.is_file():
        return
    try:
        for raw_line in target.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            key = key.strip()
            val = val.strip()
            if len(val) >= 2 and ((val[0] == val[-1] == '"') or (val[0] == val[-1] == "'")):
                val = val[1:-1]
            if key:
                os.environ.setdefault(key, val)
    except OSError:
        pass


def get_configured_gemini_key() -> str:
    """Return configured GEMINI_API_KEY after reading .env, ignoring placeholder values."""
    load_dotenv_file()
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key or key.lower().startswith("your_gemini_api_key"):
        return ""
    return key


def is_voting_system_query(query: str, last_error: str = "") -> bool:
    """Return True when query/error is about the voting system (or empty auto-diagnose)."""
    q = (query or "").strip().lower()
    if not q:
        return True
    combined = f"{q} {(last_error or '').strip().lower()}"
    if any(term in combined for term in VOTING_SCOPE_TERMS):
        return True
    return any(w in combined for words in INTENT_KEYWORDS.values() for w in words)


def build_voting_system_instruction(lang: str, context_snapshot: dict[str, Any]) -> str:
    """Build strict voting-only system instruction covering the entire AZERO VoteChain system."""
    lang_name = LANG_NAMES.get(lang, "English")
    ctx_json = json.dumps(context_snapshot, ensure_ascii=False)
    return (
        "You are the official AI Support & Knowledge Agent exclusively for the "
        "'AZERO VoteChain – Vote for One' digital voting platform.\n\n"
        "STRICT SCOPE RULE (MANDATORY):\n"
        "- You are built ONLY for this voting system.\n"
        "- ONLY answer questions, troubleshooting requests, or explanations directly related to "
        "AZERO VoteChain, elections, voter verification, ballots, receipts, security/privacy, admin/auditor "
        "workflows, architecture, or constituency results.\n"
        "- If the user provides unrelated demo inputs, general-knowledge questions, coding help, math, "
        "weather, recipes, or anything outside this voting system, set \"in_scope\": false and reply "
        "clearly that you are designed exclusively for the AZERO VoteChain voting system and can only assist "
        "with voting-related queries.\n"
        "- Never bypass 1-person-1-vote, Admin/Auditor OTP authentication, 2-blink liveness, GPS geofence, "
        "or ballot anonymity.\n\n"
        "COMPLETE SYSTEM ARCHITECTURE & FEATURES YOU KNOW:\n"
        "1. Module 01 - Voter Dashboard (4-step journey):\n"
        "   - Step 1 (Eligibility & Biometrics): UniqueID Number, Full Legal Name, DOB checked against MongoDB "
        "voters collection; Simulated OCR scan; Camera-Based Liveness Check requiring 2 eye blinks "
        "(live webcam via getUserMedia or 2-blink simulation) before selfie approval; GPS Location Validation "
        "within authorized constituency radius (default 25 km).\n"
        "   - Step 2 (Anonymous Credential & Privacy Firewall): Generates unlinkable credential_token and "
        "one-time nullifier_hash; voter record only marks credential_issued=true without storing the token.\n"
        "   - Step 3 (Masked Ballot): Voter picks a constituency candidate or NOTA; 128-bit random blinding salt "
        "masks choice into masked_ballot_hash and commitment_hash with zero voter identity.\n"
        "   - Step 4 (Verifiable Receipt): Issues RCPT-... receipt, commitment hash, audit block index/hash, "
        "and Duplicate Vote Defense test.\n"
        "2. Module 02 - Election Admin (Mobile + 6-digit OTP gated):\n"
        "   - Lifecycle control (active, paused, concluded), voter registration, live GPS-tracked regional "
        "telemetry & fraud hotspot radar, rejected duplicate audit.\n"
        "3. Module 03 - Auditor Explorer (Mobile + 6-digit OTP gated):\n"
        "   - Append-only SHA-256 audit chain, receipt commitment verification, 4-point cryptographic integrity "
        "audit, and tamper detection simulation.\n"
        "4. Module 04 - System Architecture:\n"
        "   - 5-stage pipeline & Aleph Zero ink! v5 smart contract stub (contracts/azero_votechain/lib.rs).\n"
        "5. Module 05 - Seat Results:\n"
        "   - Live seat-wise winning candidate, vote share, and lead margin across 5 constituencies "
        "(KA-BLR-01 Bengaluru Central, WB-KOL-04 Kolkata South, TS-HYD-02 Hyderabad Jubilee, "
        "DL-NDL-01 New Delhi Metro, MH-PUN-03 Pune West).\n\n"
        f"LIVE SESSION & ELECTION SNAPSHOT (JSON):\n{ctx_json}\n\n"
        f"RESPONSE LANGUAGE: Always respond in {lang_name} ({lang}).\n"
        "Keep 'diagnosis' concise (1-2 short sentences max) and 'resolution_steps' brief and scannable (max 3 short bullets).\n"
        "RETURN VALID JSON ONLY with this exact schema:\n"
        "{\n"
        '  "in_scope": true or false,\n'
        '  "severity": "info" | "warning" | "blocker",\n'
        '  "title": "short clear heading",\n'
        '  "diagnosis": "clear, accurate explanation tailored to the user query and live session state",\n'
        '  "resolution_steps": ["actionable step 1", "actionable step 2"],\n'
        '  "recommended_action_ids": ["optional action id from allowed list"]\n'
        "}\n"
        f"Allowed recommended_action_ids: {sorted(ALLOWED_ACTION_IDS)}"
    )


def query_gemini_voting_assistant(
    *,
    query: str,
    last_error: str,
    lang: str,
    context_snapshot: dict[str, Any],
    timeout_seconds: float = 12.0,
) -> dict[str, Any] | None:
    """Query Google Gemini REST API for voting-only Help Desk answers. Returns None on skip/failure."""
    api_key = get_configured_gemini_key()
    if not api_key:
        return None

    model = os.environ.get("GEMINI_MODEL", DEFAULT_GEMINI_MODEL).strip() or DEFAULT_GEMINI_MODEL
    endpoint = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"

    user_prompt = (
        f"User Query: {query or 'Auto-diagnose my current voting session.'}\n"
        f"Recent UI Error (if any): {last_error or 'None'}"
    )
    body = {
        "systemInstruction": {
            "parts": [{"text": build_voting_system_instruction(lang, context_snapshot)}]
        },
        "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
        "generationConfig": {
            "temperature": 0.2,
            "responseMimeType": "application/json",
        },
    }

    req = urllib.request.Request(
        endpoint,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout_seconds) as resp:
            raw = json.loads(resp.read().decode("utf-8"))
        candidates = raw.get("candidates") or []
        if not candidates:
            return None
        parts = candidates[0].get("content", {}).get("parts") or []
        text = "".join(str(p.get("text", "")) for p in parts).strip()
        if not text:
            return None
        parsed = json.loads(text)
        if not isinstance(parsed, dict):
            return None
        parsed["model"] = model
        return parsed
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, ValueError, KeyError):
        return None
