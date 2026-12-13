#!/usr/bin/env python3
"""validate-scope — fail closed if M1 capabilities are missing.

Exit codes:
  0 valid
  1 validation failure
  2 usage / I/O error
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from jsonschema.exceptions import ValidationError

from srew.schema_lib import format_validation_error, load_json_file
from srew.validate_rules import ValidationFailed, validate_scope_document


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate a Scope JSON document.")
    parser.add_argument("path", type=Path, help="Path to scope JSON")
    args = parser.parse_args(argv)
    try:
        document = load_json_file(args.path)
        validate_scope_document(document)
        print("scope: OK")
        return 0
    except FileNotFoundError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    except json.JSONDecodeError as exc:
        print(f"invalid: malformed JSON: {exc}", file=sys.stderr)
        return 1
    except ValidationError as exc:
        print(f"invalid: {format_validation_error(exc)}", file=sys.stderr)
        return 1
    except (ValidationFailed, ValueError) as exc:
        print(f"invalid: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
