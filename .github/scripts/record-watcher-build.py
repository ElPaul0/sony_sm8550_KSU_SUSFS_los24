#!/usr/bin/env python3
"""Record the SusFS commit used by a successful kernel release."""

from __future__ import annotations

import json
import sys
from pathlib import Path

STATE_PATH = Path(__file__).resolve().parents[1] / "watcher-state.json"


def main() -> int:
    if len(sys.argv) != 2 or len(sys.argv[1]) != 40:
        raise SystemExit("usage: record-watcher-build.py <susfs_sha>")
    sha = sys.argv[1].lower()
    if any(ch not in "0123456789abcdef" for ch in sha):
        raise SystemExit(f"invalid SusFS SHA: {sha}")

    state = json.loads(STATE_PATH.read_text(encoding="utf-8"))
    state["susfs_sha"] = sha
    state["notified_susfs"] = ""
    state["notified_kaze"] = ""
    STATE_PATH.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    print(f"watcher susfs_sha={sha}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
