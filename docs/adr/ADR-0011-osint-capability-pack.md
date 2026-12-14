# ADR-0011: OSINT capability pack + bounded provenance (B + D)

- **Status:** Accepted (architecture only)
- **Date:** 2026-12-14
- **Supersedes:** none
- **Related:** ADR-0001, ADR-0003, ADR-0004, ADR-0005, ADR-0006, ADR-0009, ADR-0010
- **Source investigation:** OSINT-ARCH-01 (conversation freeze; no prior Git ADR)

## Context

OSINT was identified after the M1/M1.5 architecture freeze as a future capability.
It must not contaminate the thin core with source-specific fields, nor auto-confirm
Claims. Implementation of collectors/schemas is **out of scope for this ADR**.

## Decision

Adopt **B + D**:

| Letter | Meaning |
|--------|---------|
| **B** | Independent **optional capability pack** (installable/optional; core usable without it) |
| **D** | **Bounded provenance subsystem** with its own entities that link into the core only via Evidence / Observation references |

**Reject:** OSINT fields inside required core schemas; treating OSINT as a “platform adapter” like Android/iOS; automatic Claim confirmation from public sources.

## Term distinctions

| Term | Role in SREW |
|------|----------------|
| Open source information | Publicly obtainable raw material |
| OSINT | Collected/exploited/disseminated to answer a requirement |
| Open source investigations | Fact-finding workflows using open sources |
| CTI | Cyber threat intelligence products/indicators |
| Attack-surface intelligence | Exposed asset/tech inventory (easy to abuse) |
| SOCMINT / GEOINT | Broader investigative modalities — **deferred** as product defaults |

OSINT ≠ investigation ≠ Claim confirmation.

## Provenance entities (conceptual — no schemas in this ADR)

| Entity | Answers |
|--------|---------|
| **Source** | Who/what is the channel? Standing **source reliability** |
| **CollectionEvent** | How/when was this instance obtained? Method, tool, authz, rate limits |
| **SourceAssertion** | What proposition does this capture claim? **Assertion credibility** |

**Axes must stay separate:**

1. Source reliability
2. Assertion credibility
3. Claim confirmation (human gate; unchanged)

### Circular sourcing

Ten websites repeating one original assertion are **amplification**, not ten
independent confirmations. Future models must support derivation/cites graphs;
independence counts roots, not URL count.

## Core integration

- Captured bytes → existing **Evidence** (SHA-256; gitignored store)
- Analyst summary → **Observation** (redacted; `evidence_ids`)
- Vulnerability hypothesis → **Claim** (full confirmation gate)
- Pack must **not** require core schema fields such as `whois_record` or `tweet_id`

## Resource roles (do not collapse)

| Resource | Role |
|----------|------|
| Berkeley Protocol | Methodology **inspiration** for digital open-source investigations — **not** a universal cyber compliance standard |
| Bellingcat toolkit | Tool **catalogue** — not architecture |
| MITRE ATT&CK | Adversary behaviour **knowledge base** |
| STIX / TAXII | Optional **downstream** CTI interoperability |
| NIST SP 800-150 | Threat **information-sharing** guidance |

## Initial focus vs deferred

- **Cyber-OSINT first:** advisories/NVD/CERT-In/vendor notes; code/release metadata; passive domain/CT-style intel (when authorized)
- **Deferred:** SOCMINT/GEOINT productization; bulk attack-surface scanners; TAXII server; authenticated bulk collection without per-source approval

## Safety ladder (fail closed)

| Tier | Activity | Default |
|------|----------|---------|
| 0 | Manual reading of clearly public pages | Case authz + purpose |
| 1 | Passive automation with ToS/rate limits | Explicit capability |
| 2 | Authenticated collection | Per-source approval |
| 3 | Active recon | **Not OSINT pack** — separate Scope capability |
| 4 | Target interaction / social engineering | Forbidden without separate authority |
| 5 | Unnecessary PII / doxxing-adjacent | Minimize / refuse; short retention |

Also: purpose limitation; source ToS; redaction; retention for PII-bearing captures;
no live third-party secret validation (ADR-0006); researcher OPSEC when appropriate.

## Human approval boundaries

- OSINT never auto-confirms Claims
- Independence and reliability judgments are human
- Circular-source collapse must be deterministic graph logic when implemented — not model opinion

## Local LLM assistance

Deferred until evaluation infrastructure exists (ADR-0005). At most:
Observation or `ai_hypothesis`. Never verified SourceAssertion or confirmed Claim.

## Consequences

- Document architecture now; **implement nothing** in this ADR
- Future OSINT schemas/scripts require a new milestone and must not silently bump core schema versions (ADR-0009)
- Authz for OSINT/active recon remains a future capability concern (ADR-0010 note)

## Explicit non-claims

This ADR does **not** assert that OSINT collectors, schemas, or playbooks exist in
the repository.
