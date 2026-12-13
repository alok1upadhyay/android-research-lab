# Case: 001-owned-android-inventory

| Field | Value |
|-------|--------|
| Status | scoped |
| Started | 2026-12-13 |
| Closed | — |
| Analyst | local lab |

## Objective

Establish reproducible artifact identity (SHA-256) and environment provenance for an
**owned** training application debug build, using the M1 evidence and scope spine.
No vulnerability assessment is performed in this case.

## Authorisation and scope

| Item | Detail |
|------|--------|
| Authorisation | Independently owned training application (`hearing-companion-lab`) under operator control |
| Authz profile | `training_lab` (Case schema 1.1.0) |
| In scope | Static hashing; environment recording; schema-validated case metadata |
| Out of scope | Network testing, dynamic instrumentation, decompilation automation, production systems |
| Lab only | yes |

Machine-readable scope: `metadata/scope.json`
Machine-readable case: `metadata/case.json`

## Sample metadata

Binaries are **not** committed. The debug APK is referenced at its existing build path.

| Field | Value |
|-------|--------|
| Original filename | androidApp-debug.apk |
| Package / application id (from project, not parsed here) | com.hearingcompanionlab.android |
| Version / versionName (from project) | 0.1.0 |
| SHA-256 | `084de19b5c925b427db3d53b8aa29b83ae2baa2c9a2142ffcb2d5f84c0992d40` |
| Size (bytes) | 9511288 |
| Source path (not in Git) | `$HEARING_COMPANION_LAB/androidApp/build/outputs/apk/debug/androidApp-debug.apk` |
| Evidence object (gitignored) | `local/evidence/sha256/<sha256>` |

Hash JSON: `metadata/artifact-hash.json`
Environment JSON: `metadata/environment.json`

## Pointers

- Plan: `plan.md`
- Working notes: `notes.md`
- Findings: `findings.md`

## Closure summary

Open — M1 spine only. No findings claimed.
