"""Vercel Python serverless entrypoint for AZERO VoteChain – Vote for One."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from server import VoteChainRequestHandler  # noqa: E402


class handler(VoteChainRequestHandler):
    """Vercel serverless HTTP handler delegating GET/POST routes cleanly."""
