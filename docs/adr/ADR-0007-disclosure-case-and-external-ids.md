# ADR-0007: DisclosureCase lifecycle and ExternalIdentifier pending state

- Status: Accepted
- Date: 2026-12-13

## Context

Research confirmation, coordinated disclosure, and public identifier assignment
are separate outcomes. Inventing CVE/CIVN values before assignment is malpractice.

## Decision

1. **DisclosureCase** tracks coordination state, contacts, and events. Internal
   `disclosure_case_id` is never a CVE/CIVN.
2. **ExternalIdentifier** represents externally assigned publication IDs only
   (`cve`, `civn`, `vendor_advisory`, `other`).
3. `assignment_status` is either:
   - `pending` — `value` must be null (no fabricated ID)
   - `assigned` — requires non-empty `value`, `assigned_by`, and `assigned_at`
4. `assigned_by` is a **human attestation** of external assignment, not
   independently verified authority. Format checks do not prove authenticity.
5. Straightforward state↔event consistency: selected states require a matching
   `event_type` (not a full state machine).
6. Case-level confirmation remains on Claim; DisclosureCase references claim IDs.
7. Optional RVDCP preference fields may be recorded on DisclosureCase
   (anonymity, credit, timing, exploit status, methodology, tools, prior history).
8. CERT-In RVDCP mapping is documented as a field checklist only
   (`docs/policy/cert-in-rvdcp-field-checklist.md`). No submission automation.
9. AuthzProfile coupling for disclosure records is defined in ADR-0010.

## Alternatives

- Generate provisional CVE-shaped strings — rejected.
- Fold disclosure into Claim.status — rejected; conflates research with publication.
- Automate vendor/CERT contact — deferred beyond M1.5.

## Consequences

Schemas and validators can represent a full synthetic disclosure lifecycle without
implying publication success or assigned IDs.
