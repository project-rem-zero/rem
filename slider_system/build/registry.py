"""
registry.py -- append-only reproducibility log for compiled presets.

Every compile appends ONE JSONL row to build/preset_registry.jsonl:
  {preset_id, vector, compiler_version, persona_hash, base_persona_ref, created}

This is what turns a preset into a reproducible experiment config for the
nightly loop later: vector + compiler_version pin the exact persona_hash.
`created` is passed in (never Date.now here), so rows are reproducible.
"""

from __future__ import annotations

import json
import os
from typing import Any, Dict

_HERE = os.path.dirname(os.path.abspath(__file__))
REGISTRY_PATH = os.path.join(_HERE, "preset_registry.jsonl")


def append_compile(vector: Dict[str, Any], persona_hash: str, created: Any,
                   registry_path: str = REGISTRY_PATH) -> Dict[str, Any]:
    """Append one row for a compile. Returns the row written."""
    row = {
        "preset_id": vector["preset_id"],
        "vector": vector,
        "compiler_version": vector.get("compiler_version"),
        "persona_hash": persona_hash,
        "base_persona_ref": vector.get("base_persona_ref"),
        "created": created,
    }
    os.makedirs(os.path.dirname(registry_path), exist_ok=True)
    with open(registry_path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
    return row


def read_all(registry_path: str = REGISTRY_PATH):
    rows = []
    if not os.path.exists(registry_path):
        return rows
    with open(registry_path, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows
