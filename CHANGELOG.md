# Changelog

All notable changes to this repository are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Added

- M2.0 Android APK inventory adapter (`srew_android.apk_inventory`), case
  `002-owned-android-static`, synthetic tests, and learning guide
  `docs/android/m2-apk-inventory.md`.
- M1.5-R1 audit corrections: claim-status semantics (ADR-0008), authz↔disclosure
  coupling (ADR-0010), migration policy (ADR-0009), expanded redaction heuristics,
  ExternalIdentifier assigned_by/at, RVDCP optional DisclosureCase fields,
  case-level ID uniqueness and reference checks, CVSS limitation fixture/docs.
- M1.5 disclosure foundations: AuthzProfile, AffectedProduct, ReproductionPackage,
  SeverityAssessment, DisclosureCase, ExternalIdentifier, SecretCandidate schemas;
  raised Claim confirmation gate; redaction helper; ADRs 0006–0007; CERT-In RVDCP
  field checklist (docs only); synthetic disclosure fixture and tests.
- M1 evidence and scope spine: JSON Schemas 1.0.0, hash/env/validate utilities,
  content-addressed evidence store, pytest suite, ADRs 0001–0005, and case
  `001-owned-android-inventory` (hash/provenance metadata only).

### Changed

- Case and Claim schemas bumped to **1.1.0** (confirmation refs + case collections).
- Case `001-owned-android-inventory` migrated to schema 1.1.0 with
  `authz_profile: training_lab` and empty M1.5 collections.
- README reframed as Security Research Workbench (Android first adapter).

## [0.1.0] — 2026-12-12

### Added

- Initial repository bootstrap: documentation, case templates, report template,
  directory layout and Git ignore policy.
