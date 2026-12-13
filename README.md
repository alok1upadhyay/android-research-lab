# Security Research Workbench

Generic, evidence-driven workspace for security research engineering.

**Long-term shape:** target-agnostic core + platform adapters + tool adapters +
standards knowledge + evidence/claim lifecycle + optional AI review.

**Android is the first adapter / proving ground**, not the architectural boundary.
The repository directory is still named `android-research-lab` for continuity.

Working samples, decoded trees and raw evidence stay under `local/` (Git-ignored).

## M1 capabilities (current)

- JSON Schemas (`schema_version` **1.0.0**) for Scope, Artifact, Environment,
  Evidence, Observation, Claim, and Case
- `hash_sample.py` — streaming SHA-256; optional content-addressed store
- `record_env.py` — OS/Python/tool versions (no secrets)
- `validate_scope.py` — fail-closed M1 capabilities
- `validate_case.py` — schema + human confirmation rules for `confirmed` claims
- Case `001-owned-android-inventory` — owned training APK identity only

## M1 limitations

- No JADX/Frida/MobSF automation
- No workflow orchestrator / DAG
- No AI review
- No dynamic or network capabilities in Scope
- No corroboration engine

## Setup

```bash
cd /path/to/android-research-lab
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## Run tests

```bash
.venv/bin/pytest
```

## Example commands

```bash
.venv/bin/python scripts/python/hash_sample.py /path/to/artifact
.venv/bin/python scripts/python/hash_sample.py --store /path/to/artifact
.venv/bin/python scripts/python/record_env.py
.venv/bin/python scripts/python/validate_scope.py cases/001-owned-android-inventory/metadata/scope.json
.venv/bin/python scripts/python/validate_case.py cases/001-owned-android-inventory/metadata/case.json
```

## Directory structure

```text
docs/                 Methodology, safety, environment, ADRs
schemas/              JSON Schema contracts (core)
scripts/python/       M1 utilities + srew package
cases/                Investigations
cases/_template/      Copy for new cases
reports/templates/    Report skeleton
tests/                pytest suite
local/                Samples and evidence (not committed)
hooks/                Future Frida scripts (not a Python package named frida)
```

## Safety

- Analyse only authorised targets.
- Prefer lab/emulator environments for untrusted samples.
- Scanner or AI output is never automatic confirmation.
- See `docs/safety-and-scope.md` and `docs/adr/`.

## Sibling repositories

- Owned training app: `hearing-companion-lab` (do not absorb)
- Target-specific research: keep separate; do not merge proprietary artefacts here
