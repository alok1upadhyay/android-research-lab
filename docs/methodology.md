# Research Methodology

A practical lifecycle for Android reverse engineering and mobile application
security research. Treat each stage as producing a concrete artefact. A scanner
match or a single observed method call is not automatically a confirmed finding.

## Lifecycle

```text
Objective → Scope → Hypothesis → Plan → Environment
  → Static Analysis → Dynamic Analysis → Evidence Correlation
  → Findings → Report → Closure
```

### 1. Objective

Define the research question in one or two sentences.

**Produces:** case objective in `cases/<id>/README.md`.

### 2. Scope

State what is authorised, which builds or packages are in scope, and what is
explicitly out of scope (for example production backends or customer accounts).

**Produces:** scope and authorisation notes in the case README.

### 3. Hypothesis

Write falsifiable hypotheses (“If X is true, we should observe Y in code or at
runtime”). Prefer a small number of focused hypotheses over a vague wishlist.

**Produces:** hypotheses section in `plan.md`.

### 4. Plan

List the methods and tools you intend to use, in order, and what would confirm
or refute each hypothesis.

**Produces:** `plan.md`.

### 5. Environment

Record host OS, AVD or device serial, Android version, ABI and tool versions
used for this case. Verify the device serial before every dynamic session.

**Produces:** environment block in `notes.md` (and optional dump under `local/`).

### 6. Static analysis

Inspect package metadata, manifest, resources, decompiled Java/Kotlin and Smali
as needed. Trace call paths for behaviours that matter to the hypotheses.

**Produces:** static observations in `notes.md`; decoded trees only under `local/`.

### 7. Dynamic analysis

Run the app in a controlled lab. Observe logcat, filesystem, process behaviour,
network metadata and instrumentation hooks. Prefer observe-only hooks first.

**Produces:** dynamic observations in `notes.md`; raw logs under `local/logs/`.

### 8. Evidence correlation

Compare static and dynamic evidence. Note agreements, contradictions and gaps.

**Produces:** correlation notes; evidence index (paths relative to `local/`).

### 9. Findings

For each candidate finding, record impact, attacker prerequisites, confidence
and false-positive considerations. Separate “lead” from “confirmed”.

**Produces:** `findings.md`.

### 10. Report

When a shareable write-up is required, draft from
`reports/templates/investigation-report.md`. Redact secrets and personal data.

**Produces:** sanitised report (commit only after review).

### 11. Closure

Mark the case status, summarise residual risk or open questions, and note
follow-ups. Archive or delete raw material according to your retention rules.

**Produces:** closure section in the case README.

## Script standards (summary)

Reusable Bash, Python and Frida scripts follow the conventions in the root
`README.md`. Exploratory one-off commands may live only in case notes; promote
them into `scripts/` or `hooks/` only when they are worth maintaining.
