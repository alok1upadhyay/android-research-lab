# ADR-0009: Schema migration policy

- Status: Accepted
- Date: 2026-12-13

## Context

Case and Claim moved from `schema_version` **1.0.0** to **1.1.0** in M1.5.
There is no dual-read compatibility layer.

## Decision

1. Case/Claim **1.0.0** documents are **not** accepted by 1.1.0 validators.
2. Historical cases require an **explicit** migration rewrite to the accepted
   version before validation under current tooling.
3. No silent rewrite of historical research records by validators.
4. Future schema changes MUST include migration notes (changelog and/or ADR)
   and regression tests for the new contract.
5. Backward compatibility (dual-read, adapters, or converters) is an **explicit
   decision per revision**, not an implied default.
6. M1.5 does **not** ship a general migration engine.

## Current migrations

| Document | From | To | Notes |
|----------|------|----|-------|
| Case | 1.0.0 | 1.1.0 | Adds `authz_profile` and M1.5 collections |
| Claim | 1.0.0 | 1.1.0 | Adds confirmation refs for `confirmed` |

Case `001-owned-android-inventory` was migrated in-tree to 1.1.0.

## Consequences

Operators must bump `schema_version` and required fields when opening old cases.
OSINT and other future packs must not silently alter core schema versions.
