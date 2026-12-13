# CERT-In RVDCP field checklist mapping (documentation only)

This is a **manual checklist** aligning workbench objects to CERT-In’s Responsible
Vulnerability Disclosure and Coordination Policy (RVDCP) expected / preferred
report details. It does **not** submit reports, contact vendors, or assign
CIVN/CVE identifiers.

Reference: https://www.cert-in.org.in/RVDCP.jsp

**Checklist completeness ≠ CERT-In submission readiness or publication success.**

## Coverage legend

| Tag | Meaning |
|-----|---------|
| Fully represented | First-class schema field(s) exist |
| Partially represented | Capturable via related objects / free text |
| Not yet represented | No dedicated field; deferred |
| Manual process | Requires human workflow outside automation |

## Required-oriented details (RVDCP §3)

| RVDCP detail | Representation | Coverage |
|--------------|----------------|----------|
| Product(s) affected | `AffectedProduct.product` (+ case array) | Fully represented |
| Exact software version or model | `AffectedProduct.version` / `build` | Fully represented |
| Vendor details | `AffectedProduct.vendor` | Fully represented |
| Vulnerability description | `Claim.statement` | Fully represented |
| Concise reproduction steps | `ReproductionPackage.steps` | Fully represented |
| Supporting evidence (PoC, samples, screenshots, etc.) | `Evidence` via `reproduction_package.evidence_ids` | Fully represented (refs/hashes; not auto-PoC) |
| Impact of exploitation | `Claim.impact` | Fully represented |

## Preferred / additional details (RVDCP §3)

| RVDCP detail | Representation | Coverage |
|--------------|----------------|----------|
| Other products/versions likely affected | Additional `AffectedProduct` rows + notes; Claim has singular product ref | Partially represented |
| How the vulnerability was discovered | `DisclosureCase.discovery_methodology` | Fully represented (optional field) |
| Tools used for discovering | `DisclosureCase.tools_used` + `Environment.tools` | Fully represented (optional) / Partially via Environment |
| Information on any known exploit | `DisclosureCase.known_exploit_status` | Fully represented (optional enum) |
| Time constraints for going public | `DisclosureCase.publication_time_constraints` | Fully represented (optional) |
| Already reported to vendor/agency or plan to | `DisclosureCase.prior_disclosure_history` + `duplicate_assessment` + events | Fully represented (optional) / Manual process |
| Reporter wants anonymity during coordination | `DisclosureCase.anonymity_preference` | Fully represented (optional; no PII required) |
| Reporter wants mention in vulnerability note | `DisclosureCase.credit_preference` | Fully represented (optional) |

## Process expectations (manual)

| Expectation | Workbench support | Coverage |
|-------------|-------------------|----------|
| Reproducible on latest/supported version | Analyst attestation in repro + product version | Manual process |
| Not previously known | `duplicate_assessment` | Manual process |
| Coordination timeline (~120-day endeavour) | `DisclosureCase.events` / state | Partially represented |
| External CIVN/CVE | `ExternalIdentifier` pending→assigned | Fully represented (external assignment only) |

## Authz gate before third-party CVD

Use `Case.authz_profile` (see ADR-0010):

- `training_lab` — no `disclosure_cases`
- `owned_assessment` — owned/controlled assets; ownership attested in Scope
- `third_party_cvd` — written authorisation, targets, and boundaries required for disclosure

## Explicit non-goals

- No CERT-In portal automation
- No vendor email automation
- No CVE/CIVN reservation or prediction
- No claim that optional fields make a package submission-ready
