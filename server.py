"""HTTP server and REST API for AZERO VoteChain – Vote for One."""

from __future__ import annotations

import argparse
import json
import mimetypes
import os
import sys
import threading
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from db.mongo_store import VoteChainStore  # noqa: E402

STATIC_DIR = BASE_DIR / "static"
CONTRACT_FILE = BASE_DIR / "contracts" / "azero_votechain" / "lib.rs"

_SHARED_STORE_LOCK = threading.Lock()
_SHARED_STORE: VoteChainStore | None = None


def get_shared_store() -> VoteChainStore:
    """Return a lazily initialized shared store instance for serverless handlers."""
    global _SHARED_STORE
    with _SHARED_STORE_LOCK:
        if _SHARED_STORE is None:
            _SHARED_STORE = VoteChainStore()
        return _SHARED_STORE


class VoteChainHTTPServer(ThreadingHTTPServer):
    """Threading HTTP server holding a shared VoteChainStore instance."""

    allow_reuse_address = True

    def __init__(self, server_address: tuple[str, int], store: VoteChainStore) -> None:
        self.store = store
        super().__init__(server_address, VoteChainRequestHandler)


class VoteChainRequestHandler(BaseHTTPRequestHandler):
    """Request handler serving REST API endpoints and static frontend assets."""

    server_version = "AZEROVoteChainDemo/2026.1"

    def log_message(self, format: str, *args: Any) -> None:
        # Keep console output clean and informative
        sys.stdout.write(f"[VoteChain] {self.address_string()} - {format % args}\n")

    def _get_store(self) -> VoteChainStore:
        store = getattr(self.server, "store", None) if getattr(self, "server", None) else None
        if store is None:
            store = get_shared_store()
        return store

    def _send_json(self, status: int, data: Any) -> None:
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self) -> dict[str, Any] | None:
        length_header = self.headers.get("Content-Length", "0")
        try:
            length = int(length_header)
        except ValueError:
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Invalid Content-Length header."})
            return None

        if length <= 0:
            return {}
        if length > 1_048_576:
            self._send_json(HTTPStatus.REQUEST_ENTITY_TOO_LARGE, {"error": "Payload too large."})
            return None

        raw = self.rfile.read(length)
        try:
            parsed = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Malformed JSON payload."})
            return None

        if not isinstance(parsed, dict):
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": "JSON body must be an object."})
            return None
        return parsed

    def _extract_bearer_token(self) -> str:
        auth_header = self.headers.get("Authorization", "").strip()
        if auth_header.lower().startswith("bearer "):
            return auth_header[7:].strip()
        return ""

    def _require_sector_auth(self, store: VoteChainStore, sector: str) -> dict[str, Any] | None:
        token = self._extract_bearer_token()
        officer = store.validate_sector_session(sector, token)
        if not officer:
            label = "Admin" if sector == "admin" else "Auditor"
            self._send_json(
                HTTPStatus.UNAUTHORIZED,
                {
                    "error": f"{label} authentication required. Please log in with a registered mobile number and OTP.",
                    "auth_required": True,
                    "sector": sector,
                },
            )
            return None
        return officer

    def _handle_sector_auth_get(self, path: str, store: VoteChainStore) -> bool:
        for sector, key in (("admin", "admins"), ("auditor", "auditors")):
            prefix = f"/api/{sector}/auth"
            if path == f"{prefix}/directory":
                self._send_json(HTTPStatus.OK, {key: store.list_sector_directory(sector)})
                return True
            if path == f"{prefix}/session":
                officer = self._require_sector_auth(store, sector)
                if officer:
                    self._send_json(
                        HTTPStatus.OK,
                        {"authenticated": True, "sector": sector, "officer": officer, sector: officer},
                    )
                return True
        return False

    def _handle_sector_auth_post(
        self, path: str, body: dict[str, Any], store: VoteChainStore
    ) -> bool:
        for sector in ("admin", "auditor"):
            prefix = f"/api/{sector}/auth"
            if path == f"{prefix}/request-otp":
                code, resp = store.request_sector_otp(sector, str(body.get("mobile_number", "")))
                self._send_json(code, resp)
                return True
            if path == f"{prefix}/verify-otp":
                code, resp = store.verify_sector_otp(
                    sector,
                    str(body.get("mobile_number", "")),
                    str(body.get("challenge_id", "")),
                    str(body.get("otp_code", "")),
                )
                self._send_json(code, resp)
                return True
            if path == f"{prefix}/logout":
                token = self._extract_bearer_token()
                self._send_json(HTTPStatus.OK, store.logout_sector_session(sector, token))
                return True
        return False

    def _serve_static(self, raw_path: str) -> None:
        rel_path = "index.html" if raw_path in ("/", "") else raw_path.lstrip("/")
        candidate = (STATIC_DIR / rel_path).resolve()
        static_root = STATIC_DIR.resolve()

        if static_root not in candidate.parents and candidate != static_root:
            self._send_json(HTTPStatus.FORBIDDEN, {"error": "Access denied."})
            return

        if not candidate.is_file():
            # SPA fallback to index.html for unknown frontend routes
            if "." not in Path(rel_path).name:
                candidate = static_root / "index.html"
            else:
                self._send_json(HTTPStatus.NOT_FOUND, {"error": "Asset not found."})
                return

        suffix = candidate.suffix.lower()
        explicit_types = {
            ".html": "text/html; charset=utf-8",
            ".css": "text/css; charset=utf-8",
            ".js": "application/javascript; charset=utf-8",
            ".json": "application/json; charset=utf-8",
            ".svg": "image/svg+xml; charset=utf-8",
            ".rs": "text/plain; charset=utf-8",
        }
        if suffix in explicit_types:
            content_type = explicit_types[suffix]
        else:
            mime_type, _ = mimetypes.guess_type(str(candidate))
            content_type = mime_type or "application/octet-stream"
            if content_type.startswith("text/"):
                content_type = f"{content_type}; charset=utf-8"

        data = candidate.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path
        store = self._get_store()

        if path == "/api/overview":
            self._send_json(HTTPStatus.OK, store.get_overview())
            return

        if path == "/api/results/seats":
            self._send_json(HTTPStatus.OK, store.get_seat_results())
            return

        if path == "/api/telemetry/gps":
            if not self._require_sector_auth(store, "admin"):
                return
            self._send_json(HTTPStatus.OK, store.get_gps_telemetry())
            return

        if path == "/api/voters":
            self._send_json(HTTPStatus.OK, {"voters": store.list_voters()})
            return

        if self._handle_sector_auth_get(path, store):
            return

        if path == "/api/admin/duplicates":
            if not self._require_sector_auth(store, "admin"):
                return
            self._send_json(HTTPStatus.OK, {"duplicates": store.list_duplicate_attempts()})
            return

        if path == "/api/explorer":
            if not self._require_sector_auth(store, "auditor"):
                return
            self._send_json(HTTPStatus.OK, store.get_explorer_data())
            return

        if path == "/api/explorer/verify":
            if not self._require_sector_auth(store, "auditor"):
                return
            qs = parse_qs(parsed.query)
            commitment = qs.get("commitment", [""])[0]
            if not commitment:
                self._send_json(
                    HTTPStatus.BAD_REQUEST,
                    {"error": "Query parameter 'commitment' is required."},
                )
                return
            self._send_json(HTTPStatus.OK, store.verify_receipt(commitment))
            return

        if path == "/api/architecture/contract":
            source = CONTRACT_FILE.read_text(encoding="utf-8") if CONTRACT_FILE.is_file() else ""
            self._send_json(
                HTTPStatus.OK,
                {
                    "contract_name": "azero_votechain",
                    "framework": "Aleph Zero ink! v5 (Implementation Stub)",
                    "status": "DEMO_STUB_NOT_DEPLOYED",
                    "file_path": "contracts/azero_votechain/lib.rs",
                    "source": source,
                },
            )
            return

        if path.startswith("/api/"):
            self._send_json(HTTPStatus.NOT_FOUND, {"error": f"Unknown API endpoint: {path}"})
            return

        self._serve_static(path)

    def do_POST(self) -> None:
        path = urlparse(self.path).path
        store = self._get_store()
        body = self._read_json_body()
        if body is None:
            return

        if self._handle_sector_auth_post(path, body, store):
            return

        if path == "/api/voters/register":
            if not self._require_sector_auth(store, "admin"):
                return
            code, resp = store.register_voter(body)
            self._send_json(code, resp)
            return

        if path == "/api/voter/verify":
            code, resp = store.verify_voter_eligibility(body)
            self._send_json(code, resp)
            return

        if path == "/api/voter/credential":
            code, resp = store.issue_anonymous_credential(body)
            self._send_json(code, resp)
            return

        if path == "/api/voter/ballot":
            code, resp = store.cast_masked_ballot(body)
            self._send_json(code, resp)
            return

        if path == "/api/helpdesk/diagnose":
            self._send_json(HTTPStatus.OK, store.diagnose_voting_issue(body))
            return

        if path == "/api/admin/state":
            if not self._require_sector_auth(store, "admin"):
                return
            code, resp = store.set_election_state(str(body.get("state", "")))
            self._send_json(code, resp)
            return

        if path == "/api/admin/reset":
            if not self._require_sector_auth(store, "admin"):
                return
            overview = store.reset_demo()
            self._send_json(HTTPStatus.OK, {"reset": True, "overview": overview})
            return

        if path == "/api/explorer/audit":
            if not self._require_sector_auth(store, "auditor"):
                return
            explorer = store.get_explorer_data()
            self._send_json(HTTPStatus.OK, explorer["audit_summary"])
            return

        if path == "/api/explorer/simulate-tamper":
            if not self._require_sector_auth(store, "auditor"):
                return
            self._send_json(HTTPStatus.OK, store.simulate_tamper_detection())
            return

        self._send_json(HTTPStatus.NOT_FOUND, {"error": f"Unknown API endpoint: {path}"})


def create_server(host: str = "127.0.0.1", port: int = 8086) -> VoteChainHTTPServer:
    """Create a configured VoteChainHTTPServer instance."""
    store = VoteChainStore()
    return VoteChainHTTPServer((host, port), store)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run AZERO VoteChain – Vote for One")
    parser.add_argument("--host", default=os.environ.get("VOTECHAIN_HOST", "127.0.0.1"))
    parser.add_argument("--port", type=int, default=int(os.environ.get("PORT", "8086")))
    args = parser.parse_args()

    server = create_server(host=args.host, port=args.port)
    print(f"AZERO VoteChain – Vote for One running at http://{args.host}:{args.port}")
    print(f"Storage mode: {server.store.storage_mode}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down AZERO VoteChain server.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
