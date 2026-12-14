# Case: 002-owned-android-static

| Field | Value |
|-------|--------|
| Status | in-progress (M2.0 inventory + M2.1 APKTool/Smali + M2.2 JADX) |
| Started | 2026-12-13 |
| Closed | — |
| Analyst | local lab |

## Objective

Establish a reproducible structural inventory of the owned Hearing Companion Lab
**debug** APK, decode with APKTool, decompile with JADX, and reconstruct the
User Profile load/save call chain — without treating inventory or readability
as vulnerabilities.

This case does **not** aim to discover or confirm vulnerabilities.

## Authorisation and scope

| Item | Detail |
|------|--------|
| Authorisation | Independently owned training application (`hearing-companion-lab`) under operator control |
| Authz profile | `training_lab` |
| In scope | Static APK inventory; APKTool decode; JADX decompile; call-chain reconstruction |
| Out of scope | Install/execute, Frida, MobSF, network tests, credential validation, rebuild/re-sign, disclosure |
| Lab only | yes |

Machine-readable: `metadata/case.json`, `metadata/scope.json`,
`metadata/apk-inventory.json`, `metadata/apktool-decode.json`,
`metadata/jadx-decompile.json`

## Sample metadata

Binaries are **not** committed.

| Field | Value |
|-------|--------|
| Original filename | androidApp-debug.apk |
| Source path (portable) | `$HEARING_COMPANION_LAB/androidApp/build/outputs/apk/debug/androidApp-debug.apk` |
| Local evidence | `local/evidence/sha256/<sha256>` (gitignored) |
| Raw inventory / decode / decompile | `local/android/002-owned-android-static/` (gitignored) |
| APKTool output | `…/apktool/` |
| JADX output | `…/jadx/` |

Exact hash: see inventory / decode / decompile metadata (SHA-256
`084de19b5c925b427db3d53b8aa29b83ae2baa2c9a2142ffcb2d5f84c0992d40`).

## Pointers

- Plan: `plan.md`
- Working notes: `notes.md`
- Findings: `findings.md`
- Learning guides: `docs/android/m2-apk-inventory.md`,
  `docs/android/m2-apktool-smali.md`, `docs/android/m2-jadx-call-chain.md`

## Closure summary

Open — M2.2 JADX call-chain reconstruction documented; learner independent
assessment still developing (not claimed complete).
