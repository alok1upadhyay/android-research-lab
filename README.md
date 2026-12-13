# Android Research Lab

Generic workspace for Android reverse engineering, mobile application security
research, malware-analysis learning and technical reporting.

This repository holds reusable methodology, scripts, instrumentation hooks,
case templates and sanitised reports. Working samples, decoded trees and raw
evidence stay under `local/` and are excluded from Git.

## Scope

In scope:

- Static analysis of Android application packages (APK/AAB) you are authorised to study
- Dynamic analysis on emulators or dedicated lab devices
- Smali/DEX review, Frida instrumentation and related automation
- Structured note-taking, evidence correlation and technical reporting
- Controlled exercises against owned apps or intentionally vulnerable training apps

Out of scope by default:

- Unauthorised testing of production systems or third-party accounts
- Collecting or retaining personal data beyond what a case explicitly requires
- Committing binaries, secrets or unredacted evidence to Git

## Tool categories

| Category | Typical tools |
|----------|----------------|
| Platform | Android SDK, ADB, emulator / AVD |
| Static | JADX, APKTool, strings / resource inspection |
| Dynamic | ADB, Logcat, Frida |
| Native (optional) | Ghidra, related disassemblers |
| Automation | Python, Bash |
| Detection / triage (optional) | YARA, MobSF, Objection |

Record exact versions used for each case. See `docs/environment.md`.

## Directory structure

```text
docs/                 Methodology, safety and environment notes
cases/                One directory per investigation
cases/_template/      Copy this when starting a new case
scripts/python/       Reusable Python utilities
scripts/shell/        Reusable shell helpers
hooks/                Reusable Frida scripts (observe-only by default)
reports/templates/    Report skeletons
tests/fixtures/       Harmless fixtures for script tests
local/                Samples, decoded output, logs (not committed)
```

## Starting a research case

1. Confirm authorisation and write the objective in a new case folder.
2. Copy `cases/_template/` to `cases/NNN-short-name/`.
3. Fill `README.md` (objective, scope, authorisation) and `plan.md`.
4. Place samples only under `local/` (for example `local/samples/`).
5. Record SHA-256 and tool versions in the case notes — not the binary in Git.
6. Work through static and dynamic analysis; keep raw output in `local/`.
7. Record findings with confidence and false-positive notes in `findings.md`.
8. If sharing externally, draft from `reports/templates/investigation-report.md`
   and redact before commit or distribution.

## Safety and authorisation

- Analyse only samples and systems you are permitted to examine.
- Prefer emulators and isolated lab networks for unknown or malicious packages.
- Treat scanner output as leads, not proof.
- Protect credentials, tokens and personal information; never commit them.
- Preserve evidence integrity (hashes, timestamps, tool versions).

Details: `docs/safety-and-scope.md` and `docs/methodology.md`.

## Script development conventions

### Bash (`scripts/shell/`)

- Use a shebang (`#!/usr/bin/env bash`).
- Prefer `set -euo pipefail` for non-interactive utilities.
- Validate inputs; fail with clear messages.
- Quote paths; avoid `eval`.
- Do not delete or overwrite user data without an explicit confirmation flag.

### Python (`scripts/python/`)

- Prefer type annotations and an explicit CLI (`argparse` or equivalent).
- Validate paths and inputs before reading or writing.
- Use logging instead of ad-hoc prints for reusable tools.
- Handle errors without swallowing them silently.
- Add unit tests under `tests/` for non-trivial reusable logic.

### Frida JavaScript (`hooks/`)

- State target assumptions (package, Android version, architecture) in comments.
- Default to observe-only hooks that call through to the original implementation.
- Document method names and overloads being hooked.
- Never hard-code secrets, tokens or personal data.
- Use only on authorised targets in a lab environment.

## Changelog

See `CHANGELOG.md`.
