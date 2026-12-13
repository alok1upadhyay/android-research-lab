"""Scope capability and claim confirmation rules beyond raw schema shape."""

from __future__ import annotations

from typing import Any

from srew.schema_lib import REQUIRED_M1_CAPABILITIES, validate_document


class ValidationFailed(Exception):
    """Raised when a workbench validation rule fails."""


def validate_scope_document(document: dict[str, Any]) -> None:
    validate_document("scope", document)
    caps = set(document.get("capabilities", []))
    missing = sorted(REQUIRED_M1_CAPABILITIES - caps)
    if missing:
        raise ValidationFailed(
            "Scope is missing required M1 capabilities (fail closed): "
            + ", ".join(missing)
        )


def validate_claim_confirmation(claim: dict[str, Any]) -> None:
    validate_document("claim", claim)
    if claim.get("status") != "confirmed":
        return
    evidence_ids = claim.get("evidence_ids") or []
    if not evidence_ids:
        raise ValidationFailed("confirmed claim requires at least one evidence_id")
    if claim.get("confirmed_by") != "human":
        raise ValidationFailed(
            "confirmed claim requires confirmed_by == 'human'"
        )
    if not str(claim.get("impact") or "").strip():
        raise ValidationFailed("confirmed claim requires non-empty impact")
    if not str(claim.get("prerequisites") or "").strip():
        raise ValidationFailed(
            "confirmed claim requires non-empty prerequisites"
        )


def validate_case_document(document: dict[str, Any]) -> None:
    validate_document("case", document)
    validate_scope_document(document["scope"])
    for claim in document.get("claims", []):
        validate_claim_confirmation(claim)
    # Evidence references on confirmed claims must exist in case.evidence ids
    evidence_index = {
        e.get("evidence_id") or e.get("sha256")
        for e in document.get("evidence", [])
    }
    for claim in document.get("claims", []):
        if claim.get("status") != "confirmed":
            continue
        for eid in claim.get("evidence_ids", []):
            if eid not in evidence_index:
                raise ValidationFailed(
                    f"confirmed claim {claim.get('claim_id')!r} "
                    f"references missing evidence_id {eid!r}"
                )
