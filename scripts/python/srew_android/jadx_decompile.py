#!/usr/bin/env python3
"""jadx-decompile — read-only JADX decompilation into gitignored local/android/.

Exit codes:
  0 success (sources produced; tool may still report decompilation errors)
  2 usage / validation error
  3 tool / I/O failure
"""

from __future__ import annotations

import argparse
import json
import re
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


class DecompileError(Exception):
    """Raised for validation or JADX failures."""


def find_jadx() -> Path | None:
    on_path = shutil.which("jadx")
    return Path(on_path) if on_path else None


def jadx_version(jadx: Path | None) -> str | None:
    if jadx is None:
        return None
    try:
        proc = subprocess.run(
            [str(jadx), "--version"],
            check=False,
            capture_output=True,
            text=True,
            timeout=30,
        )
        blob = (proc.stdout or "") + "\n" + (proc.stderr or "")
        for line in blob.splitlines():
            line = line.strip()
            if not line or line.upper().startswith("WARN"):
                continue
            # Prefer "version: x.y.z" or a bare semver-looking line
            m = re.search(r"version:\s*([\d.]+)", line, re.I)
            if m:
                return m.group(1)
            if re.match(r"^\d+\.\d+", line):
                return line.split()[0]
        return None
    except (OSError, subprocess.TimeoutExpired):
        return None


def verify_sha256(apk_path: Path, expected: str | None) -> str:
    digest, _size = sha256_file(apk_path)
    if expected and digest.lower() != expected.lower():
        raise DecompileError(
            f"SHA-256 mismatch: expected {expected.lower()}, got {digest}"
        )
    return digest


def _count_java(sources_dir: Path) -> int:
    if not sources_dir.is_dir():
        return 0
    return sum(1 for _ in sources_dir.rglob("*.java"))


def run_jadx_decompile(
    *,
    apk_path: Path,
    output_dir: Path,
    jadx: Path,
    force: bool = False,
    timeout: int = 600,
    show_bad_code: bool = True,
) -> dict[str, Any]:
    if output_dir.exists() and any(output_dir.iterdir()) and not force:
        raise DecompileError(
            f"Output directory already exists and is not empty: {output_dir}. "
            "Refuse silent overwrite (pass force=True only for explicit rebuild)."
        )
    if force and output_dir.exists():
        # macOS can raise ENOTEMPTY on busy trees; retry then fall back to rm -rf.
        last_err: OSError | None = None
        for _ in range(3):
            try:
                shutil.rmtree(output_dir)
                last_err = None
                break
            except OSError as exc:
                last_err = exc
        if last_err is not None and output_dir.exists():
            proc = subprocess.run(
                ["rm", "-rf", str(output_dir)],
                check=False,
                capture_output=True,
                text=True,
                timeout=120,
            )
            if proc.returncode != 0 or output_dir.exists():
                raise DecompileError(
                    f"failed to clear output directory {output_dir}: "
                    f"{(proc.stderr or str(last_err)).strip()[:300]}"
                )

    cmd = [str(jadx), "-d", str(output_dir)]
    if show_bad_code:
        cmd.append("--show-bad-code")
    cmd.append(str(apk_path))

    try:
        proc = subprocess.run(
            cmd,
            check=False,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired as exc:
        raise DecompileError(f"jadx timed out after {timeout}s") from exc
    except OSError as exc:
        raise DecompileError(f"failed to execute jadx: {exc}") from exc

    java_count = _count_java(output_dir / "sources")
    result: dict[str, Any] = {
        "command": [sanitize_path_for_commit(c) for c in cmd],
        "exit_status": proc.returncode,
        "stdout": proc.stdout or "",
        "stderr": proc.stderr or "",
        "output_dir": sanitize_path_for_commit(output_dir),
        "java_file_count": java_count,
    }

    # JADX commonly exits non-zero when some library methods fail to decompile
    # but still writes usable application sources. Accept output when sources exist.
    if java_count == 0:
        raise DecompileError(
            f"jadx exited {proc.returncode} with no Java sources: "
            f"{(proc.stderr or proc.stdout or '').strip()[:500]}"
        )
    return result


def summarise_tree(output_dir: Path) -> dict[str, Any]:
    sources = output_dir / "sources"
    resources = output_dir / "resources"
    app_pkg = sources / "com" / "hearingcompanionlab"
    return {
        "has_sources": sources.is_dir(),
        "has_resources": resources.is_dir(),
        "java_file_count": _count_java(sources),
        "has_app_package": app_pkg.is_dir(),
        "has_main_activity": (
            sources
            / "com"
            / "hearingcompanionlab"
            / "android"
            / "MainActivity.java"
        ).is_file(),
    }


def write_case_summary(
    *,
    case_id: str,
    run_id: str,
    digest: str,
    size_bytes: int,
    jadx_ver: str | None,
    decompile_meta: dict[str, Any],
    tree: dict[str, Any],
    output_dir: Path,
    metadata_dir: Path | None = None,
) -> Path:
    summary = {
        "decompile_version": "1.0.0",
        "run_id": run_id,
        "tool": {
            "name": "jadx",
            "version": jadx_ver,
            "exit_status": decompile_meta["exit_status"],
            "note": (
                "Non-zero exit with Java sources present usually means partial "
                "decompilation errors (often libraries), not total failure."
            ),
        },
        "artifact": {
            "sha256": digest,
            "size_bytes": size_bytes,
        },
        "output": {
            "path": sanitize_path_for_commit(output_dir),
            "tree": tree,
            "java_file_count": decompile_meta.get("java_file_count"),
        },
        "notes": [
            "Decompilation is read-only relative to the input APK.",
            "Raw JADX tree is gitignored under local/android/.",
            "Reconstructed Java is approximate; verify critical paths in Smali.",
        ],
    }
    meta_dir = metadata_dir or (
        Path(__file__).resolve().parents[3] / "cases" / case_id / "metadata"
    )
    meta_dir.mkdir(parents=True, exist_ok=True)
    path = meta_dir / "jadx-decompile.json"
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
        description="Decompile an APK with JADX into local/android/<case>/jadx/"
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
        default="jadx",
        help="Directory name under local/android/<case>/ (default: jadx)",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Delete existing non-empty output dir before decompile (explicit only)",
    )
    parser.add_argument("--jadx", type=Path, default=None)
    parser.add_argument(
        "--timeout",
        type=int,
        default=600,
        help="Subprocess timeout in seconds (default: 600)",
    )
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

        jadx = args.jadx or find_jadx()
        if jadx is None:
            raise DecompileError("jadx not found on PATH")
        version = jadx_version(jadx)

        local_root = android_local_root(args.case_id)
        output_dir = ensure_under_android_local(
            local_root / args.output_name, args.case_id
        )

        decompile_meta = run_jadx_decompile(
            apk_path=apk,
            output_dir=output_dir,
            jadx=jadx,
            force=args.force,
            timeout=args.timeout,
        )
        tree = summarise_tree(output_dir)
        ended = utc_now()

        raw_log = output_dir.parent / f"jadx-decompile-{run_id}.log"
        raw_log = ensure_under_android_local(raw_log, args.case_id)
        raw_log.write_text(
            (decompile_meta.get("stdout") or "")
            + "\n--- stderr ---\n"
            + (decompile_meta.get("stderr") or ""),
            encoding="utf-8",
        )

        summary_path = write_case_summary(
            case_id=args.case_id,
            run_id=run_id,
            digest=digest,
            size_bytes=size,
            jadx_ver=version,
            decompile_meta=decompile_meta,
            tree=tree,
            output_dir=output_dir,
        )

        output_refs = {
            "decompile_dir": {
                "path": sanitize_path_for_commit(output_dir),
            },
            "jadx_log": {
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
            tool_name="jadx_decompile",
            tool_version=version,
            command_args=command_args,
            input_sha256=digest,
            started_at=started,
            ended_at=ended,
            exit_status=decompile_meta["exit_status"],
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
                    "jadx_version": version,
                    "tool_exit_status": decompile_meta["exit_status"],
                    "output_dir": sanitize_path_for_commit(output_dir),
                    "tree": tree,
                    "case_summary": sanitize_path_for_commit(summary_path),
                },
                indent=2,
                sort_keys=True,
            )
        )
        return 0
    except DecompileError as exc:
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
