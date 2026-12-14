"""M2.2 JADX decompile tests — mocks/fixtures only (no real APK)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from srew_android import jadx_decompile as mod


def test_missing_jadx(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    apk = tmp_path / "a.apk"
    apk.write_bytes(b"PK\x03\x04fake")
    monkeypatch.setattr(mod, "find_jadx", lambda: None)
    monkeypatch.setattr(mod, "resolve_existing_file", lambda p: Path(p))
    monkeypatch.setattr(mod, "verify_sha256", lambda path, expected: "a" * 64)
    monkeypatch.setattr(mod, "sha256_file", lambda path: ("a" * 64, 4))
    assert mod.main([str(apk), "--expected-sha256", ""]) == 2


def test_version_discovery(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    fake = tmp_path / "jadx"
    fake.write_text("x", encoding="utf-8")

    def fake_run(cmd: list[str], **_kwargs: Any) -> Any:
        class Proc:
            returncode = 0
            stdout = "jadx - dex to java decompiler, version: 1.5.7\n"
            stderr = ""

        return Proc()

    monkeypatch.setattr(mod.subprocess, "run", fake_run)
    assert mod.jadx_version(fake) == "1.5.7"


def test_hash_mismatch(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    apk = tmp_path / "a.apk"
    apk.write_bytes(b"hello")
    monkeypatch.setattr(mod, "sha256_file", lambda path: ("b" * 64, 5))
    with pytest.raises(mod.DecompileError, match="SHA-256 mismatch"):
        mod.verify_sha256(apk, "a" * 64)


def test_existing_output_refuses_overwrite(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    apk = tmp_path / "a.apk"
    apk.write_bytes(b"PK")
    out = tmp_path / "out"
    out.mkdir()
    (out / "stale.txt").write_text("x", encoding="utf-8")
    fake = tmp_path / "jadx"
    fake.write_text("#!/bin/sh\n", encoding="utf-8")
    fake.chmod(0o755)

    def boom(*_a: Any, **_k: Any) -> None:
        raise AssertionError("subprocess must not run")

    monkeypatch.setattr(mod.subprocess, "run", boom)
    with pytest.raises(mod.DecompileError, match="already exists"):
        mod.run_jadx_decompile(
            apk_path=apk, output_dir=out, jadx=fake, force=False
        )


def test_jadx_success(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    apk = tmp_path / "a.apk"
    apk.write_bytes(b"PK")
    out = tmp_path / "decoded"

    def fake_run(cmd: list[str], **_kwargs: Any) -> Any:
        sources = out / "sources" / "com" / "hearingcompanionlab" / "android"
        sources.mkdir(parents=True)
        (sources / "MainActivity.java").write_text(
            "package com.hearingcompanionlab.android;\nclass MainActivity {}\n",
            encoding="utf-8",
        )
        (out / "resources").mkdir()

        class Proc:
            returncode = 0
            stdout = "INFO - processing ...\n"
            stderr = ""

        return Proc()

    monkeypatch.setattr(mod.subprocess, "run", fake_run)
    fake = tmp_path / "jadx"
    fake.write_text("x", encoding="utf-8")
    result = mod.run_jadx_decompile(
        apk_path=apk, output_dir=out, jadx=fake, force=False
    )
    assert result["exit_status"] == 0
    assert result["java_file_count"] == 1
    tree = mod.summarise_tree(out)
    assert tree["has_main_activity"] is True


def test_nonzero_exit_with_sources_accepted(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """JADX often exits non-zero with library decompile errors but usable app sources."""
    apk = tmp_path / "a.apk"
    apk.write_bytes(b"PK")
    out = tmp_path / "decoded"

    def fake_run(cmd: list[str], **_kwargs: Any) -> Any:
        src = out / "sources" / "com" / "example"
        src.mkdir(parents=True)
        (src / "A.java").write_text("class A {}\n", encoding="utf-8")

        class Proc:
            returncode = 3
            stdout = ""
            stderr = "ERROR - finished with errors, count: 225\n"

        return Proc()

    monkeypatch.setattr(mod.subprocess, "run", fake_run)
    fake = tmp_path / "jadx"
    fake.write_text("x", encoding="utf-8")
    result = mod.run_jadx_decompile(apk_path=apk, output_dir=out, jadx=fake)
    assert result["exit_status"] == 3
    assert result["java_file_count"] == 1


def test_nonzero_exit_without_sources_fails(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    apk = tmp_path / "a.apk"
    apk.write_bytes(b"PK")
    out = tmp_path / "decoded"
    fake = tmp_path / "jadx"
    fake.write_text("x", encoding="utf-8")

    def fake_run(cmd: list[str], **_kwargs: Any) -> Any:
        class Proc:
            returncode = 1
            stdout = ""
            stderr = "ERROR - boom"

        return Proc()

    monkeypatch.setattr(mod.subprocess, "run", fake_run)
    with pytest.raises(mod.DecompileError, match="no Java sources"):
        mod.run_jadx_decompile(apk_path=apk, output_dir=out, jadx=fake)


def test_timeout(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    apk = tmp_path / "a.apk"
    apk.write_bytes(b"PK")
    out = tmp_path / "decoded"
    fake = tmp_path / "jadx"
    fake.write_text("x", encoding="utf-8")

    def fake_run(cmd: list[str], **_kwargs: Any) -> Any:
        raise mod.subprocess.TimeoutExpired(cmd=cmd, timeout=1)

    monkeypatch.setattr(mod.subprocess, "run", fake_run)
    with pytest.raises(mod.DecompileError, match="timed out"):
        mod.run_jadx_decompile(
            apk_path=apk, output_dir=out, jadx=fake, timeout=1
        )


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
    out = tmp_path / "jadx"
    out.mkdir()
    path = mod.write_case_summary(
        case_id="002-owned-android-static",
        run_id="run-test",
        digest="a" * 64,
        size_bytes=10,
        jadx_ver="1.5.7",
        decompile_meta={"exit_status": 3, "java_file_count": 100},
        tree={"has_sources": True, "java_file_count": 100},
        output_dir=out,
        metadata_dir=tmp_path / "metadata",
    )
    blob = path.read_text(encoding="utf-8")
    assert "/Users/" not in blob
    data = json.loads(blob)
    assert data["run_id"] == "run-test"
    assert data["tool"]["version"] == "1.5.7"
    assert data["tool"]["exit_status"] == 3


def test_execution_record_fields() -> None:
    from srew_android.execution_record import build_execution_record, utc_now

    rec = build_execution_record(
        run_id="run-x",
        tool_name="jadx_decompile",
        tool_version="1.5.7",
        command_args=["a.apk"],
        input_sha256="a" * 64,
        started_at=utc_now(),
        ended_at=utc_now(),
        exit_status=3,
        output_refs={},
    )
    assert rec["tool_name"] == "jadx_decompile"
    assert rec["exit_status"] == 3
    assert "not a frozen core" in rec["schema_note"].lower()
