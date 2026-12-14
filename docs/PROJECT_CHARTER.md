# Project Charter — Security Research Workbench (SREW)

**Status:** Authoritative
**Baseline at freeze:** `535c3c2` (M2.0)
**Last updated:** 2026-12-14

## Product name

**Security Research Workbench (SREW)**

The repository directory remains `android-research-lab` for continuity. Android is
the first adapter, not the product boundary.

## Vision

A CLI-first, evidence-driven research engineering platform for investigating
applications, binaries, infrastructure signals, and security weaknesses — with
reproducible workflows, immutable evidence identity, and human-governed claims.

## Problem

Security research tools and notes often mix:

- Scanner output with confirmed vulnerabilities
- Target-specific scripts with reusable methodology
- Conversation decisions with durable architecture
- Learning exercises with professional experience claims

SREW exists to keep **evidence, observations, claims, and disclosure** honest and
reviewable, while allowing platform-specific tooling to grow behind adapters.

## Three distinct objectives

| Layer | What it is | What it is not |
|-------|------------|----------------|
| **1. Product (this repository)** | Thin core + adapters + cases + tests + docs | A finished multi-domain Mega-MobSF |
| **2. Research capabilities** | AppSec, RE, malware, Frida, detection, OSINT, disclosure — *progressively* | All implemented today |
| **3. Operator learning programme** | JD tracks A–E for skill development | Proof of years of professional malware tenure |

The platform is a product. The learning programme develops the skills to build
and use it. Project milestones ≠ professional experience.

## Goals

- Target-independent core contracts (Scope, Evidence, Observation, Claim, Case, …)
- Platform adapters (Android first; others later)
- Tool adapters (inventory, decode, Frida, etc. as needed)
- Evidence hashing and content-addressed storage
- Human confirmation gates for vulnerability claims
- Disclosure engineering models without fabricating CVE/CIVN
- Optional OSINT capability pack (architecture recorded; not implemented)
- Optional local AI assistance **after** evaluation infrastructure exists
- Deterministic tests and reproducible case workflows
- One-engineer maintainability for v0

## Non-goals (current)

- Replacing MobSF / commercial sandboxes
- Automatic claim confirmation by AI or scanners
- Live third-party credential validation
- Unauthorised testing or production backend probing
- Guaranteeing CERT-In acceptance or CVE/CIVN assignment
- Database-backed case store in v0 (see ADR-0002)
- Implementing OSINT collectors in this documentation freeze
- Claiming the operator has completed the full JD curriculum

## Architectural principles (accepted)

| Principle | ADR / note |
|-----------|------------|
| Thin core + adapters | [ADR-0001](adr/ADR-0001-thin-core-adapters.md) |
| Markdown + JSON over DB (v0) | [ADR-0002](adr/ADR-0002-markdown-json-over-db.md) |
| Scope capabilities fail closed | [ADR-0003](adr/ADR-0003-scope-capabilities-fail-closed.md) |
| Evidence = SHA-256 identity | [ADR-0004](adr/ADR-0004-evidence-identity-immutable-storage.md) |
| AI never confirms; AI deferred until eval | [ADR-0005](adr/ADR-0005-ai-never-confirms.md) |
| SecretCandidate ladder | [ADR-0006](adr/ADR-0006-secret-candidate-ladder.md) |
| DisclosureCase / ExternalIdentifier | [ADR-0007](adr/ADR-0007-disclosure-case-and-external-ids.md) |
| corroborated ≠ confirmed | [ADR-0008](adr/ADR-0008-claim-status-semantics.md) |
| Schema migration policy | [ADR-0009](adr/ADR-0009-schema-migration-policy.md) |
| Authz ↔ disclosure coupling | [ADR-0010](adr/ADR-0010-authz-profile-disclosure-coupling.md) |
| OSINT = optional pack + provenance (B+D) | [ADR-0011](adr/ADR-0011-osint-capability-pack.md) |

## Safety and authorization

- Analyse only authorised targets.
- Prefer isolated lab/emulator environments for untrusted samples.
- Fail closed on capabilities.
- Redact secrets; never auto-confirm Claims.
- See [safety-and-scope.md](safety-and-scope.md).

## Related documents

- [PROJECT_STATUS.md](PROJECT_STATUS.md) — what exists now
- [roadmap/MILESTONES.md](roadmap/MILESTONES.md) — implementation roadmap
- [learning/JD_LEARNING_ROADMAP.md](learning/JD_LEARNING_ROADMAP.md) — A–E curriculum
- [adr/README.md](adr/README.md) — decision index
