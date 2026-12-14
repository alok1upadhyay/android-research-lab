# Changelog

All notable changes to this repository are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

## [M2.2] — 2026-12-14

Commit: parent `cb85cd3` (hash recorded in Git history / project status after push)

### Added

- M2.2 JADX decompile adapter (`srew_android.jadx_decompile`), case 002
  User Profile call-chain notes, learning guide
  `docs/android/m2-jadx-call-chain.md`, and synthetic decompile tests.
- Documented JADX count units: tool error-event count (225) versus marked
  third-party source files (88); exit status 3 retained without minimization.

## [M2.1] — 2026-12-14

Commit: `cb85cd3`

### Added

- M2.1 APKTool decode adapter (`srew_android.apktool_decode`), case 002 decode
  metadata/notes, Smali learning guide `docs/android/m2-apktool-smali.md`, and
  synthetic decode tests.

## [DOCS-01] — 2026-12-14

Commit: `b4deb2e`

### Added

- Documentation consolidation: project charter, status, milestones, JD learning
  roadmap, ADR index, ADR-0011 OSINT capability pack (architecture only).

## [M2.0] — 2026-12-14

Commit: `535c3c2`

### Added

- M2.0 Android APK inventory adapter (`srew_android.apk_inventory`), case
  `002-owned-android-static`, synthetic tests, and learning guide
  `docs/android/m2-apk-inventory.md`.

## [M1.5] — 2026-12-13

Commit: `68d4f19`

### Added

- M1.5-R1 audit corrections: claim-status semantics (ADR-0008), authz↔disclosure
  coupling (ADR-0010), migration policy (ADR-0009), expanded redaction heuristics,
  ExternalIdentifier assigned_by/at, RVDCP optional DisclosureCase fields,
  case-level ID uniqueness and reference checks, CVSS limitation fixture/docs.
- M1.5 disclosure foundations: AuthzProfile, AffectedProduct, ReproductionPackage,
  SeverityAssessment, DisclosureCase, ExternalIdentifier, SecretCandidate schemas;
  raised Claim confirmation gate; redaction helper; ADRs 0006–0007; CERT-In RVDCP
  field checklist (docs only); synthetic disclosure fixture and tests.

### Changed

- Case and Claim schemas bumped to **1.1.0** (confirmation refs + case collections).
- Case `001-owned-android-inventory` migrated to schema 1.1.0 with
  `authz_profile: training_lab` and empty M1.5 collections.
- README reframed as Security Research Workbench (Android first adapter).

## [M1] — 2026-12-13

Commit: `0a7599d`

### Added

- M1 evidence and scope spine: JSON Schemas 1.0.0, hash/env/validate utilities,
  content-addressed evidence store, pytest suite, ADRs 0001–0005, and case
  `001-owned-android-inventory` (hash/provenance metadata only).

## [0.1.0] — 2026-12-12

### Added

- Initial repository bootstrap: documentation, case templates, report template,
  directory layout and Git ignore policy.
