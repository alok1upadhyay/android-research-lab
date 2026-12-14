"""Output path helpers for the Android adapter (local/, case metadata)."""

from __future__ import annotations

from pathlib import Path

from srew.paths import ensure_within_root, repo_root


def android_local_root(case_id: str = "002-owned-android-static") -> Path:
    """Return gitignored local/android/<case_id>/ under the repo."""
    root = repo_root() / "local" / "android" / case_id
    root.mkdir(parents=True, exist_ok=True)
    return root


def ensure_under_android_local(path: Path, case_id: str) -> Path:
    approved = (repo_root() / "local" / "android" / case_id).resolve()
    approved.mkdir(parents=True, exist_ok=True)
    return ensure_within_root(path, approved)


def sanitize_path_for_commit(path: str | Path) -> str:
    """Replace known host roots with portable placeholders."""
    text = str(path)
    markers = (
        ("/Users/thiink-alok/hearing-companion-lab", "$HEARING_COMPANION_LAB"),
        ("/Users/thiink-alok/Projects/android-research-lab", "$ANDROID_RESEARCH_LAB"),
    )
    home = str(Path.home())
    for absolute, placeholder in markers:
        if absolute in text:
            text = text.replace(absolute, placeholder)
    # Generic home scrub for residual absolute paths under the operator home.
    if home and home in text and not text.startswith("$"):
        text = text.replace(home, "$HOME")
    return text
