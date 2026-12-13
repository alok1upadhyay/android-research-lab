"""Pytest configuration for SREW M1 / M1.5."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts" / "python"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from srew.schema_lib import clear_schema_cache  # noqa: E402

clear_schema_cache()
