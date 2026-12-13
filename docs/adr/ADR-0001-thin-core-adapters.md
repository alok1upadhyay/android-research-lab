# ADR-0001: Thin Core + Adapters

- Status: Accepted
- Date: 2026-12-13

## Context

The workbench must support multiple target types over time without rewriting the core.

## Decision

Use a target-agnostic core (schemas, evidence, scope, claims) with platform/tool adapters added later. Android is the first proving ground, not the core boundary.

## Alternatives

- Android-only toolkit
- MobSF-as-core
- Large DAG/orchestration platform

## Consequences

Core schemas and M1 scripts must not require Android-specific fields or tools.
