#!/usr/bin/env python3
"""Print the next Kaze release version from existing git tags."""

from __future__ import annotations

import re
import subprocess
import sys

TAG_RE = re.compile(
    r"^(?:multi-device-)?v(?P<major>\d+)\.(?P<minor>\d+)\.(?P<patch>\d+)-kaze-susfs$"
)


def main() -> int:
    tags = subprocess.check_output(["git", "tag", "-l"], text=True).splitlines()
    latest = (1, 0, -1)
    latest_tag = ""
    for tag in tags:
        match = TAG_RE.match(tag.strip())
        if not match:
            continue
        current = (
            int(match.group("major")),
            int(match.group("minor")),
            int(match.group("patch")),
        )
        if current > latest:
            latest = current
            latest_tag = tag

    major, minor, patch = latest
    version = f"v{major}.{minor}.{patch + 1}"
    release_tag = f"{version}-kaze-susfs"
    print(f"latest_tag={latest_tag or 'none'}")
    print(f"version={version}")
    print(f"tag={release_tag}")
    if len(sys.argv) > 1 and sys.argv[1] == "--github-output":
        output = sys.argv[2] if len(sys.argv) > 2 else ""
        if not output:
            raise SystemExit("GITHUB_OUTPUT path missing")
        with open(output, "a", encoding="utf-8") as handle:
            handle.write(f"version={version}\n")
            handle.write(f"tag={release_tag}\n")
            handle.write(f"latest_tag={latest_tag}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
