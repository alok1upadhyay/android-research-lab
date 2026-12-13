# Plan

## Hypotheses

1. If the owned debug artifact is unchanged, repeated SHA-256 computations yield the same digest.
2. Environment recording can complete even when optional tools are absent (not applicable on this host for JADX/Frida/Ollama — all present).

## Methods

| Step | Method | Tool | Expected artefact |
|------|--------|------|-------------------|
| 1 | Hash owned debug artifact | `hash_sample.py --store` | `metadata/artifact-hash.json` + evidence object |
| 2 | Record environment | `record_env.py` | `metadata/environment.json` |
| 3 | Validate scope/case | `validate_scope.py` / `validate_case.py` | exit 0 |

## Success criteria

- [x] Stable SHA-256 recorded
- [x] Environment metadata recorded without secrets
- [x] Case/scope JSON validate
- [ ] No vulnerability claims invented

## Non-goals

- JADX/APKTool automation
- Frida hooks
- Security findings
