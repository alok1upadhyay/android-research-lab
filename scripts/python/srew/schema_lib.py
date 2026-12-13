"""Load and validate documents against SREW JSON Schemas."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator
from jsonschema.exceptions import ValidationError
from referencing import Registry, Resource

from srew.paths import schemas_dir

REQUIRED_M1_CAPABILITIES = frozenset(
    {"static.read", "static.hash", "env.record"}
)

ANDROIDISH_REQUIRED_FIELD_DENYLIST = frozenset(
    {
        "apk",
        "apk_path",
        "androidmanifest",
        "android_manifest",
        "jadx",
        "frida",
        "smali",
        "dex",
        "package_name",
        "application_id",
    }
)


@lru_cache(maxsize=1)
def build_registry() -> Registry:
    registry: Registry = Registry()
    for path in sorted(schemas_dir().glob("*.schema.json")):
        contents = json.loads(path.read_text(encoding="utf-8"))
        schema_id = contents["$id"]
        registry = registry.with_resource(
            schema_id, Resource.from_contents(contents)
        )
    return registry


def clear_schema_cache() -> None:
    """Drop cached schema registry (tests / after schema edits in-process)."""
    build_registry.cache_clear()


def load_schema(name: str) -> dict[str, Any]:
    path = schemas_dir() / f"{name}.schema.json"
    if not path.is_file():
        raise FileNotFoundError(f"Schema not found: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def validator_for(name: str) -> Draft202012Validator:
    schema = load_schema(name)
    return Draft202012Validator(schema, registry=build_registry())


def validate_document(name: str, document: dict[str, Any]) -> None:
    validator_for(name).validate(document)


def format_validation_error(exc: ValidationError) -> str:
    path = ".".join(str(p) for p in exc.absolute_path) or "<root>"
    return f"{path}: {exc.message}"


def assert_core_schemas_neutral() -> list[str]:
    """Return list of violations if core schemas require Android-specific fields."""
    violations: list[str] = []
    for path in schemas_dir().glob("*.schema.json"):
        schema = json.loads(path.read_text(encoding="utf-8"))
        required = {str(x).lower() for x in schema.get("required", [])}
        props = {str(k).lower() for k in schema.get("properties", {})}
        for banned in ANDROIDISH_REQUIRED_FIELD_DENYLIST:
            if banned in required:
                violations.append(
                    f"{path.name}: required contains banned field {banned!r}"
                )
            # Ban as property names that are clearly Android-tool specific
            if banned in props and banned in {
                "apk",
                "apk_path",
                "androidmanifest",
                "android_manifest",
                "jadx",
                "frida",
                "smali",
                "dex",
            }:
                violations.append(
                    f"{path.name}: properties contains banned field {banned!r}"
                )
    return violations


def load_json_file(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"JSON root must be an object: {path}")
    return data
