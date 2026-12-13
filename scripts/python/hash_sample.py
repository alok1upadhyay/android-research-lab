#!/usr/bin/env python3
"""hash-sample — stream SHA-256 an artifact and optionally store evidence.

Exit codes:
  0 success
  2 usage / validation error
  3 I/O or integrity error
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

# Allow running as scripts/python/hash_sample.py
sys.path.insert(0, str(Path(__file__).resolve().parent))

from srew.evidence_store import sha256_file, store_evidence  # noqa: E402
from srew.paths import (  # noqa: E402
    default_evidence_dir,
    ensure_within_root,
    repo_root,
    resolve_existing_file,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Compute SHA-256 for an artifact; optionally store evidence."
    )
    parser.add_argument("path", help="Path to artifact file")
    parser.add_argument(
        "--store",
        action="store_true",
        help="Copy bytes into local/evidence/sha256/<digest>",
    )
    parser.add_argument(
        "--evidence-root",
        type=Path,
        default=None,
        help="Override evidence directory (must stay under repo local/evidence)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        source = resolve_existing_file(args.path)
        digest, size = sha256_file(source)
        acquired_at = datetime.now(timezone.utc).isoformat()
        result: dict = {
            "sha256": digest,
            "size_bytes": size,
            "artifact_path": str(source),
            "acquired_at": acquired_at,
        }
        if args.store:
            root = args.evidence_root or default_evidence_dir()
            approved = (repo_root() / "local" / "evidence").resolve()
            ensure_within_root(Path(root), approved)
            stored = store_evidence(source, evidence_root=root)
            result["evidence"] = stored
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0
    except (FileNotFoundError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    except Exception as exc:  # noqa: BLE001 — surface integrity failures
        print(f"error: {exc}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
