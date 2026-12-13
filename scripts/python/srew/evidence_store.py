"""Content-addressed evidence storage under local/evidence/sha256/."""

from __future__ import annotations

import hashlib
import os
import tempfile
from pathlib import Path

from srew.paths import default_evidence_dir, ensure_within_root, resolve_existing_file

CHUNK_SIZE = 1024 * 1024


def sha256_file(path: Path) -> tuple[str, int]:
    """Stream-hash a file; return (hex_digest, size_bytes)."""
    digest = hashlib.sha256()
    size = 0
    with path.open("rb") as handle:
        while True:
            chunk = handle.read(CHUNK_SIZE)
            if not chunk:
                break
            digest.update(chunk)
            size += len(chunk)
    return digest.hexdigest(), size


def _sha256_path(path: Path) -> str:
    digest, _ = sha256_file(path)
    return digest


def store_evidence(
    source: str | Path,
    *,
    evidence_root: Path | None = None,
) -> dict:
    """Copy *source* into content-addressed storage.

    If an object with the same hash already exists, verifies byte identity and
    reuses it without overwriting. Divergent content at the same path raises.
    """
    source_path = resolve_existing_file(source)
    root = (evidence_root or default_evidence_dir()).resolve()
    root.mkdir(parents=True, exist_ok=True)

    digest, size = sha256_file(source_path)
    dest = ensure_within_root(root / digest, root)

    if dest.exists():
        if not dest.is_file():
            raise ValueError(f"Evidence path exists but is not a file: {dest}")
        if _sha256_path(dest) != digest:
            raise RuntimeError(
                f"Hash collision or corrupt evidence object at {dest}"
            )
        return {
            "sha256": digest,
            "size_bytes": size,
            "stored_path": str(dest),
            "source_path": str(source_path),
            "reused": True,
        }

    fd, tmp_name = tempfile.mkstemp(prefix=f".{digest}.", dir=str(root))
    tmp_path = Path(tmp_name)
    replaced = False
    try:
        with os.fdopen(fd, "wb") as out, source_path.open("rb") as inp:
            while True:
                chunk = inp.read(CHUNK_SIZE)
                if not chunk:
                    break
                out.write(chunk)
        if _sha256_path(tmp_path) != digest:
            raise RuntimeError("Integrity check failed after evidence copy")

        try:
            os.link(tmp_path, dest)
            replaced = True
        except FileExistsError:
            if _sha256_path(dest) != digest:
                raise RuntimeError(f"Concurrent evidence conflict at {dest}")
            replaced = True
        except OSError:
            if dest.exists():
                if _sha256_path(dest) != digest:
                    raise RuntimeError(f"Concurrent evidence conflict at {dest}")
                replaced = True
            else:
                os.replace(tmp_path, dest)
                replaced = True
                tmp_path = Path()  # moved away
    finally:
        if tmp_path != Path() and tmp_path.exists():
            tmp_path.unlink(missing_ok=True)

    return {
        "sha256": digest,
        "size_bytes": size,
        "stored_path": str(dest),
        "source_path": str(source_path),
        "reused": False,
    }


def reject_traversal(candidate: str | Path, evidence_root: Path | None = None) -> None:
    """Raise if candidate would escape the evidence root."""
    root = (evidence_root or default_evidence_dir()).resolve()
    ensure_within_root(Path(candidate), root)
