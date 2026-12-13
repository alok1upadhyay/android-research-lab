"""M1.5-R1 adversarial audit correction regression tests (synthetic only)."""

from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest
from jsonschema.exceptions import ValidationError

from srew.redaction import (
    find_unredacted_secrets,
    looks_redacted,
    redact_preview,
)
from srew.schema_lib import load_schema, validate_document
from srew.validate_rules import (
    ValidationFailed,
    validate_case_document,
    validate_claim_confirmation,
    validate_external_identifier,
)

FIXTURES = Path(__file__).resolve().parent / "fixtures"
EVIDENCE_A = "a" * 64


def _load_synthetic() -> dict:
    return json.loads(
        (FIXTURES / "synthetic_disclosure_case.json").read_text(encoding="utf-8")
    )


def _minimal_case(**overrides) -> dict:
    base = {
        "schema_version": "1.1.0",
        "case_id": "case-min",
        "objective": "Minimal case for correction tests.",
        "state": "scoped",
        "authz_profile": "training_lab",
        "scope": {
            "schema_version": "1.0.0",
            "authorisation": "Owned training subject.",
            "in_scope": ["static hash"],
            "out_of_scope": ["network"],
            "lab_only": True,
            "capabilities": ["static.read", "static.hash", "env.record"],
        },
        "targets": [
            {
                "target_id": "t1",
                "description": "Training target",
                "target_type": "application",
            }
        ],
        "artifacts": [],
        "environments": [],
        "evidence": [
            {
                "schema_version": "1.0.0",
                "evidence_id": EVIDENCE_A,
                "sha256": EVIDENCE_A,
                "size_bytes": 1,
                "stored_path": f"local/evidence/sha256/{EVIDENCE_A}",
                "provenance": {
                    "source_path": "synthetic.bin",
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


def test_corroborated_does_not_bypass_confirmation_gate() -> None:
    claim = {
        "schema_version": "1.1.0",
        "claim_id": "C-CORR",
        "statement": "Corroborated hypothesis only.",
        "status": "corroborated",
        "confidence": "high",
        "evidence_ids": [EVIDENCE_A],
    }
    validate_claim_confirmation(claim)
    # Still not confirmed: missing human + M1.5 refs fail if status were confirmed.
    confirmed = dict(claim)
    confirmed["status"] = "confirmed"
    with pytest.raises((ValidationFailed, ValidationError)):
        validate_claim_confirmation(confirmed)


def test_training_lab_rejects_disclosure_cases() -> None:
    case = _load_synthetic()
    case["authz_profile"] = "training_lab"
    with pytest.raises(ValidationFailed, match="training_lab"):
        validate_case_document(case)


def test_third_party_cvd_missing_boundaries_fails() -> None:
    case = _load_synthetic()
    case["authz_profile"] = "third_party_cvd"
    case["scope"]["out_of_scope"] = []
    with pytest.raises(ValidationFailed, match="out_of_scope"):
        validate_case_document(case)


def test_third_party_cvd_with_boundaries_passes() -> None:
    case = _load_synthetic()
    case["authz_profile"] = "third_party_cvd"
    case["scope"]["authorisation"] = (
        "Written third-party CVD authorisation reference SYN-AUTH-1."
    )
    case["scope"]["out_of_scope"] = ["Production customer data", "Active exploitation"]
    validate_case_document(case)


def test_redaction_patterns_synthetic() -> None:
    samples = {
        "pem": "-----BEGIN PRIVATE KEY-----",
        "akia": "AKIA" + "A" * 16,
        "api": "api_key=ABCDEFGHIJKLMNOPQRSTUVWXYZ012345",
        "bearer": "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.aaa",
        "ghp": "ghp_" + "a" * 36,
        "slack": "xoxb-123456789012-abcdefghij",
        "jwt": "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxIn0.signaturepart",
        "password": "password=secret",
        "secret_hex": "secret_hex=0123456789abcdef0123456789abcdef",
    }
    for name, text in samples.items():
        assert find_unredacted_secrets(text), f"expected hit for {name}"


def test_claim_notes_impact_prereq_redaction() -> None:
    case = _load_synthetic()
    case["claims"][0]["notes"] = "see ghp_" + "b" * 36
    with pytest.raises(ValidationFailed, match="unredacted"):
        validate_case_document(case)
    case = _load_synthetic()
    case["claims"][0]["impact"] = "Leaks api_key=ABCDEFGHIJKLMNOPQRSTUVWXYZ012345"
    with pytest.raises(ValidationFailed, match="unredacted"):
        validate_case_document(case)
    case = _load_synthetic()
    case["claims"][0]["prerequisites"] = "Need password=hunter2x"
    with pytest.raises(ValidationFailed, match="unredacted"):
        validate_case_document(case)


def test_weak_redaction_markers_rejected() -> None:
    assert not looks_redacted("...")
    assert not looks_redacted("…")
    assert not looks_redacted("abcd…")
    assert looks_redacted("REDACTED")
    assert looks_redacted("[REDACTED]")
    assert looks_redacted(redact_preview("synthetic-value"))


def test_pending_external_id_error_does_not_echo_value() -> None:
    with pytest.raises(ValidationFailed) as excinfo:
        validate_external_identifier(
            {
                "schema_version": "1.0.0",
                "external_identifier_id": "EXT-1",
                "system": "cve",
                "assignment_status": "pending",
                "value": "CVE-2026-99999",
            }
        )
    assert "CVE-2026-99999" not in str(excinfo.value)


def test_assigned_external_id_requires_attribution() -> None:
    with pytest.raises(ValidationFailed, match="assigned_by"):
        validate_external_identifier(
            {
                "schema_version": "1.0.0",
                "external_identifier_id": "EXT-1",
                "system": "cve",
                "assignment_status": "assigned",
                "value": "CVE-2024-0001",
            }
        )
    validate_external_identifier(
        {
            "schema_version": "1.0.0",
            "external_identifier_id": "EXT-1",
            "system": "cve",
            "assignment_status": "assigned",
            "value": "CVE-2024-0001",
            "assigned_by": "MITRE CVE Program (synthetic attestation)",
            "assigned_at": "2026-12-13T12:00:00+00:00",
        }
    )


def test_pending_external_id_null_ok() -> None:
    validate_external_identifier(
        {
            "schema_version": "1.0.0",
            "external_identifier_id": "EXT-1",
            "system": "civn",
            "assignment_status": "pending",
            "value": None,
        }
    )


def test_duplicate_ids_rejected() -> None:
    case = _load_synthetic()
    case["claims"].append(copy.deepcopy(case["claims"][0]))
    with pytest.raises(ValidationFailed, match="duplicate claim_id"):
        validate_case_document(case)


def test_invalid_finding_reference_rejected() -> None:
    case = _load_synthetic()
    case["findings"] = [
        {"finding_id": "F-BAD", "claim_id": "MISSING", "summary": "x"}
    ]
    with pytest.raises(ValidationFailed, match="finding"):
        validate_case_document(case)


def test_invalid_disclosure_event_evidence_rejected() -> None:
    case = _load_synthetic()
    case["disclosure_cases"][0]["events"][0]["evidence_ids"] = ["deadbeef"]
    with pytest.raises(ValidationFailed, match="evidence_id"):
        validate_case_document(case)


def test_disclosure_state_requires_matching_event() -> None:
    case = _load_synthetic()
    case["disclosure_cases"][0]["state"] = "published"
    with pytest.raises(ValidationFailed, match="published"):
        validate_case_document(case)


def test_cvss_contradiction_fixture_documents_limitation() -> None:
    path = FIXTURES / "cvss_contradiction_accepted.json"
    doc = json.loads(path.read_text(encoding="utf-8"))
    validate_document("severity_assessment", doc)
    schema = load_schema("severity_assessment")
    assert "does NOT verify" in schema["description"]


def test_migration_policy_document_exists() -> None:
    root = Path(__file__).resolve().parents[1]
    text = (root / "docs/adr/ADR-0009-schema-migration-policy.md").read_text(
        encoding="utf-8"
    )
    assert "1.0.0" in text and "1.1.0" in text
    assert "not" in text.lower() and "dual-read" in text.lower()


def test_claim_status_semantics_document_exists() -> None:
    root = Path(__file__).resolve().parents[1]
    text = (root / "docs/adr/ADR-0008-claim-status-semantics.md").read_text(
        encoding="utf-8"
    )
    assert "corroborated" in text
    assert "confirmed" in text


def test_synthetic_disclosure_fixture_still_valid() -> None:
    validate_case_document(_load_synthetic())


def test_owned_assessment_disclosure_ok() -> None:
    case = _minimal_case(
        authz_profile="owned_assessment",
        affected_products=[
            {
                "schema_version": "1.0.0",
                "affected_product_id": "AP-1",
                "vendor": "Example",
                "product": "Demo",
                "platform": "mobile",
                "version": "1.0.0",
            }
        ],
        reproduction_packages=[
            {
                "schema_version": "1.0.0",
                "reproduction_package_id": "RP-1",
                "steps": ["step"],
                "environment_summary": "lab",
                "expected_result": "ok",
                "actual_result": "issue",
                "evidence_ids": [EVIDENCE_A],
            }
        ],
        severity_assessments=[
            {
                "schema_version": "1.0.0",
                "severity_assessment_id": "SA-1",
                "method": "qualitative",
                "severity_label": "low",
                "analyst_rationale": "synthetic",
            }
        ],
        claims=[
            {
                "schema_version": "1.1.0",
                "claim_id": "C-1",
                "statement": "Synthetic confirmed claim.",
                "status": "confirmed",
                "confidence": "low",
                "evidence_ids": [EVIDENCE_A],
                "impact": "low illustrative",
                "prerequisites": "lab",
                "affected_product_id": "AP-1",
                "reproduction_package_id": "RP-1",
                "severity_assessment_id": "SA-1",
                "confirmed_by": "human",
            }
        ],
        disclosure_cases=[
            {
                "schema_version": "1.0.0",
                "disclosure_case_id": "DC-1",
                "state": "discovered",
                "claim_ids": ["C-1"],
                "contacts": [],
                "events": [
                    {
                        "event_id": "E1",
                        "event_type": "discovered",
                        "occurred_at": "2026-12-13T00:00:00+00:00",
                        "summary": "opened",
                    }
                ],
                "external_identifiers": [],
            }
        ],
    )
    validate_case_document(case)
