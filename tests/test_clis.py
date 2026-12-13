"""CLI smoke tests for the four M1 utilities."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts" / "python"
PYTHON = Path(sys.executable)


def _run(script: str, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [str(PYTHON), str(SCRIPTS / script), *args],
        check=check,
        capture_output=True,
        text=True,
        cwd=str(ROOT),
    )


def test_hash_sample_cli(tmp_path: Path) -> None:
    sample = tmp_path / "x.bin"
    sample.write_bytes(b"cli-hash")
    proc = _run("hash_sample.py", str(sample))
    data = json.loads(proc.stdout)
    assert data["size_bytes"] == 8
    assert len(data["sha256"]) == 64


def test_record_env_cli() -> None:
    proc = _run("record_env.py")
    data = json.loads(proc.stdout)
    assert data["schema_version"] == "1.0.0"
    assert "tools" in data
    assert "jadx" in data["tools"]


def test_validate_scope_cli_fail_closed(tmp_path: Path) -> None:
    path = tmp_path / "scope.json"
    path.write_text(
        json.dumps(
            {
                "schema_version": "1.0.0",
                "authorisation": "test",
                "in_scope": ["x"],
                "out_of_scope": [],
                "lab_only": True,
                "capabilities": ["static.read"],
            }
        ),
        encoding="utf-8",
    )
    proc = _run("validate_scope.py", str(path), check=False)
    assert proc.returncode == 1
    assert "static.hash" in proc.stderr


def test_validate_case_cli_accepts_case_001() -> None:
    proc = _run(
        "validate_case.py",
        "cases/001-owned-android-inventory/metadata/case.json",
    )
    assert "OK" in proc.stdout
