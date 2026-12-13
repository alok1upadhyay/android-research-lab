# ADR-0006: SecretCandidate ladder and no live validation

- Status: Accepted
- Date: 2026-12-13

## Context

String-shaped material found during research (passwords, API keys, tokens, PEM
blocks) is easy to over-promote into “confirmed vulnerabilities.” Live probing
of third-party credentials is often unauthorized and unsafe.

## Decision

Treat secrets with an explicit ladder. `SecretCandidate` is a **discovery-domain**
object — not Evidence, not a Claim subtype, and never directly confirmable.

1. **Raw string/bytes** observed only inside evidence storage (gitignored).
2. **SecretCandidate** with `candidate_type`, `confidence`, and `redacted_preview`.
3. **Static authenticity assessment only** (`authenticity_assessment` /
   `authenticity_method`). No live authentication against third-party services.
4. **Exposure context** and a supported vulnerability **hypothesis**.
5. **Separate Claim**, requiring human confirmation and the full confirmation gate
   (evidence, impact, prerequisites, AffectedProduct, ReproductionPackage,
   SeverityAssessment).

Redaction rules:

- Observation statements and Claim `statement` / `notes` / `impact` /
  `prerequisites` must not contain raw secret-like values.
- Reports use redacted previews and evidence references.
- `SecretCandidate.redacted_preview` must include an explicit `REDACTED` marker
  (bare `...` / `…` is insufficient).
- Validation errors must not echo rejected secret values.
- Heuristic coverage includes PEM, AWS-like AKIA, api_key/password/secret(_hex)
  assignments, Bearer, GitHub-like `ghp_`, Slack-like `xox…`, and JWT-like
  shapes — **not** all credential formats.

### Known limitations

- False negatives: novel token formats, obfuscation, encodings, secrets without
  assignment cues.
- False positives: long educational strings that resemble assignment syntax.
- Redaction is **not** comprehensive secret detection.
- Original Evidence bytes are never modified by redaction helpers.

## Alternatives

- Alias SecretCandidate as Evidence — rejected; collapses discovery into proof.
- Allow Claim.status on SecretCandidate — rejected; confirmation is Claim-only.
- Live credential validation helpers — deferred; unauthorized by default.

## Consequences

Validators fail closed on unredacted text and refuse to treat SecretCandidate as
a confirmed vulnerability. Scanners and live checks remain out of scope for M1.5.
