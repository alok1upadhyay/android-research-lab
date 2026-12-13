"""Scope, claim, case, schema version, and neutrality tests."""

from __future__ import annotations

import pytest
from jsonschema.exceptions import ValidationError

from srew.schema_lib import (
    assert_core_schemas_neutral,
    load_schema,
    validate_document,
)
from srew.validate_rules import (
    ValidationFailed,
    validate_case_document,
    validate_claim_confirmation,
    validate_scope_document,
)


def _valid_scope(**overrides):
    base = {
        "schema_version": "1.0.0",
        "authorisation": "Owned training application under local lab control.",
        "in_scope": ["static hashing of owned debug artifact"],
        "out_of_scope": ["network testing", "production systems"],
        "lab_only": True,
        "capabilities": ["static.read", "static.hash", "env.record"],
    }
    base.update(overrides)
    return base


def _valid_claim(**overrides):
    base = {
        "schema_version": "1.0.0",
        "claim_id": "C-1",
        "statement": "Example hypothesis only.",
        "status": "human_hypothesis",
        "confidence": "low",
        "evidence_ids": [],
    }
    base.update(overrides)
    return base


def _valid_case(**overrides):
    evidence_id = "a" * 64
    base = {
        "schema_version": "1.0.0",
        "case_id": "001-owned-android-inventory",
        "objective": "Inventory an owned training artifact via hashing.",
        "state": "scoped",
        "scope": _valid_scope(),
        "targets": [
            {
                "target_id": "owned-training-app",
                "description": "Independently owned training application.",
                "target_type": "mobile_application",
            }
        ],
        "artifacts": [
            {
                "schema_version": "1.0.0",
                "artifact_id": "art-1",
                "media_type": "application/octet-stream",
                "sha256": evidence_id,
                "size_bytes": 1,
                "source_path": "/tmp/example.bin",
            }
        ],
        "environments": [
            {
                "schema_version": "1.0.0",
                "recorded_at": "2026-12-13T00:00:00+00:00",
                "os": "Darwin",
                "os_version": "25.5.0",
                "architecture": "arm64",
                "python_version": "3.15.3",
                "tools": {"jadx": "1.5.7", "missing_tool": None},
            }
        ],
        "evidence": [
            {
                "schema_version": "1.0.0",
                "evidence_id": evidence_id,
                "sha256": evidence_id,
                "size_bytes": 1,
                "stored_path": f"local/evidence/sha256/{evidence_id}",
                "provenance": {
                    "source_path": "/tmp/example.bin",
                    "method": "copy_from_source",
                    "recorded_at": "2026-12-13T00:00:00+00:00",
                },
            }
        ],
        "observations": [],
        "claims": [],
        "findings": [],
    }
    base.update(overrides)
    return base


def test_scope_missing_static_hash_fails() -> None:
    scope = _valid_scope(capabilities=["static.read", "env.record"])
    with pytest.raises(ValidationFailed, match="static.hash"):
        validate_scope_document(scope)


def test_scope_with_required_capabilities_succeeds() -> None:
    validate_scope_document(_valid_scope())


def test_confirmed_claim_without_evidence_fails() -> None:
    claim = _valid_claim(
        status="confirmed",
        evidence_ids=[],
        confirmed_by="human",
        impact="demo",
        prerequisites="lab",
    )
    with pytest.raises((ValidationError, ValidationFailed)):
        validate_claim_confirmation(claim)


def test_confirmed_claim_without_human_fails() -> None:
    claim = _valid_claim(
        status="confirmed",
        evidence_ids=["a" * 64],
        impact="demo",
        prerequisites="lab",
    )
    # missing confirmed_by
    with pytest.raises((ValidationError, ValidationFailed)):
        validate_claim_confirmation(claim)


def test_valid_confirmed_claim_passes() -> None:
    claim = _valid_claim(
        status="confirmed",
        confidence="medium",
        evidence_ids=["a" * 64],
        confirmed_by="human",
        impact="Illustrative impact text.",
        prerequisites="Lab-only owned artifact.",
    )
    validate_claim_confirmation(claim)


def test_case_confirmed_with_missing_evidence_ref_fails() -> None:
    case = _valid_case(
        claims=[
            _valid_claim(
                status="confirmed",
                evidence_ids=["b" * 64],
                confirmed_by="human",
                impact="x",
                prerequisites="y",
            )
        ]
    )
    with pytest.raises(ValidationFailed, match="missing evidence_id"):
        validate_case_document(case)


def test_valid_case_passes() -> None:
    validate_case_document(_valid_case())


def test_schema_version_enforced() -> None:
    scope = _valid_scope(schema_version="9.9.9")
    with pytest.raises(ValidationError):
        validate_document("scope", scope)


def test_environment_allows_missing_tools() -> None:
    env = {
        "schema_version": "1.0.0",
        "recorded_at": "2026-12-13T00:00:00+00:00",
        "os": "Darwin",
        "os_version": "25.5.0",
        "architecture": "arm64",
        "python_version": "3.15.3",
        "tools": {"jadx": None, "frida": None, "ollama": None},
    }
    validate_document("environment", env)


def test_core_schemas_have_no_android_required_fields() -> None:
    violations = assert_core_schemas_neutral()
    assert violations == []


def test_confidence_independent_of_status() -> None:
    # High confidence rejected claim is valid.
    claim = _valid_claim(status="rejected", confidence="high", evidence_ids=["a" * 64])
    validate_claim_confirmation(claim)


def test_all_schema_files_load() -> None:
    for name in (
        "scope",
        "artifact",
        "environment",
        "evidence",
        "observation",
        "claim",
        "case",
    ):
        schema = load_schema(name)
        assert schema["properties"]["schema_version"]["const"] == "1.0.0"
