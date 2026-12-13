"""Repository path helpers and safe path resolution."""

from __future__ import annotations

from pathlib import Path


def repo_root() -> Path:
    """Return the workbench repository root (…/android-research-lab)."""
    # scripts/python/srew/paths.py -> parents[3] == repo root
    return Path(__file__).resolve().parents[3]


def schemas_dir() -> Path:
    return repo_root() / "schemas"


def default_evidence_dir() -> Path:
    return repo_root() / "local" / "evidence" / "sha256"


def resolve_existing_file(path: str | Path) -> Path:
    """Resolve a path to an existing regular file (symlinks followed)."""
    raw = Path(path).expanduser()
    if not raw.exists():
        raise FileNotFoundError(f"Path does not exist: {path}")
    resolved = raw.resolve(strict=True)
    if not resolved.is_file():
        raise ValueError(f"Not a regular file: {path}")
    return resolved


def ensure_within_root(path: Path, root: Path) -> Path:
    """Ensure *path* resolves inside *root*; raise ValueError otherwise."""
    root_resolved = root.resolve()
    path_resolved = path.resolve()
    try:
        path_resolved.relative_to(root_resolved)
    except ValueError as exc:
        raise ValueError(
            f"Path escapes approved root {root_resolved}: {path}"
        ) from exc
    return path_resolved
