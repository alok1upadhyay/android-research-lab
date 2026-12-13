# ADR-0004: Evidence identity and immutable storage

- Status: Accepted
- Date: 2026-12-13

## Context

Research conclusions must reference stable byte identity.

## Decision

- Evidence identity is the SHA-256 of file bytes.
- Content-addressed storage lives under `local/evidence/sha256/<digest>`.
- Writes are atomic; identical hashes reuse existing objects; divergent
  content at the same path is an error (no silent overwrite).
- SHA-256 is byte identity only — not authenticity or complete custody.
  Provenance is recorded separately on Evidence objects.

## Consequences

Raw evidence stays gitignored; cases commit hashes and provenance metadata only.
