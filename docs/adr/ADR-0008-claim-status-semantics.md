# ADR-0008: Claim status semantics (corroborated ≠ confirmed)

- Status: Accepted
- Date: 2026-12-13

## Context

Claim.status includes several non-terminal and terminal values. Without explicit
semantics, `corroborated` can be mistaken for disclosure-grade confirmation.

## Decision — status meanings

| Status | Meaning |
|--------|---------|
| `tool_alert` | Automated or scanner output; not human-vetted. |
| `human_hypothesis` | Analyst-authored hypothesis under evaluation. |
| `ai_hypothesis` | Model-assisted hypothesis only (ADR-0005); never confirmation. |
| `corroborated` | Independently obtained supporting evidence strengthens the hypothesis. **Not** confirmed. |
| `confirmed` | Human-attested vulnerability claim meeting the full M1 + M1.5 gate. |
| `rejected` | Hypothesis dismissed with optional evidence. |
| `unresolved` | Open; insufficient basis to confirm or reject. |

## Corroboration rules

1. `corroborated` is **not** equivalent to `confirmed`.
2. Corroboration requires **independently obtained** supporting evidence.
3. Two tools sharing the same underlying engine do **not** automatically
   constitute independent corroboration.
4. Corroboration **never** automatically promotes a Claim to `confirmed`.
5. Only explicit human confirmation (`confirmed_by: human`) can produce
   `confirmed`, and only when all M1 and M1.5 validation requirements pass.
6. No corroboration engine is implemented in M1.5 — status is analyst-set.

## Consequences

Validators continue to apply the confirmation gate only to `status=confirmed`.
Tests assert that `corroborated` Claims without product/repro/severity refs remain
valid and do not satisfy disclosure-grade confirmation.
