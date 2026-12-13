"""Scope capability, claim confirmation, authz, and disclosure foundation rules."""

from __future__ import annotations

from collections import Counter
from typing import Any

from jsonschema.exceptions import ValidationError

from srew.redaction import (
    RedactionFailed,
    assert_text_redacted,
    validate_secret_candidate_redaction,
)
from srew.schema_lib import REQUIRED_M1_CAPABILITIES, validate_document

# DisclosureCase.state values that require a matching event_type in events[].
_STATE_REQUIRES_EVENT: dict[str, str] = {
    "discovered": "discovered",
    "triaged": "triaged",
    "validated": "validated",
    "vendor_notified": "vendor_notified",
    "remediated_verified": "remediation_verified",
    "published": "published",
    "closed": "closed",
    "rejected": "rejected",
    "withdrawn": "withdrawn",
}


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


def _redact_claim_fields(claim: dict[str, Any]) -> None:
    claim_id = claim.get("claim_id")
    for field in ("statement", "notes", "impact", "prerequisites"):
        value = claim.get(field)
        if value:
            assert_text_redacted(
                str(value),
                field_name=f"claim {claim_id!r} {field}",
            )


def validate_claim_confirmation(claim: dict[str, Any]) -> None:
    """Validate a Claim document, including the confirmed gate.

    ``corroborated`` is not ``confirmed`` and does not bypass M1/M1.5 gates.
    Reference resolution is enforced at case level.
    """
    validate_document("claim", claim)
    try:
        _redact_claim_fields(claim)
    except RedactionFailed as exc:
        raise ValidationFailed(str(exc)) from exc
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
    for field in (
        "affected_product_id",
        "reproduction_package_id",
        "severity_assessment_id",
    ):
        if not str(claim.get(field) or "").strip():
            raise ValidationFailed(
                f"confirmed claim requires non-empty {field}"
            )


def validate_secret_candidate(candidate: dict[str, Any]) -> None:
    """SecretCandidate is discovery-only — never a confirmable vulnerability."""
    validate_document("secret_candidate", candidate)
    if "status" in candidate:
        raise ValidationFailed(
            "SecretCandidate must not carry Claim.status; "
            "confirmation belongs only on Claim"
        )
    if candidate.get("ladder_stage") == "confirmed":
        raise ValidationFailed(
            "SecretCandidate cannot be confirmed as a vulnerability; "
            "open a separate Claim instead"
        )
    try:
        validate_secret_candidate_redaction(candidate)
    except RedactionFailed as exc:
        raise ValidationFailed(str(exc)) from exc


def validate_external_identifier(identifier: dict[str, Any]) -> None:
    """Validate ExternalIdentifier without echoing sensitive ``value`` text."""
    status = identifier.get("assignment_status")
    value = identifier.get("value")
    system = identifier.get("system")
    if status == "pending" and value is not None:
        raise ValidationFailed(
            "pending ExternalIdentifier must set value to null "
            "(do not invent an assigned identifier)"
        )
    if status == "assigned":
        if system not in {"cve", "civn", "vendor_advisory", "other"}:
            raise ValidationFailed(
                "assigned ExternalIdentifier requires a valid system"
            )
        if not str(value or "").strip():
            raise ValidationFailed(
                "assigned ExternalIdentifier requires a non-empty externally "
                "assigned value"
            )
        if not str(identifier.get("assigned_by") or "").strip():
            raise ValidationFailed(
                "assigned ExternalIdentifier requires assigned_by "
                "(human attestation of external assignment; not independently "
                "verified authority)"
            )
        if not str(identifier.get("assigned_at") or "").strip():
            raise ValidationFailed(
                "assigned ExternalIdentifier requires assigned_at"
            )
    try:
        validate_document("external_identifier", identifier)
    except ValidationError as exc:
        # Avoid leaking rejected identifier strings via jsonschema messages.
        path = ".".join(str(p) for p in exc.absolute_path) or "<root>"
        raise ValidationFailed(
            f"external_identifier schema invalid at {path}"
        ) from exc


def _require_unique(ids: list[Any], *, label: str) -> None:
    counts = Counter(ids)
    dupes = sorted(str(i) for i, n in counts.items() if i is not None and n > 1)
    if dupes:
        raise ValidationFailed(
            f"duplicate {label} within case: {', '.join(repr(d) for d in dupes)}"
        )


def validate_authz_for_disclosure(document: dict[str, Any]) -> None:
    """Minimal AuthzProfile ↔ DisclosureCase coupling (not a policy engine).

    Limitations (documented): selecting a profile does not grant capabilities;
    ownership/third-party permission is attested in Scope text and targets, not
    cryptographically proven; training_lab forbids non-empty disclosure_cases.
    """
    profile = document.get("authz_profile")
    disclosures = document.get("disclosure_cases") or []
    if not disclosures:
        return
    scope = document.get("scope") or {}
    targets = document.get("targets") or []
    authorisation = str(scope.get("authorisation") or "").strip()
    in_scope = scope.get("in_scope") or []
    out_of_scope = scope.get("out_of_scope") or []

    if profile == "training_lab":
        raise ValidationFailed(
            "authz_profile training_lab must not contain disclosure_cases; "
            "use owned_assessment or third_party_cvd for disclosure records"
        )
    if profile == "owned_assessment":
        if not authorisation:
            raise ValidationFailed(
                "owned_assessment disclosure requires non-empty "
                "scope.authorisation (ownership/control attestation)"
            )
        if not targets:
            raise ValidationFailed(
                "owned_assessment disclosure requires at least one target"
            )
        return
    if profile == "third_party_cvd":
        if not authorisation:
            raise ValidationFailed(
                "third_party_cvd disclosure requires explicit "
                "scope.authorisation reference"
            )
        if not targets:
            raise ValidationFailed(
                "third_party_cvd disclosure requires permitted target(s)"
            )
        if not in_scope:
            raise ValidationFailed(
                "third_party_cvd disclosure requires non-empty scope.in_scope"
            )
        if not out_of_scope:
            raise ValidationFailed(
                "third_party_cvd disclosure requires non-empty "
                "scope.out_of_scope (testing boundaries)"
            )
        return
    raise ValidationFailed(f"unsupported authz_profile for disclosure: {profile!r}")


def validate_disclosure_case(
    disclosure: dict[str, Any],
    *,
    claim_ids: set[str] | None = None,
    evidence_index: set[str] | None = None,
) -> None:
    validate_document("disclosure_case", disclosure)
    for ext in disclosure.get("external_identifiers", []):
        validate_external_identifier(ext)
    if claim_ids is not None:
        for cid in disclosure.get("claim_ids", []):
            if cid not in claim_ids:
                raise ValidationFailed(
                    f"disclosure_case {disclosure.get('disclosure_case_id')!r} "
                    f"references missing claim_id {cid!r}"
                )
    if evidence_index is not None:
        for event in disclosure.get("events", []):
            for eid in event.get("evidence_ids") or []:
                if eid not in evidence_index:
                    raise ValidationFailed(
                        f"disclosure_case {disclosure.get('disclosure_case_id')!r} "
                        f"event {event.get('event_id')!r} references missing "
                        f"evidence_id {eid!r}"
                    )
    state = disclosure.get("state")
    required_event = _STATE_REQUIRES_EVENT.get(str(state))
    if required_event:
        types = {e.get("event_type") for e in disclosure.get("events", [])}
        if required_event not in types:
            raise ValidationFailed(
                f"disclosure_case {disclosure.get('disclosure_case_id')!r} "
                f"state {state!r} requires an event_type {required_event!r}"
            )


def validate_case_document(document: dict[str, Any]) -> None:
    validate_document("case", document)
    validate_scope_document(document["scope"])
    validate_authz_for_disclosure(document)

    evidence_index = {
        e.get("evidence_id") or e.get("sha256")
        for e in document.get("evidence", [])
    }
    product_index = {
        p.get("affected_product_id")
        for p in document.get("affected_products", [])
    }
    repro_index = {
        r.get("reproduction_package_id"): r
        for r in document.get("reproduction_packages", [])
    }
    severity_index = {
        s.get("severity_assessment_id")
        for s in document.get("severity_assessments", [])
    }
    claim_index = {c.get("claim_id") for c in document.get("claims", [])}

    _require_unique(
        [c.get("claim_id") for c in document.get("claims", [])],
        label="claim_id",
    )
    _require_unique(
        [p.get("affected_product_id") for p in document.get("affected_products", [])],
        label="affected_product_id",
    )
    _require_unique(
        [
            r.get("reproduction_package_id")
            for r in document.get("reproduction_packages", [])
        ],
        label="reproduction_package_id",
    )
    _require_unique(
        [
            s.get("severity_assessment_id")
            for s in document.get("severity_assessments", [])
        ],
        label="severity_assessment_id",
    )
    _require_unique(
        [
            s.get("secret_candidate_id")
            for s in document.get("secret_candidates", [])
        ],
        label="secret_candidate_id",
    )
    _require_unique(
        [
            d.get("disclosure_case_id")
            for d in document.get("disclosure_cases", [])
        ],
        label="disclosure_case_id",
    )

    for observation in document.get("observations", []):
        try:
            assert_text_redacted(
                str(observation.get("statement") or ""),
                field_name=(
                    f"observation {observation.get('observation_id')!r} statement"
                ),
            )
        except RedactionFailed as exc:
            raise ValidationFailed(str(exc)) from exc

    for candidate in document.get("secret_candidates", []):
        try:
            validate_secret_candidate(candidate)
        except RedactionFailed as exc:
            raise ValidationFailed(str(exc)) from exc
        for eid in candidate.get("evidence_ids", []):
            if eid not in evidence_index:
                raise ValidationFailed(
                    f"secret_candidate {candidate.get('secret_candidate_id')!r} "
                    f"references missing evidence_id {eid!r}"
                )
        linked = candidate.get("linked_claim_id")
        if linked and linked not in claim_index:
            raise ValidationFailed(
                f"secret_candidate {candidate.get('secret_candidate_id')!r} "
                f"references missing linked_claim_id {linked!r}"
            )

    for repro in document.get("reproduction_packages", []):
        validate_document("reproduction_package", repro)
        for eid in repro.get("evidence_ids", []):
            if eid not in evidence_index:
                raise ValidationFailed(
                    f"reproduction_package "
                    f"{repro.get('reproduction_package_id')!r} "
                    f"references missing evidence_id {eid!r}"
                )

    for product in document.get("affected_products", []):
        validate_document("affected_product", product)

    for severity in document.get("severity_assessments", []):
        validate_document("severity_assessment", severity)

    for claim in document.get("claims", []):
        try:
            validate_claim_confirmation(claim)
        except RedactionFailed as exc:
            raise ValidationFailed(str(exc)) from exc
        if claim.get("status") != "confirmed":
            continue
        claim_id = claim.get("claim_id")
        for eid in claim.get("evidence_ids", []):
            if eid not in evidence_index:
                raise ValidationFailed(
                    f"confirmed claim {claim_id!r} "
                    f"references missing evidence_id {eid!r}"
                )
        ap = claim.get("affected_product_id")
        if ap not in product_index:
            raise ValidationFailed(
                f"confirmed claim {claim_id!r} "
                f"references missing or unresolved affected_product_id {ap!r}"
            )
        rp = claim.get("reproduction_package_id")
        if rp not in repro_index:
            raise ValidationFailed(
                f"confirmed claim {claim_id!r} "
                f"references missing or unresolved reproduction_package_id {rp!r}"
            )
        sa = claim.get("severity_assessment_id")
        if sa not in severity_index:
            raise ValidationFailed(
                f"confirmed claim {claim_id!r} "
                f"references missing or unresolved severity_assessment_id {sa!r}"
            )

    for finding in document.get("findings", []):
        fid = finding.get("finding_id")
        cid = finding.get("claim_id")
        if cid not in claim_index:
            raise ValidationFailed(
                f"finding {fid!r} references missing claim_id {cid!r}"
            )

    for disclosure in document.get("disclosure_cases", []):
        validate_disclosure_case(
            disclosure,
            claim_ids=claim_index,
            evidence_index=evidence_index,
        )
