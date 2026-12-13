"""Redaction helpers for secret-like values in observations and reports.

Raw secret material belongs only in gitignored evidence stores. Observation
statements, Claim statements/notes/impact/prerequisites, and SecretCandidate
previews must use redacted forms and evidence references.

These patterns are heuristic detection aids for fail-closed validation — not a
comprehensive secret scanner. Known false negatives include novel token formats,
obfuscated encodings, and values without assignment cues. Known false positives
may include long educational examples that resemble assignment syntax.
"""

from __future__ import annotations

import re
from typing import Any

# Explicit markers only — bare ellipsis is not proof of redaction.
_REDACTION_MARKER_RE = re.compile(r"\[?\s*REDACTED\s*\]?", re.IGNORECASE)

# Heuristic patterns for values that must not appear in ordinary text fields.
_UNREDACTED_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(
        r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----",
        re.IGNORECASE,
    ),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(
        r"(?i)\b(?:api[_-]?key|access[_-]?token|password|secret(?:_hex)?)\s*[=:]\s*"
        r"['\"]?[A-Za-z0-9_\-/+=]{6,}['\"]?"
    ),
    re.compile(r"(?i)\bBearer\s+[A-Za-z0-9\-._~+/]+=*\b"),
    # GitHub-like personal access tokens (synthetic prefix only).
    re.compile(r"\bghp_[A-Za-z0-9]{20,}\b"),
    # Slack-like bot tokens (synthetic shape).
    re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b"),
    # JWT-like three base64url segments.
    re.compile(
        r"\beyJ[A-Za-z0-9_-]+\.eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\b"
    ),
)


class RedactionFailed(Exception):
    """Raised when a document violates redaction policy."""


def looks_redacted(preview: str) -> bool:
    """Return True only when an explicit REDACTED marker is present."""
    return bool(_REDACTION_MARKER_RE.search(preview or ""))


def find_unredacted_secrets(text: str) -> list[str]:
    """Return opaque pattern labels for secret-like material found in text.

    Labels never include the matched value.
    """
    hits: list[str] = []
    for index, pattern in enumerate(_UNREDACTED_PATTERNS):
        if pattern.search(text or ""):
            hits.append(f"pattern_{index}")
    return hits


def redact_preview(value: str, *, keep_prefix: int = 4) -> str:
    """Build a display preview that never echoes the full raw value."""
    if not value:
        return "REDACTED"
    prefix = value[:keep_prefix] if len(value) > keep_prefix else ""
    return f"{prefix}…REDACTED"


def assert_text_redacted(text: str, *, field_name: str) -> None:
    hits = find_unredacted_secrets(text)
    if hits:
        raise RedactionFailed(
            f"{field_name} appears to contain unredacted secret-like material"
        )


def validate_secret_candidate_redaction(candidate: dict[str, Any]) -> None:
    preview = str(candidate.get("redacted_preview") or "")
    if not looks_redacted(preview):
        raise RedactionFailed(
            f"secret_candidate {candidate.get('secret_candidate_id')!r} "
            "redacted_preview must include an explicit REDACTED marker"
        )
    assert_text_redacted(
        preview,
        field_name=(
            f"secret_candidate {candidate.get('secret_candidate_id')!r} "
            "redacted_preview"
        ),
    )
    for field in ("notes", "exposure_context", "authenticity_method"):
        value = candidate.get(field)
        if value:
            assert_text_redacted(
                str(value),
                field_name=(
                    f"secret_candidate {candidate.get('secret_candidate_id')!r} "
                    f"{field}"
                ),
            )
