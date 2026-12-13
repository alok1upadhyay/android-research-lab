# ADR-0003: Scope capabilities fail closed

- Status: Accepted
- Date: 2026-12-13

## Context

Prose-only authorisation is easy to ignore when automation expands.

## Decision

M1 Scope documents must include capabilities. Validation fails unless
`static.read`, `static.hash`, and `env.record` are all present. Future
capabilities (dynamic/network) are absent by design until explicitly added.

## Consequences

Cases cannot be marked scoped without explicit capability grants.
