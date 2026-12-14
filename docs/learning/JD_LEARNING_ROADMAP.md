# JD Learning Roadmap — Malware Analysis & Android Reverse Engineering

**Authoritative curriculum document**
**Role reference:** Malware Analysis & Android Reverse Engineering Researcher
**(C3iHub / NTIHAC Foundation style JD — learning map only; not an employment claim)**
**Baseline:** `535c3c2`
**Companion:** [MILESTONES.md](../roadmap/MILESTONES.md), [PROJECT_STATUS.md](../PROJECT_STATUS.md)

## How to read classifications

For each skill:

| Label | Meaning |
|-------|---------|
| **Impl** | Implemented in this Git repository |
| **Demo** | Practically demonstrated by the learner (teach-back / live) |
| **Partial** | Concepts partially understood; not interview-ready alone |
| **Plan** | Planned exercise / milestone |
| **Not** | Not covered yet |
| **Opt** | Optional / advanced |

**Hard rules**

- Tool installed ≠ Demo
- Cursor-generated script ≠ independent coding proficiency
- Reading a report ≠ completing an investigation
- Milestones ≠ years of professional experience
- Master’s / “3 years relevant experience” are **eligibility** criteria outside this repo

## Parallel workstreams

From **mid-M2 (M2.4+)**, tracks **D** and **E** run in parallel with A/B/C.
Do not postpone D/E until “all AppSec is done.”

Teaching format for every topic: explain → technical → analogy → exercise →
expected results → interview Qs → learner teach-back → correction.

---

## A. Android APK Analysis & Reverse Engineering

### Responsibilities / skills

| Item | Impl | Demo | Notes / plan |
|------|------|------|--------------|
| APK structure (ZIP/DEX/res/assets/lib) | Impl (inventory) | Demo (M2.0) | Case 002 |
| Manifest, permissions, components, exported | Partial (aapt/xmltree) | Partial | M2.3 matrix |
| JADX reverse engineering | Not | Not | M2.2 (tool may be installed) |
| APKTool + Smali/Baksmali | Not | Not | M2.1 |
| Obfuscation / packed / dynamic load | Not | Not | M3.1 |
| Auth, storage, crypto, ICC logic | Not | Not | M2.5 |
| Malicious behaviour framing | Not | Not | M3.2 (authorized samples) |
| Native libs / JNI investigation | Partial (enumerate `.so`) | Not | M3.0 |

### Essential skills checklist

| Skill | Status |
|-------|--------|
| APK + Android app architecture | Partial → strengthen M2.1–M2.3 |
| JADX, APKTool, Smali, Manifest | Plan |
| Components, permissions, intents, IPC | Plan |
| Java/Kotlin + ART behaviour | Partial (dev background) / RE Plan |

### Practical exercises

1. Inventory owned APK (done M2.0) — teach-back: inventory ≠ vuln
2. APKTool decode; trace `MainActivity` in Smali (M2.1)
3. JADX call chain correlated with Smali (M2.2)
4. Export/IPC matrix without elevating Claims (M2.3)

### Interview assessment

Blind APK structure questions; Smali opcode reading; exported vs vulnerability;
JADX trust limits.

### Expected deliverables (portfolio)

Static RE report with evidence IDs; component matrix; no false “confirmed” Claims.

---

## B. Dynamic Instrumentation & Frida

| Item | Impl | Demo | Plan |
|------|------|------|------|
| Frida Java.perform / Java.use hooks | hooks/ empty | Not | M2.4 |
| Args, returns, tracing | Not | Not | M2.4 |
| Native Frida (ARM/ARM64) | Not | Not | M3.0–M3.1 |
| Anti-debug / root / emulator / anti-instrumentation | Not | Not | M3.1 |
| TLS pinning / crypto runtime (authorized) | Not | Not | M2.6 |
| ADB, emulator, rooted lab device | Env docs | Partial (ops) | Ongoing |
| Reusable Frida scripts / automation | Not | Not | M2.4 + E |
| Objection | Not installed (env) | Not | Opt when useful |

### Practical exercises

Observe-only hook on owned app; DVIA/AndroGoat hook; native Interceptor on training `.so`.

### Interview assessment

Write a basic Frida hook live; explain what it proves vs cannot prove.

---

## C. Mobile Application Security

| Item | Impl | Demo | Plan |
|------|------|------|------|
| MASVS / MASTG structured assessment | Docs mention only | Not | M2.5 |
| Storage / authz / crypto / exposed components | Partial concepts | Not | M2.5 |
| MobSF, Burp, mitmproxy | Not in repo | Not | M2.5–M2.6 |
| WebView, deep links, IPC, intent handling | Partial (concepts) | Partial | M2.3–M2.5 |
| Network / suspicious endpoints / C2 framing | Not | Not | M2.6 / M3.2 |
| Reproducible PoC + technical report | Templates exist | Not for AppSec | M2.5+ |
| CERT-In field checklist | Docs only | N/A | Not “CERT ready” |

### Interview assessment

Map a finding to MASVS without inventing controls; lab-only traffic ethics.

---

## D. Advanced Malware Analysis & Reverse Engineering

**First-class parallel track from M2.4 / M3.0.**

| Item | Impl | Demo | Plan |
|------|------|------|------|
| Android malware behaviour analysis | Not | Not | M3.2 |
| JNI | Partial (interfaces in training app elsewhere) | Not | M3.0 |
| ELF format | Not | Not | M3.0 / M4.0 |
| ARM64 assembly | Not | Not | M3.0 |
| Ghidra | Missing on host (env) | Not | M3.0 |
| IDA Pro / radare2 concepts | Not | Not | Opt after Ghidra |
| Packing / obfuscation / anti-analysis | Not | Not | M3.1 |
| Dynamic loading | Not | Not | M3.1 |
| Persistence / process / filesystem | Not | Not | M3.2 |
| Memory / runtime-loaded code | Not | Not | Opt / later |
| C2 / suspicious network | Not | Not | M2.6 / M3.2 |
| Windows PE / x86-x64 | Not | Not | M4.1 |
| Correlate static + dynamic | Methodology | Not on malware | M3.2 |

### Preferred qualifications (aspirational — not claimed)

Banking trojans/spyware analysis experience; custom Frida/malware plugins;
publications — **Plan / Opt**, not Demo.

### Practical exercises

Ghidra on one `.so`; UnCrackable detection catalogue; authorized/synthetic malware
case with isolation SOP; ELF then PE case studies.

### Interview assessment

Explain one native function; identify packer indicators; describe C2 vs normal API.

---

## E. Automation, Tool Development & Research

**First-class parallel track from M2.0 / M2.4.**

| Item | Impl | Demo | Plan |
|------|------|------|------|
| Python automation | Impl (inventory, validate, hash) | Partial | Extend triage modules |
| Bash lab automation | Placeholder `scripts/shell/` | Partial | Serial/env guards |
| Frida JavaScript | Not | Not | M2.4 pack |
| APK triage pipeline | Impl (inventory stage) | Partial | Strings/components/certs stages |
| Sandbox workflow integration | Not | Not | Later |
| YARA / signatures / IOCs | Not | Not | M3.3 |
| Labelled datasets | Not | Not | M5.0 |
| FP/FN evaluation | Not | Not | M3.3 / M5.0 |
| Research reports / write-ups | Templates + cases | Partial | Portfolio reports |
| ML malware classification | Not | Not | Opt after labels+eval |
| Evidence/claim discipline | Impl | Demo (process) | Ongoing |

### Practical exercises

Extend inventory pipeline; Frida attach recipe; YARA+eval sheet; dataset card.

### Interview assessment

Design a triage pipeline; write a small Python extractor live; explain FP/FN.

---

## Expected JD deliverables → portfolio mapping

| JD deliverable | Portfolio path |
|----------------|----------------|
| APK malware/static analysis report | Cases + sanitised reports (after M2.2 / M3.2) |
| Frida scripts | `hooks/` (M2.4+) |
| Malicious functionality / C2 notes | M3.2 case (authorized) |
| Automated APK triage | `srew_android` growth (E) |
| Detection rules / IOCs | M3.3 |
| Datasets / reproducible workflows | M5.0 |
| Publications / prototypes | Optional; not required for M2 |

## Safety for malware exercises

Synthetic samples, deliberately vulnerable apps, or properly authorized samples
in **isolated** environments only. Never run unknown malware on daily-driver
devices. See [safety-and-scope.md](../safety-and-scope.md).

## Update rule

When a teach-back passes, update **Demo** here and the learner table in
[PROJECT_STATUS.md](../PROJECT_STATUS.md). When code lands, update **Impl**.
