from __future__ import annotations

import dataclasses
import importlib
import json
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = REPO_ROOT / "src" / "dockuri.json"
SRC_ROOT = REPO_ROOT / "src"
EXPECTED_SCHEMA = "wellmanifest.dockuri/manifest/v1"
EXPECTED_APP = "semcod-korullm"
EXPECTED_VERSION = "1.0.0"
EXPECTED_REPOSITORY = "https://github.com/semcod/korullm"
EXPECTED_AUTHORITY = "catalog_only_no_execution_grant"
ALLOWED_EFFECTS = frozenset({"pure", "read"})
EXPECTED_URI_PREFIX = "proc://semcod-korullm/"


def _load_manifest() -> dict[str, Any]:
    raw = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        msg = "Manifest root must be a JSON object"
        raise TypeError(msg)
    return raw


def _resolve_runtime_ref(runtime_ref: str) -> Callable[..., Any]:
    src_root_str = str(SRC_ROOT)
    if src_root_str not in sys.path:
        sys.path.insert(0, src_root_str)

    rel_path, symbol_name = runtime_ref.split(":", maxsplit=1)
    prefix = "src/"
    if not rel_path.startswith(prefix):
        msg = f"Unexpected runtime ref root: {runtime_ref}"
        raise ValueError(msg)
    module_path = rel_path[len(prefix) :].removesuffix(".py")
    module_name = module_path.replace("/", ".")
    module = importlib.import_module(module_name)
    target = getattr(module, symbol_name)
    if not callable(target):
        msg = f"Runtime ref is not callable: {runtime_ref}"
        raise TypeError(msg)
    return target  # type: ignore[no-any-return]


def test_dockuri_manifest_structure_and_closed_schemas() -> None:
    manifest = _load_manifest()

    assert manifest["schema"] == EXPECTED_SCHEMA
    assert manifest["app"] == EXPECTED_APP
    assert manifest["version"] == EXPECTED_VERSION
    assert manifest["repository"] == EXPECTED_REPOSITORY
    assert manifest["authority"] == EXPECTED_AUTHORITY
    assert manifest["grants_execution_authority"] is False

    operations = manifest["operations"]
    assert isinstance(operations, list)
    assert len(operations) == 5

    seen_ids: set[str] = set()
    seen_uris: set[str] = set()
    for op in operations:
        assert isinstance(op, dict)
        op_id = op["id"]
        uri = op["uri"]
        description = op["description"]
        effects = op["effects"]
        runtime_ref = op["runtimeRef"]
        input_schema = op["inputSchema"]

        assert isinstance(op_id, str) and op_id
        assert op_id not in seen_ids
        seen_ids.add(op_id)

        assert isinstance(uri, str)
        assert uri.startswith(EXPECTED_URI_PREFIX)
        assert uri.endswith("/v1")
        assert uri not in seen_uris
        seen_uris.add(uri)

        assert isinstance(description, str) and description

        assert isinstance(effects, list) and effects
        assert set(effects).issubset(ALLOWED_EFFECTS)

        assert isinstance(runtime_ref, str) and ":" in runtime_ref
        rel_path, symbol_name = runtime_ref.split(":", maxsplit=1)
        assert (REPO_ROOT / Path(*rel_path.split("/"))).is_file()
        assert symbol_name

        assert isinstance(input_schema, dict)
        assert input_schema["type"] == "object"
        assert input_schema["additionalProperties"] is False
        assert isinstance(input_schema["properties"], dict)
        _assert_closed_schema(op["outputSchema"], f"{op_id}.outputSchema")


def _assert_closed_schema(schema: object, path: str) -> None:
    assert isinstance(schema, dict) and schema, path
    if "const" in schema:
        return
    if "enum" in schema:
        assert isinstance(schema["enum"], list) and schema["enum"], path
        return
    for kw in ("anyOf", "oneOf"):
        if kw in schema:
            branches = schema[kw]
            assert isinstance(branches, list) and branches, path
            for idx, branch in enumerate(branches):
                _assert_closed_schema(branch, f"{path}.{kw}[{idx}]")
            return
    schema_type = schema.get("type")
    if isinstance(schema_type, list):
        assert schema_type and all(isinstance(item, str) and item for item in schema_type), path
        return
    assert isinstance(schema_type, str), path
    if schema_type == "object":
        additional = schema.get("additionalProperties")
        assert additional is not None and additional is not True, path
        if "properties" in schema:
            assert additional is False, path
            for key, value in schema["properties"].items():
                _assert_closed_schema(value, f"{path}.properties.{key}")
        else:
            _assert_closed_schema(additional, f"{path}.additionalProperties")
    elif schema_type == "array":
        if "prefixItems" in schema:
            assert isinstance(schema["prefixItems"], list), path
            for idx, item in enumerate(schema["prefixItems"]):
                _assert_closed_schema(item, f"{path}.prefixItems[{idx}]")
        assert "items" in schema, path
        _assert_closed_schema(schema["items"], f"{path}.items")
    else:
        assert schema_type in {"string", "integer", "number", "boolean", "null"}, path


def test_runtime_refs_resolve_and_invoke_all_five_operations(tmp_path: Path) -> None:
    manifest = _load_manifest()
    src_root_str = str(SRC_ROOT)
    if src_root_str not in sys.path:
        sys.path.insert(0, src_root_str)
    importlib.import_module("korullm")

    by_id: dict[str, Callable[..., Any]] = {}
    for op in manifest["operations"]:
        by_id[op["id"]] = _resolve_runtime_ref(op["runtimeRef"])

    strategy_ids = by_id["list_korullm_strategy_ids"]()
    assert isinstance(strategy_ids, tuple) and "ide_chat" in strategy_ids

    get_strategy = by_id["get_korullm_strategy"]
    resolved_koru = get_strategy("koru")
    assert resolved_koru is not None
    assert resolved_koru.id == "ide_chat"
    assert isinstance(resolved_koru.label, str) and resolved_koru.label
    assert get_strategy("nonexistent-provider-xyz") is None

    active = by_id["resolve_korullm_active_strategy"]()
    assert isinstance(active.id, str) and active.id
    assert isinstance(active.label, str) and active.label

    env_strategy, env_meta = by_id["resolve_korullm_strategy_from_env"]()
    assert env_strategy.id == env_meta.provider
    assert isinstance(env_meta.source, str) and env_meta.source
    assert {f.name for f in dataclasses.fields(env_meta)} == {"provider", "model", "source"}

    ok, detail = by_id["probe_korullm_subllm_route"](tmp_path, route_function="plan")
    assert isinstance(ok, bool)
    assert isinstance(detail, str)
