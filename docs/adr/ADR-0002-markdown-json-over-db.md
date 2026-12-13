# ADR-0002: Markdown and JSON over database for v0

- Status: Accepted
- Date: 2026-12-13

## Context

Need reviewable, Git-friendly case records for a single-engineer lab.

## Decision

Store case narratives in Markdown and structured records in JSON validated by JSON Schema. No application database in v0.

## Alternatives

- SQLite from day one
- Document store / vector DB

## Consequences

Search and aggregation are limited until a later ADR revisits storage.
