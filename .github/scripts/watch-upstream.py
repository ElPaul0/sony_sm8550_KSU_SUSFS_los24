#!/usr/bin/env python3
"""Notify when KazeSU, SusFS, or a pdx234/pdx237 LOS kernel moved past the last build."""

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
DEVICES = ("pdx234", "pdx237")
LINEAGE_API = "https://download.lineageos.org/api/v2/devices/{device}/builds"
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


def latest_boot(device: str) -> tuple[str, str, str]:
    builds = http_json(LINEAGE_API.format(device=device))
    if not isinstance(builds, list) or not builds:
        raise SystemExit(f"LineageOS API returned no {device} builds")
    latest = builds[0]
    date = latest["date"].replace("-", "")
    boot = next(item for item in latest["files"] if item["filename"] == "boot.img")
    return date, boot["url"], boot["sha256"]


def device_record(state: dict, device: str) -> dict[str, str]:
    devices = state.setdefault("devices", {})
    record = devices.get(device)
    if not isinstance(record, dict):
        record = {}
    if device == "pdx234":
        record.setdefault("kernel_version", state.get("kernel_version", ""))
        record.setdefault("nightly", state.get("nightly", ""))
        record.setdefault("boot_sha256", state.get("boot_sha256", ""))
        record.setdefault("notified_kernel", state.get("notified_kernel", ""))
    else:
        record.setdefault("kernel_version", "")
        record.setdefault("nightly", "")
        record.setdefault("boot_sha256", "")
        record.setdefault("notified_kernel", "")
    devices[device] = record
    return record


def store_device_record(state: dict, device: str, record: dict[str, str]) -> None:
    state.setdefault("devices", {})[device] = record
    if device == "pdx234":
        state["kernel_version"] = record.get("kernel_version", "")
        state["nightly"] = record.get("nightly", "")
        state["boot_sha256"] = record.get("boot_sha256", "")
        state["notified_kernel"] = record.get("notified_kernel", "")


def report_source(name: str, local: str, latest: str, current: bool, already_notified: bool) -> None:
    print(f"=== {name} ===")
    print(f"local:  {local}")
    print(f"latest: {latest}")
    if current:
        print("status: up to date")
    else:
        print("status: latest version found")
        if already_notified:
            print("note: already notified for this version")
    print()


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

    kaze_current = kaze_tag == pins["kaze"]
    susfs_current = susfs_sha == state.get("susfs_sha")
    kernel_status: dict[str, bool] = {}

    report_source(
        "KazeSU",
        pins["kaze"],
        kaze_tag,
        kaze_current,
        (not kaze_current) and kaze_tag == state.get("notified_kaze"),
    )
    report_source(
        "SusFS gki-android13-5.15",
        state.get("susfs_sha", ""),
        f"{susfs_sha} — {susfs_title}",
        susfs_current,
        (not susfs_current) and susfs_sha == state.get("notified_susfs"),
    )

    import hashlib

    for device in DEVICES:
        record = device_record(state, device)
        nightly, boot_url, boot_sha = latest_boot(device)
        kernel_version = record.get("kernel_version", "")
        previous_kernel = kernel_version
        previous_nightly = record.get("nightly", "")
        if nightly != previous_nightly:
            image = http_bytes(boot_url)
            digest = hashlib.sha256(image).hexdigest()
            if digest != boot_sha:
                raise SystemExit(f"boot.img sha256 mismatch for {device} {nightly}")
            kernel_version = boot_kernel_version(image)
            expected_suffix = pins["localversion"]
            if not previous_kernel:
                if expected_suffix not in kernel_version:
                    changes.append(
                        f"Kernel LOS {device} {kernel_version} (nightly {nightly})\n"
                        f"pin actuel {pins['kernel_ref'][:12]} / -{expected_suffix}\n"
                        "Mettre a jour la ROM avant de flasher un kernel reconstruit.\n"
                        f"{boot_url}"
                    )
            elif expected_suffix not in kernel_version and kernel_version != previous_kernel:
                changes.append(
                    f"Kernel LOS {device} {kernel_version} (nightly {nightly})\n"
                    f"pin actuel {pins['kernel_ref'][:12]} / -{expected_suffix}\n"
                    "Mettre a jour la ROM avant de flasher un kernel reconstruit.\n"
                    f"{boot_url}"
                )
            elif kernel_version != previous_kernel and kernel_version != record.get("notified_kernel"):
                changes.append(
                    f"Kernel LOS {device} {kernel_version} (nightly {nightly})\n"
                    f"pin actuel -{expected_suffix}\n"
                    f"{boot_url}"
                )
            record["nightly"] = nightly
            record["kernel_version"] = kernel_version
            record["boot_sha256"] = boot_sha
        kernel_current = bool(kernel_version) and pins["localversion"] in kernel_version
        kernel_status[device] = kernel_current
        report_source(
            f"LOS kernel {device}",
            f"{previous_kernel or 'unknown'} (nightly {previous_nightly or 'none'}, pin -{pins['localversion']})",
            f"{kernel_version or 'unknown'} (nightly {nightly})",
            kernel_current,
            (not kernel_current) and kernel_version == record.get("notified_kernel"),
        )
        if changes and kernel_version and pins["localversion"] not in kernel_version:
            record["notified_kernel"] = kernel_version
        store_device_record(state, device, record)

    print("=== Conclusion ===")
    stale = [
        name
        for name, current in (
            ("KazeSU", kaze_current),
            ("SusFS", susfs_current),
            ("LOS kernel pdx234", kernel_status["pdx234"]),
            ("LOS kernel pdx237", kernel_status["pdx237"]),
        )
        if not current
    ]
    if not stale:
        print("all sources up to date")
        print("notification: none")
    else:
        print("latest version found: " + ", ".join(stale))
        if changes:
            body = "\n\n".join(changes)
            body += "\n\nPas de rebuild automatique. Verifier les patches avant de relancer le kernel."
            if os.environ.get("WATCH_DRY_RUN") == "1":
                print("notification: skipped (dry-run)")
            else:
                notify("Kernel: mise a jour disponible", body)
                print("notification: sent")
        else:
            print("notification: none, already sent for the current latest version")

    if changes:
        if kaze_tag != pins["kaze"]:
            state["notified_kaze"] = kaze_tag
        if susfs_sha != state.get("susfs_sha"):
            state["notified_susfs"] = susfs_sha

    STATE_PATH.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except urllib.error.URLError as exc:
        raise SystemExit(f"network error: {exc}") from exc
