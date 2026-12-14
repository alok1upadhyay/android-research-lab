"""Provisional Android-adapter execution records (not a core ToolRun schema)."""

from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from srew_android.paths import sanitize_path_for_commit


def new_run_id() -> str:
    return f"run-{uuid.uuid4().hex[:12]}"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def build_execution_record(
    *,
    run_id: str,
    tool_name: str,
    tool_version: str | None,
    command_args: list[str],
    input_sha256: str | None,
    started_at: str,
    ended_at: str,
    exit_status: int,
    output_refs: dict[str, Any],
) -> dict[str, Any]:
    """Build a portable execution record; arguments are path-sanitised."""
    safe_args = [sanitize_path_for_commit(a) for a in command_args]
    return {
        "record_type": "android_adapter_execution",
        "schema_note": (
            "Provisional adapter-level record — not a frozen core ToolRun schema."
        ),
        "run_id": run_id,
        "tool_name": tool_name,
        "tool_version": tool_version,
        "command_args": safe_args,
        "input_artifact_sha256": input_sha256,
        "started_at": started_at,
        "ended_at": ended_at,
        "exit_status": exit_status,
        "output_refs": output_refs,
    }


def write_execution_record(path: Path, record: dict[str, Any]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(record, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return path
