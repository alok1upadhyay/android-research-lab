# JSON Schemas — versioning strategy

Every document validated by this workbench MUST include a pinned
`schema_version` (AuthzProfile is the exception: it is a string enum).

## Rules

1. **Pin meaning:** `schema_version` identifies the contract that applied when the
   document was written. Historical cases keep their written version.
2. **No silent reinterpretation:** validators for version `N` MUST NOT accept a
   document that declares a different `schema_version` unless an explicit
   migration tool rewrites the document.
3. **Additive changes:** backward-compatible field additions require a new minor
   version (`1.1.0`) and dual support only via explicit migration or multi-version
   validators — not by loosening old documents in place.
4. **Breaking changes:** require a new major version (`2.0.0`) and a migration note
   in an ADR.

## Current family

| Schema | Version | Notes |
|--------|---------|-------|
| Scope, Artifact, Environment, Evidence, Observation | 1.0.0 | M1 |
| Claim, Case | 1.1.0 | M1.5 confirmation refs + collections |
| AuthzProfile, AffectedProduct, ReproductionPackage, SeverityAssessment, DisclosureCase, ExternalIdentifier, SecretCandidate | 1.0.0 | M1.5 foundations |

Core schemas remain platform-neutral. Android-specific tooling belongs in adapters,
not required core fields.
