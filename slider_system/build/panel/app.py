"""
panel/app.py -- FastAPI slider panel for the Rem slider system (v2).

Endpoints:
  GET  /                -> the tiered slider page (index.html)
  GET  /presets         -> list preset ids available on disk
  GET  /preset?id=      -> load a preset's trait vector (v1 OR v2)
  GET  /cores           -> v2 core+facet+curve metadata tree (Tier 1/2 UI)
  GET  /what_to_expect  -> per-dial band captions (what_to_expect.yaml)
  GET  /schema          -> the v1 trait_vector JSON schema (legacy)
  POST /describe        -> "WHAT TO EXPECT" live readout for a vector (axes,
                           summary, nearest profiled combo). Pure/read-only.
  POST /preset          -> validate -> compile -> stage -> log -> return
                           compiled persona + hash + coherence (PREVIEW). v2 or v1.
  POST /apply_live      -> DISABLED stub. Returns 403 "requires owner approval".

STAGING ONLY. Never writes a live config, never sends switch-config.
Bind to localhost / tailnet only.
"""

from __future__ import annotations

import json
import os
import sys
from typing import Any, Dict

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse

_HERE = os.path.dirname(os.path.abspath(__file__))
_BUILD = os.path.dirname(_HERE)
if _BUILD not in sys.path:
    sys.path.insert(0, _BUILD)

import schema        # noqa: E402
import compiler      # noqa: E402
import registry      # noqa: E402
import describe as describe_mod   # noqa: E402  (WHAT-TO-EXPECT readout; pure, read-only)

PRESETS_DIR = os.path.join(_BUILD, "presets")
INDEX_HTML = os.path.join(_HERE, "index.html")

app = FastAPI(title="Rem Slider Panel", version=compiler.COMPILER_VERSION)


def _preset_path(preset_id: str) -> str:
    safe = os.path.basename(preset_id)
    if safe != preset_id or not safe:
        raise HTTPException(status_code=400, detail="invalid preset id")
    return os.path.join(PRESETS_DIR, f"{safe}.json")


@app.get("/")
def index():
    return FileResponse(INDEX_HTML)


@app.get("/schema")
def get_schema():
    return JSONResponse(schema.build_json_schema())


@app.get("/cores")
def get_cores():
    """v2 core+facet+curve metadata tree for the tiered UI."""
    return JSONResponse(schema.cores_metadata())


@app.get("/what_to_expect")
def get_what_to_expect():
    """Per-dial user-facing band captions (from what_to_expect.yaml)."""
    return JSONResponse(describe_mod._CAPTIONS)


@app.get("/presets")
def list_presets():
    ids = []
    if os.path.isdir(PRESETS_DIR):
        for fn in sorted(os.listdir(PRESETS_DIR)):
            if fn.endswith(".json"):
                ids.append(fn[:-5])
    return {"presets": ids}


@app.get("/preset")
def get_preset(id: str):
    path = _preset_path(id)
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail=f"no such preset: {id}")
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


@app.post("/describe")
async def post_describe(request: Request):
    """WHAT-TO-EXPECT readout for a trait vector. Pure + read-only: computes
    axes / summary / nearest profiled combo. Never validates, compiles, stages,
    or touches any file (only READS profiling/profiles)."""
    vector: Dict[str, Any] = await request.json()
    return JSONResponse(describe_mod.describe(vector))


@app.post("/preset")
async def post_preset(request: Request):
    """Validate -> compile -> stage -> log -> return preview. Never touches live.
    Accepts BOTH v1 and v2 vectors (validate/compile dispatch on schema_version)."""
    vector: Dict[str, Any] = await request.json()

    # default the meta fields (do NOT override a v2 schema_version)
    vector.setdefault("schema_version", schema.SCHEMA_VERSION_V2)
    vector.setdefault("compiler_version", compiler.COMPILER_VERSION)
    vector.setdefault("sampler_overrides", {})
    vector.setdefault("base_persona_ref", "rem_identity_base_v1")

    ok, errors = schema.validate(vector)
    if not ok:
        raise HTTPException(status_code=422, detail={"validation_errors": errors})

    result = compiler.compile(vector)
    paths = compiler.emit(vector, result)
    row = registry.append_compile(vector, result["persona_hash"], vector.get("created"))

    save = bool(vector.get("_save", False))
    if save:
        with open(_preset_path(vector["preset_id"]), "w", encoding="utf-8") as fh:
            v = dict(vector)
            v.pop("_save", None)
            json.dump(v, fh, indent=2)

    return {
        "preset_id": vector["preset_id"],
        "schema_version": vector["schema_version"],
        "persona_hash": result["persona_hash"],
        "conflicts_fired": result["conflicts_fired"],
        "coherence": result.get("coherence", []),
        "sampler_options": result["sampler_options"],
        "persona_prompt": result["persona_prompt"],
        "persona_tokens_est": result.get("persona_tokens_est"),
        "staged_files": paths,
        "registry_row_created": row["created"],
        "note": "STAGING ONLY -- written to staged_out/, nothing applied live.",
    }


@app.post("/apply_live")
async def apply_live():
    """Intentionally DISABLED. Live apply requires separate owner approval and is
    not wired in this build."""
    return JSONResponse(
        status_code=403,
        content={
            "enabled": False,
            "detail": "requires owner approval -- not enabled. "
                      "Live apply (config_alts write + switch-config) is intentionally "
                      "not implemented in this build.",
        },
    )


if __name__ == "__main__":
    import uvicorn
    host = os.environ.get("SLIDER_PANEL_HOST", "127.0.0.1")
    port = int(os.environ.get("SLIDER_PANEL_PORT", "8770"))
    uvicorn.run(app, host=host, port=port)
