# Implementation Roadmap — Milestones

**Authoritative**
**Aligned with:** [JD_LEARNING_ROADMAP.md](../learning/JD_LEARNING_ROADMAP.md)
**Baseline:** `535c3c2`

## Sequencing rule

Tracks **A / B / C** continue through M2.x.
Tracks **D** (advanced malware / binary) and **E** (automation / research) run as
**parallel workstreams from mid-M2** (from M2.4 onward), not only after AppSec.

One owned APK cannot cover the entire JD. Use owned apps, OWASP training apps,
and **authorized / synthetic** malware samples in isolated labs only.

## Completed

### M1 — Evidence & Scope Spine (`0a7599d`)

| Field | Content |
|-------|---------|
| Objective | Fail-closed scope, evidence hashing, core schemas |
| Learning | Evidence ≠ claim |
| Deliverable | Schemas + hash/env/validate + case 001 |
| Verification | pytest; validate_case/scope |
| JD map | E (evidence discipline), methodology |
| Dependencies | None |

### M1.5 — Disclosure Foundations (`68d4f19`)

| Field | Content |
|-------|---------|
| Objective | Confirmation gate, disclosure models, SecretCandidate |
| Learning | corroborated ≠ confirmed; no provisional CVEs |
| Deliverable | Claim/Case 1.1.0 + M1.5 schemas + ADRs 0006–0010 |
| Verification | pytest (incl. disclosure fixtures) |
| JD map | C/E reporting & disclosure hygiene |
| Dependencies | M1 |

### M2.0 — Android APK Inventory (`535c3c2`)

| Field | Content |
|-------|---------|
| Objective | Structural APK inventory without extraction |
| Learning | APK/ZIP, DEX, signing, inventory ≠ vuln |
| Deliverable | `srew_android.apk_inventory` + case 002 + guide |
| Verification | 70 tests; SHA recompute |
| JD map | A (structure), E (triage automation start) |
| Dependencies | M1 |

## Next (authorized only after docs freeze commit)

### M2.1 — APKTool & Smali

| Field | Content |
|-------|---------|
| Objective | Decode APK; read/trace Smali for one flow |
| Learning | Smali opcodes; static RE teach-back |
| Deliverable | Local decode under `local/`; static notes; optional helper docs |
| Verification | Oral Smali explain + written call notes |
| JD map | **A** |
| Dependencies | M2.0 |
| Parallel D/E | Light E: script to wrap apktool invoke (optional) |

### M2.2 — JADX & Call Chains

| Field | Content |
|-------|---------|
| Objective | Decompile and trace Java/Kotlin call chains |
| Learning | Correlate JADX ↔ Smali |
| Deliverable | Call-chain write-up with evidence IDs |
| Verification | Teach-back: validate decompiler vs Smali |
| JD map | **A** |
| Dependencies | M2.1 |

### M2.3 — Components & IPC

| Field | Content |
|-------|---------|
| Objective | Component/export/intent matrix from merged manifest |
| Learning | exported ≠ vulnerability |
| Deliverable | Component matrix in case notes |
| Verification | No false vuln Claims from export alone |
| JD map | **A + C** |
| Dependencies | M2.2 |

### M2.4 — Frida & Dynamic Instrumentation *(D/E parallel starts)*

| Field | Content |
|-------|---------|
| Objective | Observe-first Frida hooks on owned/training app |
| Learning | Java.perform; args/returns; what hooks prove |
| Deliverable | `hooks/` pack v0 + runtime notes |
| Verification | Live hook demo + teach-back |
| JD map | **B + E** |
| Dependencies | M2.0; lab device/emulator |
| Parallel D | Enumerate native `.so` + JNI map (inventory → Ghidra prep) |
| Parallel E | Reusable hook scripts; Bash serial guards |

### M2.5 — Mobile Security Assessment (MASVS subset)

| Field | Content |
|-------|---------|
| Objective | Structured assessment on owned + DVIA/AndroGoat |
| Learning | MASVS/MASTG mapping without inventing controls |
| Deliverable | Assessment workbook + evidence |
| Verification | Reproducible test cases |
| JD map | **C + B** |
| Dependencies | M2.4 |

### M2.6 — Network & TLS Lab

| Field | Content |
|-------|---------|
| Objective | Scoped proxy/pinning lab (authorized only) |
| Learning | Traffic vs C2 framing; pinning analysis limits |
| Deliverable | Network notes + tool versions |
| Verification | Lab-only capture; no unauthorized targets |
| JD map | **B + C** (+ D behaviour framing) |
| Dependencies | M2.5 |
| Parallel E | IOC extraction from lab traffic (domains/IPs) |

## Mid/late track (parallel D & E)

### M3.0 — Native / JNI / ELF / Ghidra

| Field | Content |
|-------|---------|
| Objective | One native function explained end-to-end |
| Learning | ARM64 basics; ELF; JNI boundaries |
| Deliverable | Native function card + Ghidra project notes (local) |
| Verification | Oral walkthrough of one function |
| JD map | **D + A** |
| Dependencies | M2.4 native inventory |
| Parallel E | Strings/exports automation around `.so` |

### M3.1 — Anti-analysis & dynamic load

| Field | Content |
|-------|---------|
| Objective | Catalogue detections on UnCrackable-class apps |
| Learning | Packing/obfuscation indicators; observe-first bypass ethics |
| Deliverable | Detection inventory |
| Verification | Scoped lab only |
| JD map | **B + D** |
| Dependencies | M2.4, M3.0 |

### M3.2 — Authorized malware behaviour case

| Field | Content |
|-------|---------|
| Objective | Behaviour timeline + IOC sheet on authorized/synthetic sample |
| Learning | Persistence, process, C2 indicators; isolation SOP |
| Deliverable | Malware behaviour report (sanitised) |
| Verification | No wild malware on daily driver; evidence hashes |
| JD map | **D + C + E** |
| Dependencies | Safety SOP; M3.0–M3.1 |

### M3.3 — YARA, IOCs, detection evaluation

| Field | Content |
|-------|---------|
| Objective | Rules + FP/FN table on labelled mini-set |
| Learning | Detection engineering discipline |
| Deliverable | YARA rules + eval notes |
| Verification | Held-out samples; documented FPs |
| JD map | **E + D** |
| Dependencies | M3.2 corpus beginnings |

### M4.0 — Linux ELF standalone

| Field | Content |
|-------|---------|
| Objective | Non-APK ELF case study |
| JD map | **D** |
| Dependencies | M3.0 |

### M4.1 — Windows PE / x86-x64 foundations

| Field | Content |
|-------|---------|
| Objective | PE triage + one Ghidra function |
| JD map | **D** |
| Dependencies | M4.0 |

### M5.0 — Datasets & research engineering

| Field | Content |
|-------|---------|
| Objective | Reproducible experiment pack + dataset card |
| JD map | **E** |
| Dependencies | M3.3 |

### M5.x — ML classification (optional)

| Field | Content |
|-------|---------|
| Objective | Baseline classifier **only after** labels + eval criteria |
| JD map | **E** (optional/advanced) |
| Dependencies | M5.0 |

## Explicitly deferred (not milestones yet)

- OSINT collectors (see ADR-0011)
- AI review productization (ADR-0005)
- MobSF-as-core; DAG orchestrator; DB case store

## Collaboration rule

Before every implementation task: cite current commit, read
[PROJECT_STATUS.md](../PROJECT_STATUS.md), cite relevant ADRs, and state exact
authorization. Git is the durable source of truth.
