# Safety and Scope

## Authorised testing only

- Analyse only applications, devices and networks you are permitted to examine.
- Prefer written scope when working on third-party or production-related software.
- Do not use discovered credentials, tokens or keys to access live accounts or
  services unless that access is explicitly authorised for the engagement.

## Safe emulator and training environments

- Prefer isolated emulators or dedicated lab devices for unknown packages.
- Snapshot lab environments before risky installs when practical.
- Keep lab traffic off personal and production networks when analysing
  untrusted samples.
- Use owned applications or intentionally vulnerable training apps for learning.

## Handling potentially malicious samples

- Treat unknown APKs as untrusted until proven otherwise.
- Store samples under `local/samples/`; never commit them to Git.
- Avoid opening untrusted packages on your daily-driver profile without isolation.
- Disable unnecessary sensors and accounts on lab images.
- Record SHA-256 (and other hashes as needed) before and after major handling
  steps so integrity can be checked later.

## Sensitive-data protection

- Do not commit credentials, API tokens, private keys, keystores or session files.
- Redact personal information, customer data and secrets from notes before
  sharing or committing.
- Prefer hashes and structural descriptions over raw secret values in reports.
- Keep unredacted material under ignored paths such as `local/`.
- Follow the SecretCandidate ladder (ADR-0006): raw bytes → typed candidate →
  static authenticity only → exposure context → separate human-confirmed Claim.
- Do not validate third-party credentials against live services.
- Observation/Claim text and SecretCandidate previews must use redacted forms
  and evidence references — never raw secret values.

## Evidence integrity

- Identify samples with cryptographic hashes (at minimum SHA-256).
- Record tool names and versions used to produce each major artefact.
- Prefer append-only notes; if you correct an error, note the correction rather
  than silently rewriting history in shared reports.
- Separate raw evidence (`local/`) from conclusions (case Markdown).

## Responsible reporting

- Distinguishing a heuristic lead from a confirmed issue is mandatory.
- Include impact, prerequisites, confidence and limitations.
- Do not publish exploit details or sensitive data without an appropriate
  disclosure path and authorisation.
- Coordinate with the asset owner before public discussion of real findings.
