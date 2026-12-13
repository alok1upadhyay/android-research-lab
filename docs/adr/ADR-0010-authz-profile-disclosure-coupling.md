# ADR-0010: AuthzProfile ↔ DisclosureCase coupling (minimal)

- Status: Accepted
- Date: 2026-12-13

## Context

M1.5-R found AuthzProfile required on Case but weakly related to disclosure
records. A full policy engine is out of scope.

## Decision

When `disclosure_cases` is non-empty:

| Profile | Rule |
|---------|------|
| `training_lab` | **Rejected** — training lab cases must not hold disclosure cases. |
| `owned_assessment` | Require non-empty `scope.authorisation` and at least one `target`. |
| `third_party_cvd` | Require non-empty `scope.authorisation`, ≥1 target, non-empty `in_scope` and `out_of_scope` (boundaries). |

Selecting a profile does **not** grant Scope capabilities. Capabilities remain
explicit on Scope and fail closed independently.

## Limitations

- Ownership and third-party permission are **textual attestations**, not proven
  authorization tokens.
- No general ABAC/RBAC engine.
- Empty `disclosure_cases` imposes no extra profile checks beyond the enum.
- OSINT / active recon authorization is deferred (separate capability pack).

## Consequences

Synthetic disclosure fixtures use `owned_assessment` or `third_party_cvd`, not
`training_lab`.
