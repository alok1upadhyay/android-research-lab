# Case: 002-owned-android-static

| Field | Value |
|-------|--------|
| Status | in-progress (M2.0 inventory + M2.1 APKTool/Smali) |
| Started | 2026-12-13 |
| Closed | — |
| Analyst | local lab |

## Objective

Establish a reproducible structural inventory of the owned Hearing Companion Lab
**debug** APK, then decode it with APKTool and compare Kotlin source to Smali
(MainActivity), without treating inventory or Smali readability as vulnerabilities.

This case does **not** aim to discover or confirm vulnerabilities.

## Authorisation and scope

| Item | Detail |
|------|--------|
| Authorisation | Independently owned training application (`hearing-companion-lab`) under operator control |
| Authz profile | `training_lab` |
| In scope | Static APK inventory; APKTool decode; Smali inspection of owned code |
| Out of scope | Install/execute, Frida, MobSF, network tests, credential validation, rebuild/re-sign, JADX automation (M2.2), disclosure |
| Lab only | yes |

Machine-readable: `metadata/case.json`, `metadata/scope.json`, `metadata/apk-inventory.json`, `metadata/apktool-decode.json`

## Sample metadata

Binaries are **not** committed.

| Field | Value |
|-------|--------|
| Original filename | androidApp-debug.apk |
| Source path (portable) | `$HEARING_COMPANION_LAB/androidApp/build/outputs/apk/debug/androidApp-debug.apk` |
| Local evidence | `local/evidence/sha256/<sha256>` (gitignored) |
| Raw inventory / decode | `local/android/002-owned-android-static/` (gitignored) |
| APKTool output | `local/android/002-owned-android-static/apktool/` (gitignored) |

Exact hash and package fields: see `metadata/apk-inventory.json`. Decode metadata: `metadata/apktool-decode.json`.

## Pointers

- Plan: `plan.md`
- Working notes: `notes.md`
- Findings: `findings.md`
- Learning guides: `docs/android/m2-apk-inventory.md`, `docs/android/m2-apktool-smali.md`

## Closure summary

Open — M2.0 inventory + M2.1 decode/Smali exploration (teach-back pending).
