"""M2.0 APK inventory tests — synthetic ZIP fixtures only (no real APK)."""

from __future__ import annotations

import json
import zipfile
from pathlib import Path

import pytest

from srew.evidence_store import sha256_file
from srew_android.apk_inventory import (
    InventoryError,
    build_inventory,
    inspect_zip_structure,
    parse_aapt_badging,
    parse_apksigner_certs,
    write_outputs,
)
from srew_android.execution_record import build_execution_record, utc_now
from srew_android.paths import sanitize_path_for_commit


def _make_apk_like(
    path: Path,
    *,
    names: list[str] | None = None,
    with_manifest: bool = True,
) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    members = list(names or [])
    if with_manifest and "AndroidManifest.xml" not in members:
        members = ["AndroidManifest.xml", *members]
    with zipfile.ZipFile(path, "w") as zf:
        for name in members:
            data = b"synthetic-" + name.encode()
            if name.endswith(".dex"):
                data = b"dex\n035\0" + b"\0" * 20
            zf.writestr(name, data)
    return path


def test_valid_zip_inventory(tmp_path: Path) -> None:
    apk = _make_apk_like(
        tmp_path / "sample.apk",
        names=[
            "classes.dex",
            "classes2.dex",
            "res/values/strings.xml",
            "lib/arm64-v8a/libdemo.so",
            "assets/config.json",
        ],
    )
    structure = inspect_zip_structure(apk)
    assert structure["valid_zip"] is True
    assert structure["dex_count"] == 2
    assert structure["asset_entry_count"] == 1
    assert structure["resource_entry_count"] == 1
    assert structure["native_lib_count"] == 1
    assert "arm64-v8a" in structure["abi_directories"]
    assert structure["has_android_manifest"] is True


def test_invalid_zip_rejection(tmp_path: Path) -> None:
    bad = tmp_path / "not-an-apk.bin"
    bad.write_bytes(b"this is not a zip")
    with pytest.raises(InventoryError, match="Not a valid ZIP"):
        inspect_zip_structure(bad)


def test_dex_identification(tmp_path: Path) -> None:
    apk = _make_apk_like(
        tmp_path / "dex.apk",
        names=["classes.dex", "classes10.dex", "notdex.txt"],
    )
    structure = inspect_zip_structure(apk)
    names = [d["name"] for d in structure["dex_files"]]
    assert names == ["classes.dex", "classes10.dex"]


def test_lib_abi_classification(tmp_path: Path) -> None:
    apk = _make_apk_like(
        tmp_path / "libs.apk",
        names=["lib/armeabi-v7a/a.so", "lib/x86_64/b.so"],
    )
    structure = inspect_zip_structure(apk)
    assert structure["abi_directories"] == ["armeabi-v7a", "x86_64"]


def test_missing_manifest_handling(tmp_path: Path) -> None:
    apk = _make_apk_like(
        tmp_path / "nomanifest.apk",
        names=["classes.dex"],
        with_manifest=False,
    )
    assert inspect_zip_structure(apk)["has_android_manifest"] is False


def test_empty_assets_handling(tmp_path: Path) -> None:
    apk = _make_apk_like(tmp_path / "noassets.apk", names=["classes.dex"])
    assert inspect_zip_structure(apk)["asset_entry_count"] == 0


def test_stable_hashing(tmp_path: Path) -> None:
    apk = _make_apk_like(tmp_path / "hash.apk", names=["classes.dex"])
    d1, s1 = sha256_file(apk)
    d2, s2 = sha256_file(apk)
    assert d1 == d2 and s1 == s2 and len(d1) == 64


def test_missing_optional_tools(tmp_path: Path) -> None:
    apk = _make_apk_like(tmp_path / "tools.apk", names=["classes.dex"])
    inventory = build_inventory(apk, aapt=None, apksigner=None)
    assert inventory["package_metadata"]["available"] is False
    assert inventory["signing"]["available"] is False


def test_parse_aapt_and_apksigner_helpers() -> None:
    badging = """
package: name='com.example.app' versionCode='3' versionName='1.2.3'
sdkVersion:'26'
targetSdkVersion:'35'
application-label:'Example'
uses-permission: name='android.permission.INTERNET'
launchable-activity: name='com.example.app.MainActivity'  label='' icon=''
"""
    parsed = parse_aapt_badging(badging)
    assert parsed["package_name"] == "com.example.app"
    assert parsed["version_code"] == "3"
    assert parsed["min_sdk"] == "26"
    assert parsed["launchable_activity"] == "com.example.app.MainActivity"
    assert "android.permission.INTERNET" in parsed["permissions"]

    certs = parse_apksigner_certs(
        "Verifies\nSigner #1 certificate DN: C=US, O=Android, CN=Android Debug\n"
        "Signer #1 certificate SHA-256 digest: deadbeefcafebabe\n"
        "Signer #1 public key SHA-256 digest: should_not_win\n"
    )
    assert certs["verified"] is True
    assert certs["signer_cert_sha256"] == "deadbeefcafebabe"
    assert certs["signing_indicator"] == "android_debug_certificate_dn"


def test_output_path_containment(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from srew_android import paths as android_paths
    import srew_android.apk_inventory as mod

    monkeypatch.setattr(android_paths, "repo_root", lambda: tmp_path)
    monkeypatch.setattr(
        mod,
        "android_local_root",
        lambda case_id="002-owned-android-static": (
            tmp_path / "local" / "android" / case_id
        ),
    )
    monkeypatch.setattr(
        mod,
        "ensure_under_android_local",
        lambda path, case_id: path.resolve(),
    )

    apk = _make_apk_like(tmp_path / "out.apk", names=["classes.dex"])
    inventory = build_inventory(apk, aapt=None, apksigner=None)
    meta = tmp_path / "cases" / "002-owned-android-static" / "metadata"
    paths = write_outputs(
        inventory,
        case_id="002-owned-android-static",
        run_id="run-testfixture",
        command_args=["apk_inventory.py", str(apk)],
        started_at=utc_now(),
        ended_at=utc_now(),
        exit_status=0,
        metadata_dir=meta,
    )
    assert str(tmp_path / "local" / "android") in str(paths["inventory_json"])
    summary = json.loads(paths["case_summary"].read_text(encoding="utf-8"))
    blob = json.dumps(summary)
    assert "/Users/" not in blob
    assert "_raw" not in summary


def test_no_source_modification(tmp_path: Path) -> None:
    apk = _make_apk_like(tmp_path / "immutable.apk", names=["classes.dex"])
    before = apk.read_bytes()
    build_inventory(apk, aapt=None, apksigner=None)
    assert apk.read_bytes() == before


def test_sanitise_absolute_paths() -> None:
    raw = "/Users/thiink-alok/hearing-companion-lab/androidApp/build/app.apk"
    cleaned = sanitize_path_for_commit(raw)
    assert cleaned.startswith("$HEARING_COMPANION_LAB")
    assert "/Users/" not in cleaned


def test_execution_record_is_provisional() -> None:
    record = build_execution_record(
        run_id="run-x",
        tool_name="apk_inventory",
        tool_version="1.0.0",
        command_args=["--apk", "/tmp/x.apk"],
        input_sha256="a" * 64,
        started_at=utc_now(),
        ended_at=utc_now(),
        exit_status=0,
        output_refs={},
    )
    assert record["record_type"] == "android_adapter_execution"
    assert "not a frozen core" in record["schema_note"].lower()


def test_reproducible_json_structure(tmp_path: Path) -> None:
    apk = _make_apk_like(tmp_path / "stable.apk", names=["classes.dex", "res/a.xml"])
    a = build_inventory(apk, aapt=None, apksigner=None)
    b = build_inventory(apk, aapt=None, apksigner=None)
    assert a["structure"]["dex_count"] == b["structure"]["dex_count"]
    assert a["artifact"]["sha256"] == b["artifact"]["sha256"]
    assert set(a.keys()) == set(b.keys())


def test_malformed_archive_handling(tmp_path: Path) -> None:
    apk = tmp_path / "truncated.apk"
    apk.write_bytes(b"PK\x03\x04truncated")  # truncated ZIP local header
    with pytest.raises((InventoryError, zipfile.BadZipFile, Exception)):
        inspect_zip_structure(apk)
