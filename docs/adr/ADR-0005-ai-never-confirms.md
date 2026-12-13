# ADR-0005: AI never confirms findings; AI deferred until evaluation

- Status: Accepted
- Date: 2026-12-13

## Context

Local LLMs are available on this host, but unmeasured AI review can invent
consensus and false confirmation.

## Decision

- No AI/Ollama integration in M1.
- Claim status `confirmed` requires `confirmed_by: human`, evidence IDs,
  impact, and prerequisites.
- AI may later emit `ai_hypothesis` only after an evaluation harness exists.

## Consequences

Scanner/AI outputs cannot become findings without human confirmation.
