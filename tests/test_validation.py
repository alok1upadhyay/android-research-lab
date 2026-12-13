"""Scope, claim, case, schema version, neutrality, and M1.5 disclosure tests."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from jsonschema.exceptions import ValidationError

from srew.redaction import redact_preview, looks_redacted
from srew.schema_lib import (
    assert_core_schemas_neutral,
    load_schema,
    validate_document,
)
from srew.validate_rules import (
    ValidationFailed,
    validate_case_document,
    validate_claim_confirmation,
    validate_disclosure_case,
    validate_external_identifier,
    validate_scope_document,
    validate_secret_candidate,
)

FIXTURES = Path(__file__).resolve().parent / "fixtures"
EVIDENCE_A = "a" * 64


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
        "schema_version": "1.1.0",
        "claim_id": "C-1",
        "statement": "Example hypothesis only.",
        "status": "human_hypothesis",
        "confidence": "low",
        "evidence_ids": [],
    }
    base.update(overrides)
    return base


def _valid_product(**overrides):
    base = {
        "schema_version": "1.0.0",
        "affected_product_id": "AP-1",
        "vendor": "Example",
        "product": "Demo",
        "platform": "mobile",
        "version": "1.0.0",
    }
    base.update(overrides)
    return base


def _valid_repro(**overrides):
    base = {
        "schema_version": "1.0.0",
        "reproduction_package_id": "RP-1",
        "steps": ["Step one"],
        "environment_summary": "Lab only",
        "expected_result": "No issue",
        "actual_result": "Issue observed",
        "evidence_ids": [EVIDENCE_A],
    }
    base.update(overrides)
    return base


def _valid_severity(**overrides):
    base = {
        "schema_version": "1.0.0",
        "severity_assessment_id": "SA-1",
        "method": "cvss_v3_1",
        "cvss_vector": "CVSS:3.1/AV:L/AC:L/PR:N/UI:N/S:U/C:L/I:N/A:N",
        "analyst_rationale": "Local illustrative impact.",
    }
    base.update(overrides)
    return base


def _confirmed_claim(**overrides):
    base = _valid_claim(
        status="confirmed",
        confidence="medium",
        evidence_ids=[EVIDENCE_A],
        confirmed_by="human",
        impact="Illustrative impact text.",
        prerequisites="Lab-only owned artifact.",
        affected_product_id="AP-1",
        reproduction_package_id="RP-1",
        severity_assessment_id="SA-1",
    )
    base.update(overrides)
    return base


def _valid_case(**overrides):
    base = {
        "schema_version": "1.1.0",
        "case_id": "001-owned-android-inventory",
        "objective": "Inventory an owned training artifact via hashing.",
        "state": "scoped",
        "authz_profile": "training_lab",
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
                "sha256": EVIDENCE_A,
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
                "evidence_id": EVIDENCE_A,
                "sha256": EVIDENCE_A,
                "size_bytes": 1,
                "stored_path": f"local/evidence/sha256/{EVIDENCE_A}",
                "provenance": {
                    "source_path": "/tmp/example.bin",
                    "method": "copy_from_source",
                    "recorded_at": "2026-12-13T00:00:00+00:00",
                },
            }
        ],
        "observations": [],
        "claims": [],
        "affected_products": [],
        "reproduction_packages": [],
        "severity_assessments": [],
        "secret_candidates": [],
        "disclosure_cases": [],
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
    claim = _confirmed_claim(evidence_ids=[])
    with pytest.raises((ValidationError, ValidationFailed)):
        validate_claim_confirmation(claim)


def test_confirmed_claim_without_human_fails() -> None:
    claim = _confirmed_claim()
    claim.pop("confirmed_by")
    with pytest.raises((ValidationError, ValidationFailed)):
        validate_claim_confirmation(claim)


def test_confirmed_claim_without_m15_product_ref_fails() -> None:
    claim = _confirmed_claim()
    claim.pop("affected_product_id")
    with pytest.raises((ValidationError, ValidationFailed), match="affected_product"):
        validate_claim_confirmation(claim)


def test_confirmed_claim_without_m15_repro_ref_fails() -> None:
    claim = _confirmed_claim()
    claim.pop("reproduction_package_id")
    with pytest.raises(
        (ValidationError, ValidationFailed), match="reproduction_package"
    ):
        validate_claim_confirmation(claim)


def test_confirmed_claim_without_m15_severity_ref_fails() -> None:
    claim = _confirmed_claim()
    claim.pop("severity_assessment_id")
    with pytest.raises(
        (ValidationError, ValidationFailed), match="severity_assessment"
    ):
        validate_claim_confirmation(claim)


def test_valid_confirmed_claim_passes() -> None:
    validate_claim_confirmation(_confirmed_claim())


def test_case_confirmed_with_missing_evidence_ref_fails() -> None:
    case = _valid_case(
        affected_products=[_valid_product()],
        reproduction_packages=[_valid_repro()],
        severity_assessments=[_valid_severity()],
        claims=[_confirmed_claim(evidence_ids=["b" * 64])],
    )
    with pytest.raises(ValidationFailed, match="missing evidence_id"):
        validate_case_document(case)


def test_case_confirmed_with_unresolved_product_ref_fails() -> None:
    case = _valid_case(
        affected_products=[],
        reproduction_packages=[_valid_repro()],
        severity_assessments=[_valid_severity()],
        claims=[_confirmed_claim()],
    )
    with pytest.raises(ValidationFailed, match="affected_product_id"):
        validate_case_document(case)


def test_valid_case_passes() -> None:
    validate_case_document(_valid_case())


def test_valid_case_with_confirmed_claim_and_m15_refs_passes() -> None:
    case = _valid_case(
        affected_products=[_valid_product()],
        reproduction_packages=[_valid_repro()],
        severity_assessments=[_valid_severity()],
        claims=[_confirmed_claim()],
    )
    validate_case_document(case)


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
    claim = _valid_claim(
        status="rejected", confidence="high", evidence_ids=[EVIDENCE_A]
    )
    validate_claim_confirmation(claim)


def test_all_schema_files_load() -> None:
    expected = {
        "scope": "1.0.0",
        "artifact": "1.0.0",
        "environment": "1.0.0",
        "evidence": "1.0.0",
        "observation": "1.0.0",
        "claim": "1.1.0",
        "case": "1.1.0",
        "authz_profile": None,
        "affected_product": "1.0.0",
        "reproduction_package": "1.0.0",
        "severity_assessment": "1.0.0",
        "disclosure_case": "1.0.0",
        "external_identifier": "1.0.0",
        "secret_candidate": "1.0.0",
    }
    for name, version in expected.items():
        schema = load_schema(name)
        if version is None:
            # AuthzProfile is a string enum schema without schema_version property.
            assert schema["title"] == "AuthzProfile"
            continue
        assert schema["properties"]["schema_version"]["const"] == version


def test_secret_candidate_cannot_carry_claim_status() -> None:
    candidate = {
        "schema_version": "1.0.0",
        "secret_candidate_id": "SC-1",
        "candidate_type": "api_key_like",
        "ladder_stage": "typed",
        "confidence": "low",
        "redacted_preview": "akia…REDACTED",
        "evidence_ids": [EVIDENCE_A],
        "status": "confirmed",
    }
    with pytest.raises((ValidationError, ValidationFailed)):
        validate_secret_candidate(candidate)


def test_secret_candidate_rejects_confirmed_ladder_stage() -> None:
    candidate = {
        "schema_version": "1.0.0",
        "secret_candidate_id": "SC-1",
        "candidate_type": "api_key_like",
        "ladder_stage": "confirmed",
        "confidence": "low",
        "redacted_preview": "akia…REDACTED",
        "evidence_ids": [EVIDENCE_A],
    }
    with pytest.raises((ValidationError, ValidationFailed)):
        validate_secret_candidate(candidate)


def test_external_identifier_pending_without_value() -> None:
    ident = {
        "schema_version": "1.0.0",
        "external_identifier_id": "EXT-1",
        "system": "cve",
        "assignment_status": "pending",
        "value": None,
    }
    validate_external_identifier(ident)


def test_external_identifier_pending_with_fabricated_value_fails() -> None:
    ident = {
        "schema_version": "1.0.0",
        "external_identifier_id": "EXT-1",
        "system": "cve",
        "assignment_status": "pending",
        "value": "CVE-2026-99999",
    }
    with pytest.raises((ValidationError, ValidationFailed)):
        validate_external_identifier(ident)


def test_redaction_helper_and_observation_gate() -> None:
    assert looks_redacted(redact_preview("super-secret-value-12345"))
    assert not looks_redacted("...")
    case = _valid_case(
        observations=[
            {
                "schema_version": "1.0.0",
                "observation_id": "OBS-bad",
                "statement": "Found api_key=ABCDEFGHIJKLMNOPQRSTUVWXYZ012345",
                "observer": "human",
                "evidence_ids": [EVIDENCE_A],
            }
        ]
    )
    with pytest.raises(ValidationFailed, match="unredacted"):
        validate_case_document(case)


def test_secret_candidate_requires_redaction_marker() -> None:
    candidate = {
        "schema_version": "1.0.0",
        "secret_candidate_id": "SC-1",
        "candidate_type": "password_assignment",
        "ladder_stage": "typed",
        "confidence": "low",
        "redacted_preview": "password123",
        "evidence_ids": [EVIDENCE_A],
    }
    with pytest.raises(ValidationFailed):
        validate_secret_candidate(candidate)


def test_synthetic_disclosure_fixture_validates() -> None:
    path = FIXTURES / "synthetic_disclosure_case.json"
    document = json.loads(path.read_text(encoding="utf-8"))
    validate_case_document(document)
    disclosure = document["disclosure_cases"][0]
    validate_disclosure_case(
        disclosure, claim_ids={c["claim_id"] for c in document["claims"]}
    )
    assert disclosure["external_identifiers"][0]["assignment_status"] == "pending"
    assert disclosure["external_identifiers"][0]["value"] is None


def test_authz_profiles_enum() -> None:
    for profile in ("training_lab", "owned_assessment", "third_party_cvd"):
        validate_document("authz_profile", profile)
    with pytest.raises(ValidationError):
        validate_document("authz_profile", "unauthorized_scan")
