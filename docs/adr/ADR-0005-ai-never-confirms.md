# ADR-0005: AI never confirms findings; AI deferred until evaluation

- Status: Accepted
- Date: 2026-12-13

## Context

Local LLMs are available on this host, but unmeasured AI review can invent
consensus and false confirmation.

## Decision

- No AI/Ollama integration in M1.
- Claim status `confirmed` requires `confirmed_by: human`, evidence IDs,
  impact, prerequisites, and M1.5 product/repro/severity references.
- AI may later emit `ai_hypothesis` only after an evaluation harness exists.
- Full Claim status semantics (including `corroborated` ≠ `confirmed`) are in
  ADR-0008.

## Consequences

Scanner/AI outputs cannot become findings without human confirmation.
`corroborated` never bypasses the confirmation gate.
