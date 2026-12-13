"""Tests for hashing and content-addressed evidence storage."""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from srew.evidence_store import sha256_file, store_evidence
from srew.paths import ensure_within_root, resolve_existing_file


def test_identical_files_same_hash(tmp_path: Path) -> None:
    a = tmp_path / "a.bin"
    b = tmp_path / "b.bin"
    payload = b"srew-m1-identical\n"
    a.write_bytes(payload)
    b.write_bytes(payload)
    assert sha256_file(a)[0] == sha256_file(b)[0]


def test_different_files_different_hash(tmp_path: Path) -> None:
    a = tmp_path / "a.bin"
    b = tmp_path / "b.bin"
    a.write_bytes(b"one")
    b.write_bytes(b"two")
    assert sha256_file(a)[0] != sha256_file(b)[0]


def test_large_file_stream_hash(tmp_path: Path) -> None:
    path = tmp_path / "large.bin"
    # ~8 MiB — exercises chunked reads without loading whole file at once in API
    chunk = b"x" * (1024 * 1024)
    with path.open("wb") as handle:
        for _ in range(8):
            handle.write(chunk)
    digest, size = sha256_file(path)
    assert size == 8 * 1024 * 1024
    assert len(digest) == 64
    assert digest == sha256_file(path)[0]


def test_source_unchanged_after_hash_and_store(tmp_path: Path) -> None:
    source = tmp_path / "sample.bin"
    payload = b"immutable-source-bytes"
    source.write_bytes(payload)
    before_stat = source.stat()
    before_mtime_ns = before_stat.st_mtime_ns
    evidence_root = tmp_path / "evidence"
    evidence_root.mkdir()
    digest, _ = sha256_file(source)
    store_evidence(source, evidence_root=evidence_root)
    after = source.read_bytes()
    assert after == payload
    assert source.stat().st_mtime_ns == before_mtime_ns
    assert (evidence_root / digest).read_bytes() == payload


def test_invalid_path_rejected(tmp_path: Path) -> None:
    missing = tmp_path / "nope.bin"
    with pytest.raises(FileNotFoundError):
        resolve_existing_file(missing)
    directory = tmp_path / "dir"
    directory.mkdir()
    with pytest.raises(ValueError):
        resolve_existing_file(directory)


def test_store_reuses_without_overwrite(tmp_path: Path) -> None:
    source = tmp_path / "sample.bin"
    source.write_bytes(b"reuse-me")
    evidence_root = tmp_path / "evidence"
    evidence_root.mkdir()
    first = store_evidence(source, evidence_root=evidence_root)
    inode_before = os.stat(first["stored_path"]).st_ino
    second = store_evidence(source, evidence_root=evidence_root)
    assert second["reused"] is True
    assert second["sha256"] == first["sha256"]
    assert os.stat(second["stored_path"]).st_ino == inode_before


def test_path_traversal_rejected(tmp_path: Path) -> None:
    evidence_root = tmp_path / "evidence"
    evidence_root.mkdir()
    escape = evidence_root / ".." / "outside"
    with pytest.raises(ValueError, match="escapes approved root"):
        ensure_within_root(escape, evidence_root)
