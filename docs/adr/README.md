# Architecture Decision Records

**Index status:** Authoritative
**Policy:** Do not silently rewrite Accepted ADRs. Supersede with a new ADR.

## Status legend

| Status | Meaning |
|--------|---------|
| Accepted | Binding for current work |
| Proposed | Under discussion; not binding |
| Superseded | Replaced by a newer ADR |
| Deferred | Intentionally not decided/implemented yet |

## Register

| ADR | Title | Status | Summary |
|-----|-------|--------|---------|
| [0001](ADR-0001-thin-core-adapters.md) | Thin Core + Adapters | Accepted | Target-agnostic core; Android first proving ground |
| [0002](ADR-0002-markdown-json-over-db.md) | Markdown/JSON over DB | Accepted | No application DB in v0 |
| [0003](ADR-0003-scope-capabilities-fail-closed.md) | Scope capabilities fail closed | Accepted | Required M1 capabilities; future caps explicit |
| [0004](ADR-0004-evidence-identity-immutable-storage.md) | Evidence identity & immutable storage | Accepted | SHA-256 identity; content-addressed `local/` store |
| [0005](ADR-0005-ai-never-confirms.md) | AI never confirms; AI deferred | Accepted | Human confirmation; eval before AI review |
| [0006](ADR-0006-secret-candidate-ladder.md) | SecretCandidate ladder | Accepted | Discovery object; no live validation |
| [0007](ADR-0007-disclosure-case-and-external-ids.md) | DisclosureCase & ExternalIdentifier | Accepted | No provisional CVE/CIVN minting |
| [0008](ADR-0008-claim-status-semantics.md) | Claim status semantics | Accepted | corroborated ≠ confirmed |
| [0009](ADR-0009-schema-migration-policy.md) | Schema migration policy | Accepted | No silent dual-read; explicit migrations |
| [0010](ADR-0010-authz-profile-disclosure-coupling.md) | Authz ↔ disclosure coupling | Accepted | Minimal profile rules when disclosure present |
| [0011](ADR-0011-osint-capability-pack.md) | OSINT pack + provenance (B+D) | Accepted | Architecture only; no collectors/schemas yet |

## Related practice (not a numbered ADR yet)

| Topic | Note |
|-------|------|
| Android `execution_record` | Provisional adapter-local record; **not** a frozen core ToolRun schema. Promote only via future ADR. |

## How to add an ADR

1. Copy style of existing files (`ADR-NNNN-kebab-title.md`)
2. Set Status explicitly
3. Link from this index
4. Never edit an Accepted ADR’s decision text to change meaning — supersede instead
