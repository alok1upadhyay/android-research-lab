#!/usr/bin/env python3
"""record-env — capture host/tool provenance without secrets.

Exit codes:
  0 success
  2 unexpected failure
"""

from __future__ import annotations

import argparse
import json
import platform
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from srew.schema_lib import validate_document  # noqa: E402

TOOL_COMMANDS = {
    "jadx": ["jadx", "--version"],
    "frida": ["frida", "--version"],
    "ollama": ["ollama", "--version"],
    "apktool": ["apktool", "--version"],
    "adb": ["adb", "version"],
}


def _run_version(cmd: list[str]) -> str | None:
    if shutil.which(cmd[0]) is None:
        return None
    try:
        proc = subprocess.run(
            cmd,
            check=False,
            capture_output=True,
            text=True,
            timeout=15,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    text = (proc.stdout or proc.stderr or "").strip()
    if not text:
        return None
    # First line only; never dump env or long banners wholesale.
    return text.splitlines()[0][:200]


def collect_environment() -> dict:
    tools = {name: _run_version(cmd) for name, cmd in TOOL_COMMANDS.items()}
    doc = {
        "schema_version": "1.0.0",
        "recorded_at": datetime.now(timezone.utc).isoformat(),
        "os": platform.system(),
        "os_version": platform.release(),
        "architecture": platform.machine(),
        "python_version": platform.python_version(),
        "tools": tools,
    }
    validate_document("environment", doc)
    return doc


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Record OS/Python/tool versions (no secrets)."
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        help="Optional path to write JSON (directories must already exist)",
    )
    args = parser.parse_args(argv)
    try:
        doc = collect_environment()
        payload = json.dumps(doc, indent=2, sort_keys=True) + "\n"
        if args.output:
            args.output.write_text(payload, encoding="utf-8")
        print(payload, end="")
        return 0
    except Exception as exc:  # noqa: BLE001
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
