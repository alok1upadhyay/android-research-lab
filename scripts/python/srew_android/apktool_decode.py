#!/usr/bin/env python3
"""apktool-decode — read-only APKTool decode into gitignored local/android/.

Exit codes:
  0 success
  2 usage / validation error
  3 tool / I/O failure
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from srew.evidence_store import sha256_file  # noqa: E402
from srew.paths import resolve_existing_file  # noqa: E402
from srew_android.execution_record import (  # noqa: E402
    build_execution_record,
    new_run_id,
    utc_now,
    write_execution_record,
)
from srew_android.paths import (  # noqa: E402
    android_local_root,
    ensure_under_android_local,
    sanitize_path_for_commit,
)

CASE_ID_DEFAULT = "002-owned-android-static"
DEFAULT_EXPECTED_SHA256 = (
    "084de19b5c925b427db3d53b8aa29b83ae2baa2c9a2142ffcb2d5f84c0992d40"
)


class DecodeError(Exception):
    """Raised for validation or APKTool failures."""


def find_apktool() -> Path | None:
    on_path = shutil.which("apktool")
    return Path(on_path) if on_path else None


def apktool_version(apktool: Path | None) -> str | None:
    if apktool is None:
        return None
    try:
        proc = subprocess.run(
            [str(apktool), "--version"],
            check=False,
            capture_output=True,
            text=True,
            timeout=30,
        )
        out = (proc.stdout or proc.stderr or "").strip().splitlines()
        return out[0] if out else None
    except (OSError, subprocess.TimeoutExpired):
        return None


def verify_sha256(apk_path: Path, expected: str | None) -> str:
    digest, _size = sha256_file(apk_path)
    if expected and digest.lower() != expected.lower():
        raise DecodeError(
            f"SHA-256 mismatch: expected {expected.lower()}, got {digest}"
        )
    return digest


def run_apktool_decode(
    *,
    apk_path: Path,
    output_dir: Path,
    apktool: Path,
    force: bool = False,
    timeout: int = 300,
) -> dict[str, Any]:
    if output_dir.exists() and any(output_dir.iterdir()) and not force:
        raise DecodeError(
            f"Output directory already exists and is not empty: {output_dir}. "
            "Refuse silent overwrite (pass force=True only for explicit rebuild)."
        )
    if force and output_dir.exists():
        shutil.rmtree(output_dir)

    cmd = [str(apktool), "d", str(apk_path), "-o", str(output_dir)]
    try:
        proc = subprocess.run(
            cmd,
            check=False,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired as exc:
        raise DecodeError(f"apktool timed out after {timeout}s") from exc
    except OSError as exc:
        raise DecodeError(f"failed to execute apktool: {exc}") from exc

    result: dict[str, Any] = {
        "command": [sanitize_path_for_commit(c) for c in cmd],
        "exit_status": proc.returncode,
        "stdout": proc.stdout or "",
        "stderr": proc.stderr or "",
        "output_dir": sanitize_path_for_commit(output_dir),
    }
    if proc.returncode != 0:
        raise DecodeError(
            f"apktool exited {proc.returncode}: "
            f"{(proc.stderr or proc.stdout or '').strip()[:500]}"
        )
    if not (output_dir / "apktool.yml").is_file():
        raise DecodeError("apktool reported success but apktool.yml is missing")
    return result


def summarise_tree(output_dir: Path) -> dict[str, Any]:
    smali_dirs = sorted(
        p.name for p in output_dir.iterdir() if p.is_dir() and p.name.startswith("smali")
    )
    return {
        "has_android_manifest": (output_dir / "AndroidManifest.xml").is_file(),
        "has_apktool_yml": (output_dir / "apktool.yml").is_file(),
        "has_res": (output_dir / "res").is_dir(),
        "has_assets": (output_dir / "assets").is_dir(),
        "has_lib": (output_dir / "lib").is_dir(),
        "smali_directories": smali_dirs,
    }


def write_case_summary(
    *,
    case_id: str,
    run_id: str,
    digest: str,
    size_bytes: int,
    apktool_ver: str | None,
    decode_meta: dict[str, Any],
    tree: dict[str, Any],
    output_dir: Path,
    metadata_dir: Path | None = None,
) -> Path:
    summary = {
        "decode_version": "1.0.0",
        "run_id": run_id,
        "tool": {
            "name": "apktool",
            "version": apktool_ver,
            "exit_status": decode_meta["exit_status"],
        },
        "artifact": {
            "sha256": digest,
            "size_bytes": size_bytes,
        },
        "output": {
            "path": sanitize_path_for_commit(output_dir),
            "tree": tree,
        },
        "notes": [
            "Decode is read-only relative to the input APK (no rebuild/re-sign).",
            "Raw decode tree is gitignored under local/android/.",
        ],
    }
    meta_dir = metadata_dir or (
        Path(__file__).resolve().parents[3] / "cases" / case_id / "metadata"
    )
    meta_dir.mkdir(parents=True, exist_ok=True)
    path = meta_dir / "apktool-decode.json"
    text = json.dumps(summary, indent=2, sort_keys=True) + "\n"
    for marker, placeholder in (
        ("/Users/thiink-alok/hearing-companion-lab", "$HEARING_COMPANION_LAB"),
        (
            "/Users/thiink-alok/Projects/android-research-lab",
            "$ANDROID_RESEARCH_LAB",
        ),
    ):
        text = text.replace(marker, placeholder)
    home = str(Path.home())
    if home:
        text = text.replace(home, "$HOME")
    path.write_text(text, encoding="utf-8")
    return path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Decode an APK with APKTool into local/android/<case>/apktool/"
    )
    parser.add_argument("apk", help="Path to APK file")
    parser.add_argument("--case-id", default=CASE_ID_DEFAULT)
    parser.add_argument(
        "--expected-sha256",
        default=DEFAULT_EXPECTED_SHA256,
        help="Expected SHA-256 (empty string to skip check)",
    )
    parser.add_argument(
        "--output-name",
        default="apktool",
        help="Directory name under local/android/<case>/ (default: apktool)",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Delete existing non-empty output dir before decode (explicit only)",
    )
    parser.add_argument("--apktool", type=Path, default=None)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    started = utc_now()
    run_id = new_run_id()
    command_args = list(argv) if argv is not None else sys.argv[1:]
    try:
        apk = resolve_existing_file(args.apk)
        expected = args.expected_sha256.strip() or None
        digest = verify_sha256(apk, expected)
        _, size = sha256_file(apk)

        apktool = args.apktool or find_apktool()
        if apktool is None:
            raise DecodeError("apktool not found on PATH")
        version = apktool_version(apktool)

        local_root = android_local_root(args.case_id)
        output_dir = ensure_under_android_local(
            local_root / args.output_name, args.case_id
        )

        decode_meta = run_apktool_decode(
            apk_path=apk,
            output_dir=output_dir,
            apktool=apktool,
            force=args.force,
        )
        tree = summarise_tree(output_dir)
        ended = utc_now()

        raw_log = output_dir.parent / f"apktool-decode-{run_id}.log"
        raw_log = ensure_under_android_local(raw_log, args.case_id)
        raw_log.write_text(
            (decode_meta.get("stdout") or "")
            + "\n--- stderr ---\n"
            + (decode_meta.get("stderr") or ""),
            encoding="utf-8",
        )

        summary_path = write_case_summary(
            case_id=args.case_id,
            run_id=run_id,
            digest=digest,
            size_bytes=size,
            apktool_ver=version,
            decode_meta=decode_meta,
            tree=tree,
            output_dir=output_dir,
        )

        output_refs = {
            "decode_dir": {
                "path": sanitize_path_for_commit(output_dir),
            },
            "apktool_log": {
                "path": sanitize_path_for_commit(raw_log),
                "sha256": sha256_file(raw_log)[0],
            },
            "case_summary": {
                "path": sanitize_path_for_commit(summary_path),
                "sha256": sha256_file(summary_path)[0],
            },
        }
        record = build_execution_record(
            run_id=run_id,
            tool_name="apktool_decode",
            tool_version=version,
            command_args=command_args,
            input_sha256=digest,
            started_at=started,
            ended_at=ended,
            exit_status=0,
            output_refs=output_refs,
        )
        record_path = ensure_under_android_local(
            local_root / "raw" / run_id / "execution_record.json", args.case_id
        )
        write_execution_record(record_path, record)

        print(
            json.dumps(
                {
                    "run_id": run_id,
                    "sha256": digest,
                    "apktool_version": version,
                    "output_dir": sanitize_path_for_commit(output_dir),
                    "tree": tree,
                    "case_summary": sanitize_path_for_commit(summary_path),
                },
                indent=2,
                sort_keys=True,
            )
        )
        return 0
    except DecodeError as exc:
        print(f"error: {exc}", file=sys.stderr)
        msg = str(exc).lower()
        if (
            "sha-256" in msg
            or "not found" in msg
            or "already exists" in msg
            or "mismatch" in msg
        ):
            return 2
        return 3
    except (FileNotFoundError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
