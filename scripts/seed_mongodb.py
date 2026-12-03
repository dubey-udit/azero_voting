"""Optional helper script to initialize/reset a MongoDB database when MONGODB_URI is set."""

from __future__ import annotations

import os
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from db.mongo_store import VoteChainStore  # noqa: E402


def main() -> None:
    uri = os.environ.get("MONGODB_URI", "").strip()
    store = VoteChainStore()
    overview = store.reset_demo()
    print(f"Seeded AZERO VoteChain database (mode={overview['storage_mode']})")
    if not uri:
        print("Tip: Set MONGODB_URI and install pymongo to target a live MongoDB server.")


if __name__ == "__main__":
    main()
