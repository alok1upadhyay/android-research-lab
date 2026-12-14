# Security Research Workbench

Generic, evidence-driven workspace for security research engineering.

**Long-term shape:** target-agnostic core + platform adapters + tool adapters +
standards knowledge + evidence/claim lifecycle + optional AI review.

**Android is the first adapter / proving ground**, not the architectural boundary.
The repository directory is still named `android-research-lab` for continuity.

Working samples, decoded trees and raw evidence stay under `local/` (Git-ignored).

## Authoritative documentation

| Document | Purpose |
|----------|---------|
| [docs/PROJECT_CHARTER.md](docs/PROJECT_CHARTER.md) | What we are building and why |
| [docs/PROJECT_STATUS.md](docs/PROJECT_STATUS.md) | Verified Git state and capability status |
| [docs/roadmap/MILESTONES.md](docs/roadmap/MILESTONES.md) | Implementation roadmap (A–E aligned) |
| [docs/learning/JD_LEARNING_ROADMAP.md](docs/learning/JD_LEARNING_ROADMAP.md) | Professional learning curriculum A–E |
| [docs/adr/README.md](docs/adr/README.md) | Architecture decision index |
| [docs/methodology.md](docs/methodology.md) | Investigation lifecycle |
| [docs/safety-and-scope.md](docs/safety-and-scope.md) | Safety defaults |

**Collaboration rule:** Before implementation tasks, identify the current commit,
read project status, cite relevant ADRs, and state exact authorization.
Git is the durable source of truth.

## M2.2 (current — JADX / call-chain; uncommitted until review)

- `scripts/python/srew_android/jadx_decompile.py` — JADX decompile into
  gitignored `local/android/<case>/jadx/` (no silent overwrite; accepts
  non-zero exit when Java sources were produced)
- Case `002` User Profile load/save reconstruction notes
- Learning guide: `docs/android/m2-jadx-call-chain.md`

## M2.1 (APKTool / Smali)

Baseline commit: `cb85cd3`

- `scripts/python/srew_android/apktool_decode.py` — APKTool decode into
  gitignored `local/android/<case>/apktool/` (no silent overwrite)
- Case `002` decode metadata + Smali notes
- Learning guide: `docs/android/m2-apktool-smali.md`

## M2.0 (Android APK inventory)

Baseline commit: `535c3c2`

- `scripts/python/srew_android/apk_inventory.py` — APK ZIP inventory + optional
  aapt/apksigner metadata (outputs under gitignored `local/android/`)
- Case `002-owned-android-static` — owned debug APK structural inventory
- Learning guide: `docs/android/m2-apk-inventory.md`

## M1 / M1.5 capabilities

- JSON Schemas for Scope, Artifact, Environment, Evidence, Observation, Claim,
  Case, AuthzProfile, AffectedProduct, ReproductionPackage, SeverityAssessment,
  DisclosureCase, ExternalIdentifier, and SecretCandidate
- Case/Claim family **1.1.0** — `confirmed` requires human confirmation, evidence,
  impact, prerequisites, plus product / repro / severity references
- SecretCandidate ladder + redaction policy (no live credential validation)
- DisclosureCase lifecycle with ExternalIdentifier `pending`/`assigned`
- CERT-In RVDCP field checklist mapping (documentation only)
- `hash_sample.py` — streaming SHA-256; optional content-addressed store
- `record_env.py` — OS/Python/tool versions (no secrets)
- `validate_scope.py` — fail-closed M1 capabilities
- `validate_case.py` — schema + confirmation + disclosure foundation rules
- Case `001-owned-android-inventory` — owned training APK identity only

## Limitations

- No Frida/MobSF automation (APKTool + JADX wrappers present; no rebuild)
- No secret scanners or live credential checks (redaction is heuristic)
- No CVSS arithmetic validation (vector/score/label consistency not verified)
- No vendor / CERT-In submission automation
- No CVE/CIVN generation or prediction
- No workflow orchestrator / DAG
- No AI review; no OSINT collectors (OSINT architecture: [ADR-0011](docs/adr/ADR-0011-osint-capability-pack.md); implementation deferred)
- Schemas and tests passing does **not** mean disclosure readiness or publication
- Learning roadmap progress ≠ professional experience claims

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
docs/                 Charter, status, methodology, safety, ADRs, policy, learning, roadmap
schemas/              JSON Schema contracts (core)
scripts/python/       Utilities + srew package
cases/                Investigations
cases/_template/      Copy for new cases
reports/templates/    Report skeleton
tests/                pytest suite + synthetic fixtures
local/                Samples and evidence (not committed)
hooks/                Future Frida scripts (not a Python package named frida)
```

## Safety

- Analyse only authorised targets.
- Prefer lab/emulator environments for untrusted samples.
- Scanner or AI output is never automatic confirmation.
- SecretCandidate is not a Claim; raw secrets stay out of observations/reports.
- See `docs/safety-and-scope.md`, `docs/adr/`, and `docs/policy/`.

## Sibling repositories

- Owned training app: `hearing-companion-lab` (do not absorb)
- Target-specific research: keep separate; do not merge proprietary artefacts here
