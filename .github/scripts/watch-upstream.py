#!/usr/bin/env python3
"""Notify when KazeSU, SusFS, or the pdx234 LOS kernel moved past the last build."""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STATE_PATH = ROOT / ".github" / "watcher-state.json"
RELEASE_YML = ROOT / ".github" / "workflows" / "release.yml"
LINEAGE_API = "https://download.lineageos.org/api/v2/devices/pdx234/builds"
KAZE_API = "https://api.github.com/repos/KazeSU/KazeSU/releases/latest"
SUSFS_API = (
    "https://gitlab.com/api/v4/projects/simonpunk%2Fsusfs4ksu"
    "/repository/branches/gki-android13-5.15"
)
UA = "sony-sm8550-kaze-watcher"


def http_json(url: str) -> object:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=45) as resp:
        return json.load(resp)


def http_bytes(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=180) as resp:
        return resp.read()


def read_pins() -> dict[str, str]:
    pins: dict[str, str] = {}
    for line in RELEASE_YML.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if stripped.startswith("KAZE_PIN:"):
            pins["kaze"] = stripped.split(":", 1)[1].strip()
        elif stripped.startswith("KERNEL_REF:"):
            pins["kernel_ref"] = stripped.split(":", 1)[1].strip()
        elif stripped.startswith("KERNEL_LOCALVERSION:"):
            pins["localversion"] = stripped.split(":", 1)[1].strip()
    missing = [key for key in ("kaze", "kernel_ref", "localversion") if key not in pins]
    if missing:
        raise SystemExit(f"missing pins in release.yml: {', '.join(missing)}")
    return pins


def boot_kernel_version(image: bytes) -> str:
    start = 0
    needle = b"Linux version "
    while True:
        idx = image.find(needle, start)
        if idx < 0:
            raise SystemExit("Linux version string not found in boot.img")
        raw = image[idx : idx + 120].split(b"\x00", 1)[0]
        text = raw.decode("ascii", "replace")
        if "%s" not in text:
            # "Linux version 5.15.223-gf9afcff656de (root@...)"
            return text.split()[2]
        start = idx + len(needle)


def latest_boot() -> tuple[str, str, str]:
    builds = http_json(LINEAGE_API)
    if not isinstance(builds, list) or not builds:
        raise SystemExit("LineageOS API returned no pdx234 builds")
    latest = builds[0]
    date = latest["date"].replace("-", "")
    boot = next(item for item in latest["files"] if item["filename"] == "boot.img")
    return date, boot["url"], boot["sha256"]


def notify(title: str, body: str) -> None:
    topic = os.environ.get("NTFY_TOPIC", "").strip()
    if not topic:
        raise SystemExit("NTFY_TOPIC is not set")
    server = (os.environ.get("NTFY_SERVER") or "https://ntfy.sh").rstrip("/")
    headers = {
        "User-Agent": UA,
        "Title": title,
        "Priority": "default",
        "Tags": "kernel",
        "Content-Type": "text/plain; charset=utf-8",
    }
    token = os.environ.get("NTFY_TOKEN", "").strip()
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(
        f"{server}/{topic}",
        data=body.encode("utf-8"),
        headers=headers,
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        resp.read()


def main() -> int:
    pins = read_pins()
    state = json.loads(STATE_PATH.read_text(encoding="utf-8"))
    changes: list[str] = []

    kaze = http_json(KAZE_API)
    kaze_tag = kaze["tag_name"]
    if kaze_tag != pins["kaze"] and kaze_tag != state.get("notified_kaze"):
        changes.append(
            f"KazeSU {kaze_tag} (pin actuel {pins['kaze']})\n{kaze['html_url']}"
        )

    susfs = http_json(SUSFS_API)
    susfs_sha = susfs["commit"]["id"]
    susfs_title = susfs["commit"]["title"]
    if susfs_sha != state.get("susfs_sha") and susfs_sha != state.get("notified_susfs"):
        changes.append(
            "SusFS gki-android13-5.15 "
            f"{susfs_sha[:12]} — {susfs_title}\n"
            f"dernier build {state.get('susfs_sha', '')[:12]}\n"
            "https://gitlab.com/simonpunk/susfs4ksu/-/tree/gki-android13-5.15"
        )

    nightly, boot_url, boot_sha = latest_boot()
    kernel_version = state.get("kernel_version", "")
    if nightly != state.get("nightly"):
        image = http_bytes(boot_url)
        import hashlib

        digest = hashlib.sha256(image).hexdigest()
        if digest != boot_sha:
            raise SystemExit(f"boot.img sha256 mismatch for {nightly}")
        kernel_version = boot_kernel_version(image)
        expected_suffix = pins["localversion"]
        if expected_suffix not in kernel_version and kernel_version != state.get("kernel_version"):
            changes.append(
                f"Kernel LOS pdx234 {kernel_version} (nightly {nightly})\n"
                f"pin actuel {pins['kernel_ref'][:12]} / -{expected_suffix}\n"
                "Mettre a jour la ROM avant de flasher un kernel reconstruit.\n"
                f"{boot_url}"
            )
        elif kernel_version != state.get("kernel_version") and kernel_version != state.get("notified_kernel"):
            changes.append(
                f"Kernel LOS pdx234 {kernel_version} (nightly {nightly})\n"
                f"pin actuel -{expected_suffix}\n"
                f"{boot_url}"
            )
        state["nightly"] = nightly
        state["kernel_version"] = kernel_version
        state["boot_sha256"] = boot_sha
    else:
        print(f"nightly unchanged: {nightly}")

    print(f"kaze latest={kaze_tag} pin={pins['kaze']}")
    print(f"susfs tip={susfs_sha}")
    print(f"kernel={kernel_version} nightly={nightly}")

    if changes:
        body = "\n\n".join(changes)
        body += "\n\nPas de rebuild automatique. Verifier les patches avant de relancer le kernel."
        print(body)
        if os.environ.get("WATCH_DRY_RUN") == "1":
            print("dry-run: notification skipped")
        else:
            notify("Kernel: mise a jour disponible", body)
        if kaze_tag != pins["kaze"]:
            state["notified_kaze"] = kaze_tag
        if susfs_sha != state.get("susfs_sha"):
            state["notified_susfs"] = susfs_sha
        if kernel_version and pins["localversion"] not in kernel_version:
            state["notified_kernel"] = kernel_version
    else:
        print("no rebuild signal")

    STATE_PATH.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except urllib.error.URLError as exc:
        raise SystemExit(f"network error: {exc}") from exc
