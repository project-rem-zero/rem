"""
panel/app.py -- FastAPI slider panel for the Rem slider system.

Endpoints:
  GET  /                -> the slider page (index.html)
  GET  /presets         -> list preset ids available on disk
  GET  /preset?id=      -> load a preset's trait vector
  POST /preset          -> validate -> compile -> write to staged_out/ ->
                           log to registry -> return compiled persona + hash (PREVIEW)
  GET  /schema          -> the trait_vector JSON schema (for the UI to build sliders)
  POST /apply_live      -> DISABLED stub. Returns 403 "requires owner approval".

STAGING ONLY. This never writes a live config and never sends switch-config.
Bind to localhost / tailnet only.
"""

from __future__ import annotations

import json
import os
import sys
from typing import Any, Dict

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse

# make the build/ package importable regardless of CWD
_HERE = os.path.dirname(os.path.abspath(__file__))
_BUILD = os.path.dirname(_HERE)
if _BUILD not in sys.path:
    sys.path.insert(0, _BUILD)

import schema        # noqa: E402
import compiler      # noqa: E402
import registry      # noqa: E402

PRESETS_DIR = os.path.join(_BUILD, "presets")
INDEX_HTML = os.path.join(_HERE, "index.html")

app = FastAPI(title="Rem Slider Panel", version=compiler.COMPILER_VERSION)


def _preset_path(preset_id: str) -> str:
    # guard against path traversal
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


@app.post("/preset")
async def post_preset(request: Request):
    """Validate -> compile -> stage -> log -> return preview. Never touches live."""
    vector: Dict[str, Any] = await request.json()

    # ensure compiler_version / schema_version are present & correct-ish; validate hard.
    vector.setdefault("schema_version", schema.SCHEMA_VERSION)
    vector.setdefault("compiler_version", compiler.COMPILER_VERSION)
    vector.setdefault("sampler_overrides", {})
    ok, errors = schema.validate(vector)
    if not ok:
        raise HTTPException(status_code=422, detail={"validation_errors": errors})

    result = compiler.compile(vector)
    paths = compiler.emit(vector, result)
    row = registry.append_compile(vector, result["persona_hash"], vector.get("created"))

    # Optionally persist the preset itself if a preset_id is given and save flag set.
    save = bool(vector.get("_save", False))
    if save:
        with open(_preset_path(vector["preset_id"]), "w", encoding="utf-8") as fh:
            v = dict(vector)
            v.pop("_save", None)
            json.dump(v, fh, indent=2)

    return {
        "preset_id": vector["preset_id"],
        "persona_hash": result["persona_hash"],
        "conflicts_fired": result["conflicts_fired"],
        "sampler_options": result["sampler_options"],
        "persona_prompt": result["persona_prompt"],
        "staged_files": paths,
        "registry_row_created": row["created"],
        "note": "STAGING ONLY -- written to staged_out/, nothing applied live.",
    }


@app.post("/apply_live")
async def apply_live():
    """Intentionally DISABLED. Live apply requires a separate owner approval and is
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
