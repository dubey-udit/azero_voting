"""Vercel Python serverless entrypoint for AZERO VoteChain – Vote for One."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from urllib.parse import parse_qsl, urlencode, urlparse  # noqa: E402
from server import VoteChainRequestHandler  # noqa: E402


def resolve_vercel_request_path(raw_path: str, headers: Any = None) -> str:
    """Restore original request path + query when Vercel rewrites /(.*) -> /api/index.py?__vpath=/..."""
    parsed = urlparse(raw_path or "/")
    if parsed.path != "/api/index.py":
        return raw_path or "/"

    pairs = parse_qsl(parsed.query, keep_blank_values=True)
    vpath = None
    filtered_pairs: list[tuple[str, str]] = []
    for k, v in pairs:
        if k == "__vpath" and vpath is None:
            vpath = v
        else:
            filtered_pairs.append((k, v))

    if not vpath and headers is not None:
        for hdr in ("x-vercel-original-url", "x-original-url", "x-forwarded-uri", "x-matched-path"):
            hdr_val = headers.get(hdr)
            if hdr_val and hdr_val != "/api/index.py":
                return str(hdr_val)

    target_path = vpath if vpath else "/"
    if not target_path.startswith("/"):
        target_path = f"/{target_path}"
    if filtered_pairs:
        sep = "&" if "?" in target_path else "?"
        target_path = f"{target_path}{sep}{urlencode(filtered_pairs)}"
    return target_path


class handler(VoteChainRequestHandler):
    """Vercel serverless HTTP handler delegating GET/POST routes cleanly."""

    def do_GET(self) -> None:
        self.path = resolve_vercel_request_path(self.path, getattr(self, "headers", None))
        super().do_GET()

    def do_POST(self) -> None:
        self.path = resolve_vercel_request_path(self.path, getattr(self, "headers", None))
        super().do_POST()
