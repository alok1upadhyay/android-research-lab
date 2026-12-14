#!/usr/bin/env python3
"""apk-inventory — structural inventory of an Android APK (ZIP) without extraction.

Exit codes:
  0 success
  2 usage / validation error
  3 tool / I/O failure
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile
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


class InventoryError(Exception):
    """Raised for invalid APK/ZIP inputs."""


def find_sdk_tool(name: str) -> Path | None:
    """Locate an Android SDK build-tools binary (highest version preferred)."""
    on_path = shutil.which(name)
    if on_path:
        return Path(on_path)
    sdk = os.environ.get("ANDROID_HOME") or os.environ.get("ANDROID_SDK_ROOT")
    if not sdk:
        home_sdk = Path.home() / "Library" / "Android" / "sdk"
        sdk = str(home_sdk) if home_sdk.is_dir() else None
    if not sdk:
        return None
    bt = Path(sdk) / "build-tools"
    if not bt.is_dir():
        return None
    versions = sorted(
        (p for p in bt.iterdir() if p.is_dir()),
        key=lambda p: p.name,
        reverse=True,
    )
    for version_dir in versions:
        candidate = version_dir / name
        if candidate.is_file() and os.access(candidate, os.X_OK):
            return candidate
    return None


def tool_version(path: Path | None, *, args: list[str]) -> str | None:
    if path is None:
        return None
    try:
        proc = subprocess.run(
            [str(path), *args],
            check=False,
            capture_output=True,
            text=True,
            timeout=30,
        )
        out = (proc.stdout or proc.stderr or "").strip().splitlines()
        return out[0] if out else None
    except (OSError, subprocess.TimeoutExpired):
        return None


def inspect_zip_structure(apk_path: Path) -> dict[str, Any]:
    """Inspect APK as ZIP without extracting members to disk."""
    if not zipfile.is_zipfile(apk_path):
        raise InventoryError(f"Not a valid ZIP/APK archive: {apk_path}")

    top_level: dict[str, int] = {}
    dex_files: list[dict[str, Any]] = []
    native_libs: list[dict[str, Any]] = []
    abi_dirs: set[str] = set()
    resource_entries = 0
    asset_entries = 0
    other_entries = 0
    has_manifest = False
    has_resources_arsc = False
    total_uncompressed = 0
    entry_count = 0

    try:
        with zipfile.ZipFile(apk_path, "r") as zf:
            # Test archive integrity (central directory / CRCs) without extractall.
            bad = zf.testzip()
            if bad is not None:
                raise InventoryError(f"Malformed ZIP member (CRC/header): {bad}")

            for info in zf.infolist():
                if info.is_dir():
                    continue
                entry_count += 1
                name = info.filename.replace("\\", "/")
                total_uncompressed += info.file_size
                top = name.split("/", 1)[0]
                top_level[top] = top_level.get(top, 0) + 1

                if name == "AndroidManifest.xml" or name.endswith(
                    "/AndroidManifest.xml"
                ):
                    has_manifest = True
                if name == "resources.arsc":
                    has_resources_arsc = True

                base = Path(name).name
                if re.fullmatch(r"classes(\d*)\.dex", base, flags=re.IGNORECASE):
                    dex_files.append(
                        {
                            "name": name,
                            "compressed_size": info.compress_size,
                            "uncompressed_size": info.file_size,
                        }
                    )
                elif name.startswith("lib/") or name.startswith("lib\\"):
                    parts = name.split("/")
                    abi = parts[1] if len(parts) > 2 else "unknown"
                    abi_dirs.add(abi)
                    native_libs.append(
                        {
                            "name": name,
                            "abi": abi,
                            "uncompressed_size": info.file_size,
                        }
                    )
                elif name.startswith("res/") or name.startswith("res\\"):
                    resource_entries += 1
                elif name.startswith("assets/") or name.startswith("assets\\"):
                    asset_entries += 1
                else:
                    other_entries += 1
    except zipfile.BadZipFile as exc:
        raise InventoryError(f"Malformed ZIP/APK archive: {exc}") from exc

    dex_files.sort(key=lambda d: d["name"])
    native_libs.sort(key=lambda d: d["name"])
    return {
        "valid_zip": True,
        "entry_count": entry_count,
        "total_uncompressed_bytes": total_uncompressed,
        "top_level": dict(sorted(top_level.items())),
        "dex_files": dex_files,
        "dex_count": len(dex_files),
        "resource_entry_count": resource_entries,
        "asset_entry_count": asset_entries,
        "native_libraries": native_libs,
        "native_lib_count": len(native_libs),
        "abi_directories": sorted(abi_dirs),
        "has_android_manifest": has_manifest,
        "has_resources_arsc": has_resources_arsc,
        "other_entry_count": other_entries,
    }


def parse_aapt_badging(text: str) -> dict[str, Any]:
    """Parse subset of `aapt dump badging` output."""
    result: dict[str, Any] = {
        "package_name": None,
        "version_name": None,
        "version_code": None,
        "min_sdk": None,
        "target_sdk": None,
        "application_label": None,
        "permissions": [],
        "launchable_activity": None,
        "raw_lines_kept": 0,
    }
    permissions: list[str] = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        result["raw_lines_kept"] += 1
        if line.startswith("package:"):
            m = re.search(r"name='([^']+)'", line)
            if m:
                result["package_name"] = m.group(1)
            m = re.search(r"versionCode='([^']+)'", line)
            if m:
                result["version_code"] = m.group(1)
            m = re.search(r"versionName='([^']+)'", line)
            if m:
                result["version_name"] = m.group(1)
        elif line.startswith("sdkVersion:"):
            result["min_sdk"] = line.split(":", 1)[1].strip().strip("'\"")
        elif line.startswith("targetSdkVersion:"):
            result["target_sdk"] = line.split(":", 1)[1].strip().strip("'\"")
        elif line.startswith("application-label:"):
            result["application_label"] = line.split(":", 1)[1].strip().strip("'\"")
        elif line.startswith("uses-permission:"):
            m = re.search(r"name='([^']+)'", line)
            if m:
                permissions.append(m.group(1))
        elif line.startswith("launchable-activity:"):
            m = re.search(r"name='([^']+)'", line)
            if m:
                result["launchable_activity"] = m.group(1)
    result["permissions"] = sorted(set(permissions))
    return result


def parse_aapt_xmltree_activities(text: str) -> list[dict[str, Any]]:
    """Best-effort activity name/exported extraction from `aapt dump xmltree`."""
    activities: list[dict[str, Any]] = []
    in_activity = False
    current: dict[str, Any] = {}
    for line in text.splitlines():
        if "E: activity " in line:
            if current.get("name"):
                activities.append(current)
            current = {"name": None, "exported": None}
            in_activity = True
            continue
        if not in_activity:
            continue
        if line.lstrip().startswith("E: ") and "E: activity " not in line:
            # Nested element or sibling — keep scanning attributes until next activity.
            if current.get("name") and not line.strip().startswith("A: "):
                # Leaving activity block on a new element at activity depth is hard to
                # detect reliably; continue collecting names only.
                pass
        if "android:name(" in line and "Raw:" in line:
            m = re.search(r'Raw: "([^"]+)"', line)
            if m and in_activity and current.get("name") is None:
                current["name"] = m.group(1)
        if "android:exported(" in line and in_activity:
            current["exported"] = "0xffffffff" in line or "0x1" in line
    if current.get("name"):
        activities.append(current)
    # De-duplicate by name preserving order
    seen: set[str] = set()
    unique: list[dict[str, Any]] = []
    for act in activities:
        name = act.get("name")
        if not name or name in seen:
            continue
        seen.add(name)
        unique.append(act)
    return unique


def run_aapt_badging(
    apk_path: Path, aapt: Path | None
) -> tuple[dict[str, Any], str | None, int | None]:
    if aapt is None:
        return (
            {
                "available": False,
                "error": "aapt not found on PATH or ANDROID_HOME/build-tools",
            },
            None,
            None,
        )
    proc = subprocess.run(
        [str(aapt), "dump", "badging", str(apk_path)],
        check=False,
        capture_output=True,
        text=True,
        timeout=120,
    )
    # aapt may write warnings to stderr and still produce useful stdout.
    combined = proc.stdout or ""
    parsed = parse_aapt_badging(combined)
    parsed["available"] = True
    parsed["exit_status"] = proc.returncode
    if proc.returncode != 0:
        parsed["notes"] = parsed.get("notes") or []
        if isinstance(parsed["notes"], list):
            parsed["notes"].append(
                "aapt dump badging exited non-zero; metadata may be incomplete "
                "(common with unresolved resource references such as icons)."
            )
        if not combined.strip():
            parsed["error"] = "aapt failed with empty stdout"

    # Fallback: xmltree for activities when launchable-activity is missing.
    if not parsed.get("launchable_activity"):
        tree = subprocess.run(
            [str(aapt), "dump", "xmltree", str(apk_path), "AndroidManifest.xml"],
            check=False,
            capture_output=True,
            text=True,
            timeout=120,
        )
        activities = parse_aapt_xmltree_activities(tree.stdout or "")
        parsed["activities_from_xmltree"] = activities
        for act in activities:
            name = act.get("name") or ""
            if name.endswith(".MainActivity") or name.endswith("MainActivity"):
                parsed["launchable_activity"] = name
                parsed["launchable_activity_source"] = "aapt_xmltree_fallback"
                break
    return parsed, combined, proc.returncode


def parse_apksigner_certs(text: str) -> dict[str, Any]:
    result: dict[str, Any] = {
        "verified": None,
        "signer_cert_sha256": None,
        "signer_dn": None,
        "schemes_mentioned": [],
        "notes": [],
    }
    lower = text.lower()
    if "verifies" in lower and "does not verify" not in lower:
        result["verified"] = True
    elif "does not verify" in lower or "exception" in lower:
        result["verified"] = False
    for line in text.splitlines():
        stripped = line.strip()
        # Prefer certificate digest over public-key digest lines.
        if re.search(r"certificate SHA-256 digest:", stripped, re.IGNORECASE):
            result["signer_cert_sha256"] = stripped.split(":", 1)[-1].strip().lower()
        if "certificate DN:" in stripped:
            result["signer_dn"] = stripped.split(":", 1)[-1].strip()
        if re.search(r"v[123] scheme", stripped, re.IGNORECASE):
            result["schemes_mentioned"].append(stripped)
    # Debug vs release: label limitation — DN containing Android Debug is a
    # strong indicator but not absolute proof of build type alone.
    dn = result.get("signer_dn") or ""
    if "Android Debug" in dn:
        result["signing_indicator"] = "android_debug_certificate_dn"
        result["notes"].append(
            "Signer DN matches Android Debug certificate pattern; "
            "this indicates a debug keystore, not proof of production release."
        )
    elif dn:
        result["signing_indicator"] = "non_debug_dn_or_other"
        result["notes"].append(
            "Signer DN does not match the common Android Debug pattern; "
            "do not infer release status from filename alone."
        )
    else:
        result["signing_indicator"] = "unknown"
    return result


def run_apksigner(
    apk_path: Path, apksigner: Path | None
) -> tuple[dict[str, Any], str | None, int | None]:
    if apksigner is None:
        return (
            {
                "available": False,
                "error": "apksigner not found on PATH or ANDROID_HOME/build-tools",
            },
            None,
            None,
        )
    proc = subprocess.run(
        [str(apksigner), "verify", "--print-certs", "--verbose", str(apk_path)],
        check=False,
        capture_output=True,
        text=True,
        timeout=120,
    )
    text = (proc.stdout or "") + (proc.stderr or "")
    parsed = parse_apksigner_certs(text)
    parsed["available"] = True
    parsed["exit_status"] = proc.returncode
    return parsed, text, proc.returncode


def build_inventory(
    apk_path: Path,
    *,
    aapt: Path | None = None,
    apksigner: Path | None = None,
) -> dict[str, Any]:
    digest, size = sha256_file(apk_path)
    structure = inspect_zip_structure(apk_path)
    aapt_meta, aapt_raw, aapt_rc = run_aapt_badging(apk_path, aapt)
    sign_meta, sign_raw, sign_rc = run_apksigner(apk_path, apksigner)
    return {
        "inventory_version": "1.0.0",
        "artifact": {
            "sha256": digest,
            "size_bytes": size,
            "source_path_sanitised": sanitize_path_for_commit(apk_path),
        },
        "structure": structure,
        "package_metadata": aapt_meta,
        "signing": sign_meta,
        "tooling": {
            "aapt_path": sanitize_path_for_commit(aapt) if aapt else None,
            "aapt_version": tool_version(aapt, args=["version"]),
            "aapt_exit_status": aapt_rc,
            "apksigner_path": sanitize_path_for_commit(apksigner) if apksigner else None,
            "apksigner_version": tool_version(apksigner, args=["--version"]),
            "apksigner_exit_status": sign_rc,
        },
        "_raw": {
            "aapt_badging": aapt_raw,
            "apksigner": sign_raw,
        },
    }


def write_outputs(
    inventory: dict[str, Any],
    *,
    case_id: str,
    run_id: str,
    command_args: list[str],
    started_at: str,
    ended_at: str,
    exit_status: int,
    metadata_dir: Path | None = None,
) -> dict[str, Path]:
    local_root = android_local_root(case_id)
    raw_dir = ensure_under_android_local(local_root / "raw" / run_id, case_id)
    raw_dir.mkdir(parents=True, exist_ok=True)

    aapt_raw = (inventory.get("_raw") or {}).get("aapt_badging")
    sign_raw = (inventory.get("_raw") or {}).get("apksigner")
    public = {k: v for k, v in inventory.items() if k != "_raw"}

    inventory_path = raw_dir / "inventory.json"
    inventory_path.write_text(
        json.dumps(public, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    paths: dict[str, Path] = {"inventory_json": inventory_path}

    if aapt_raw is not None:
        p = raw_dir / "aapt_badging.txt"
        p.write_text(aapt_raw, encoding="utf-8")
        paths["aapt_badging"] = p
    if sign_raw is not None:
        p = raw_dir / "apksigner_verify.txt"
        p.write_text(sign_raw, encoding="utf-8")
        paths["apksigner_verify"] = p

    output_refs: dict[str, Any] = {}
    for key, path in paths.items():
        digest, size = sha256_file(path)
        output_refs[key] = {
            "path": sanitize_path_for_commit(path),
            "sha256": digest,
            "size_bytes": size,
        }

    record = build_execution_record(
        run_id=run_id,
        tool_name="apk_inventory",
        tool_version=public.get("inventory_version"),
        command_args=command_args,
        input_sha256=(public.get("artifact") or {}).get("sha256"),
        started_at=started_at,
        ended_at=ended_at,
        exit_status=exit_status,
        output_refs=output_refs,
    )
    record_path = raw_dir / "execution_record.json"
    write_execution_record(record_path, record)
    paths["execution_record"] = record_path

    # Sanitised summary for case metadata (no raw dumps).
    summary = {
        "inventory_version": public["inventory_version"],
        "run_id": run_id,
        "artifact": public["artifact"],
        "structure": {
            "valid_zip": public["structure"]["valid_zip"],
            "entry_count": public["structure"]["entry_count"],
            "total_uncompressed_bytes": public["structure"][
                "total_uncompressed_bytes"
            ],
            "top_level": public["structure"]["top_level"],
            "dex_count": public["structure"]["dex_count"],
            "dex_names": [d["name"] for d in public["structure"]["dex_files"]],
            "resource_entry_count": public["structure"]["resource_entry_count"],
            "asset_entry_count": public["structure"]["asset_entry_count"],
            "native_lib_count": public["structure"]["native_lib_count"],
            "abi_directories": public["structure"]["abi_directories"],
            "has_android_manifest": public["structure"]["has_android_manifest"],
            "has_resources_arsc": public["structure"]["has_resources_arsc"],
        },
        "package_metadata": {
            k: v
            for k, v in public["package_metadata"].items()
            if k != "raw_lines_kept"
        },
        "signing": public["signing"],
        "tooling": public["tooling"],
        "local_raw_dir": sanitize_path_for_commit(raw_dir),
    }
    # Drop absolute tool paths from committed summary — keep versions only.
    summary["tooling"] = {
        "aapt_version": public["tooling"].get("aapt_version"),
        "aapt_exit_status": public["tooling"].get("aapt_exit_status"),
        "apksigner_version": public["tooling"].get("apksigner_version"),
        "apksigner_exit_status": public["tooling"].get("apksigner_exit_status"),
    }
    meta_dir = metadata_dir or (
        Path(__file__).resolve().parents[3] / "cases" / case_id / "metadata"
    )
    meta_dir.mkdir(parents=True, exist_ok=True)
    summary_path = meta_dir / "apk-inventory.json"
    summary_text = json.dumps(summary, indent=2, sort_keys=True) + "\n"
    for marker in (
        "/Users/thiink-alok/hearing-companion-lab",
        "/Users/thiink-alok/Projects/android-research-lab",
        str(Path.home()),
    ):
        if marker and marker in summary_text:
            if "hearing-companion-lab" in marker:
                summary_text = summary_text.replace(marker, "$HEARING_COMPANION_LAB")
            elif "android-research-lab" in marker:
                summary_text = summary_text.replace(marker, "$ANDROID_RESEARCH_LAB")
            else:
                summary_text = summary_text.replace(marker, "$HOME")
    summary_path.write_text(summary_text, encoding="utf-8")
    paths["case_summary"] = summary_path
    return paths


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Inventory an Android APK as ZIP + optional aapt/apksigner."
    )
    parser.add_argument("apk", help="Path to APK file")
    parser.add_argument(
        "--case-id",
        default=CASE_ID_DEFAULT,
        help=f"Case id for local/android/<case>/ (default: {CASE_ID_DEFAULT})",
    )
    parser.add_argument(
        "--aapt",
        type=Path,
        default=None,
        help="Override path to aapt",
    )
    parser.add_argument(
        "--apksigner",
        type=Path,
        default=None,
        help="Override path to apksigner",
    )
    parser.add_argument(
        "--json-stdout",
        action="store_true",
        help="Print sanitised inventory JSON to stdout",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    started = utc_now()
    run_id = new_run_id()
    command_args = list(argv) if argv is not None else sys.argv[1:]
    try:
        apk = resolve_existing_file(args.apk)
        aapt = args.aapt or find_sdk_tool("aapt")
        apksigner = args.apksigner or find_sdk_tool("apksigner")
        inventory = build_inventory(apk, aapt=aapt, apksigner=apksigner)
        ended = utc_now()
        paths = write_outputs(
            inventory,
            case_id=args.case_id,
            run_id=run_id,
            command_args=command_args,
            started_at=started,
            ended_at=ended,
            exit_status=0,
        )
        public = {k: v for k, v in inventory.items() if k != "_raw"}
        if args.json_stdout:
            print(json.dumps(public, indent=2, sort_keys=True))
        else:
            print(
                json.dumps(
                    {
                        "run_id": run_id,
                        "sha256": public["artifact"]["sha256"],
                        "outputs": {
                            k: sanitize_path_for_commit(v) for k, v in paths.items()
                        },
                    },
                    indent=2,
                    sort_keys=True,
                )
            )
        return 0
    except InventoryError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    except (FileNotFoundError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    except subprocess.TimeoutExpired as exc:
        print(f"error: tool timed out: {exc}", file=sys.stderr)
        return 3
    except OSError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
