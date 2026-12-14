"""M2.1 APKTool decode tests — mocks/fixtures only (no real APK)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from srew_android import apktool_decode as mod


def test_missing_apktool(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    apk = tmp_path / "a.apk"
    apk.write_bytes(b"PK\x03\x04fake")
    monkeypatch.setattr(mod, "find_apktool", lambda: None)
    monkeypatch.setattr(mod, "resolve_existing_file", lambda p: Path(p))
    monkeypatch.setattr(mod, "verify_sha256", lambda path, expected: "a" * 64)
    monkeypatch.setattr(mod, "sha256_file", lambda path: ("a" * 64, 4))
    assert mod.main([str(apk), "--expected-sha256", ""]) == 2


def test_hash_mismatch(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    apk = tmp_path / "a.apk"
    apk.write_bytes(b"hello")
    monkeypatch.setattr(mod, "sha256_file", lambda path: ("b" * 64, 5))
    with pytest.raises(mod.DecodeError, match="SHA-256 mismatch"):
        mod.verify_sha256(apk, "a" * 64)


def test_invalid_input_missing_file(tmp_path: Path) -> None:
    missing = tmp_path / "nope.apk"
    rc = mod.main([str(missing), "--expected-sha256", ""])
    assert rc == 2


def test_existing_output_refuses_overwrite(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    apk = tmp_path / "a.apk"
    apk.write_bytes(b"PK")
    out = tmp_path / "out"
    out.mkdir()
    (out / "stale.txt").write_text("x", encoding="utf-8")
    fake = tmp_path / "apktool"
    fake.write_text("#!/bin/sh\n", encoding="utf-8")
    fake.chmod(0o755)

    def boom(*_a: Any, **_k: Any) -> None:
        raise AssertionError("subprocess must not run")

    monkeypatch.setattr(mod.subprocess, "run", boom)
    with pytest.raises(mod.DecodeError, match="already exists"):
        mod.run_apktool_decode(
            apk_path=apk, output_dir=out, apktool=fake, force=False
        )


def test_apktool_success(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    apk = tmp_path / "a.apk"
    apk.write_bytes(b"PK")
    out = tmp_path / "decoded"

    def fake_run(cmd: list[str], **_kwargs: Any) -> Any:
        out.mkdir(parents=True)
        (out / "apktool.yml").write_text("version: test\n", encoding="utf-8")
        (out / "AndroidManifest.xml").write_text("<manifest/>", encoding="utf-8")
        (out / "smali").mkdir()

        class Proc:
            returncode = 0
            stdout = "I: Decoding...\n"
            stderr = ""

        return Proc()

    monkeypatch.setattr(mod.subprocess, "run", fake_run)
    fake = tmp_path / "apktool"
    fake.write_text("x", encoding="utf-8")
    result = mod.run_apktool_decode(
        apk_path=apk, output_dir=out, apktool=fake, force=False
    )
    assert result["exit_status"] == 0
    tree = mod.summarise_tree(out)
    assert tree["has_apktool_yml"] is True
    assert "smali" in tree["smali_directories"]


def test_apktool_nonzero_exit(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    apk = tmp_path / "a.apk"
    apk.write_bytes(b"PK")
    out = tmp_path / "decoded"
    fake = tmp_path / "apktool"
    fake.write_text("x", encoding="utf-8")

    def fake_run(cmd: list[str], **_kwargs: Any) -> Any:
        class Proc:
            returncode = 1
            stdout = ""
            stderr = "brut.androlib.AndrolibException: boom"

        return Proc()

    monkeypatch.setattr(mod.subprocess, "run", fake_run)
    with pytest.raises(mod.DecodeError, match="exited 1"):
        mod.run_apktool_decode(apk_path=apk, output_dir=out, apktool=fake)


def test_timeout(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    apk = tmp_path / "a.apk"
    apk.write_bytes(b"PK")
    out = tmp_path / "decoded"
    fake = tmp_path / "apktool"
    fake.write_text("x", encoding="utf-8")

    def fake_run(cmd: list[str], **_kwargs: Any) -> Any:
        raise mod.subprocess.TimeoutExpired(cmd=cmd, timeout=1)

    monkeypatch.setattr(mod.subprocess, "run", fake_run)
    with pytest.raises(mod.DecodeError, match="timed out"):
        mod.run_apktool_decode(apk_path=apk, output_dir=out, apktool=fake, timeout=1)


def test_path_containment(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from srew_android import paths as android_paths

    monkeypatch.setattr(android_paths, "repo_root", lambda: tmp_path)
    case = "002-owned-android-static"
    (tmp_path / "local" / "android" / case).mkdir(parents=True)
    with pytest.raises(ValueError, match="escapes approved root"):
        android_paths.ensure_under_android_local(
            tmp_path / "outside" / "evil", case
        )


def test_write_case_summary_sanitised(tmp_path: Path) -> None:
    out = tmp_path / "apktool"
    out.mkdir()
    path = mod.write_case_summary(
        case_id="002-owned-android-static",
        run_id="run-test",
        digest="a" * 64,
        size_bytes=10,
        apktool_ver="2.12.1",
        decode_meta={"exit_status": 0},
        tree={"has_android_manifest": True, "smali_directories": ["smali"]},
        output_dir=out,
        metadata_dir=tmp_path / "metadata",
    )
    blob = path.read_text(encoding="utf-8")
    assert "/Users/" not in blob
    data = json.loads(blob)
    assert data["run_id"] == "run-test"
    assert data["tool"]["version"] == "2.12.1"


def test_execution_record_fields() -> None:
    from srew_android.execution_record import build_execution_record, utc_now

    rec = build_execution_record(
        run_id="run-x",
        tool_name="apktool_decode",
        tool_version="2.12.1",
        command_args=["a.apk"],
        input_sha256="a" * 64,
        started_at=utc_now(),
        ended_at=utc_now(),
        exit_status=0,
        output_refs={},
    )
    assert rec["tool_name"] == "apktool_decode"
    assert "not a frozen core" in rec["schema_note"].lower()
