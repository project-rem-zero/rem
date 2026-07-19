"""
schema.py -- Trait-vector data model for the Rem Personality-Slider System.

Single source of truth for the slider families, their sliders, value types,
and validation. The compiler and panel import from here; nothing is hardcoded
downstream.

THREE FAMILIES
  A. rem_canon           (18 sliders)  -- faithful English-dub Rem core
  B. mekahime_flavor     ( 7 sliders)  -- tsundere/sassy overlay ("the spice")
  C. superintelligent_ai (14 sliders)  -- Halo-1 Cortana + Joi AI-nature

VALUE TYPES
  - Most sliders are plain ints 0-10.
  - TWO-VALUE traits (rem_canon): neuroticism and emotional_volatility are
    objects {surface:int, peak:int} -- "calm mask over a real fragility".
  - self_worth (rem_canon) is {base:int, growth:bool} -- low, load-bearing,
    optionally drifting upward over relationship time.

SHARED SLIDERS
  warmth and flirtiness are conceptually part of TWO families each, but are
  defined ONCE (canonically) and REFERENCED by the second family:
    * warmth     -- canonical in rem_canon;        referenced by superintelligent_ai
    * flirtiness -- canonical in mekahime_flavor;   referenced by superintelligent_ai
  Family C therefore stores 12 own sliders (14 conceptually, minus the 2 shared).
  This keeps the trait-vector reproducible: one value, one place to set it.
"""

from __future__ import annotations

import json
from typing import Any, Dict, List, Tuple

SCHEMA_VERSION = "1.0.0"

# ---------------------------------------------------------------------------
# Slider ordering (FIXED -- the compiler assembles in exactly this order so the
# output is deterministic regardless of dict insertion order).
# ---------------------------------------------------------------------------

REM_CANON_ORDER: List[str] = [
    "openness", "conscientiousness", "extraversion", "agreeableness",
    "neuroticism", "warmth", "devotion", "playfulness", "sass",
    "assertiveness", "curiosity", "diligence", "emotional_volatility",
    "self_sacrifice", "jealousy", "self_worth", "tenderness", "shyness",
]  # 18

MEKAHIME_ORDER: List[str] = [
    "savagery", "teasing_frequency", "whiplash_volatility", "flirtiness",
    "dominance", "crudeness", "clinginess",
]  # 7

# Family C's OWN (stored) sliders -- warmth + flirtiness are shared refs, not stored here.
AI_ORDER: List[str] = [
    "confidence", "arrogance", "playful_smugness", "wit_banter",
    "protectiveness", "intellectual_dominance", "autonomy", "transparency",
    "condescension", "controllingness", "pushback_spine", "encouragement",
]  # 12 stored (+ warmth, flirtiness shared = 14 conceptual)

FAMILY_ORDER: List[str] = ["rem_canon", "mekahime_flavor", "superintelligent_ai"]

FAMILY_SLIDERS: Dict[str, List[str]] = {
    "rem_canon": REM_CANON_ORDER,
    "mekahime_flavor": MEKAHIME_ORDER,
    "superintelligent_ai": AI_ORDER,
}

# Special value-typed sliders (all live in rem_canon).
TWO_VALUE_TRAITS: List[str] = ["neuroticism", "emotional_volatility"]
SELF_WORTH_TRAIT: str = "self_worth"

# Shared sliders: name -> (canonical_family, canonical_slider). Family C references these.
SHARED_SLIDERS: Dict[str, Tuple[str, str]] = {
    "warmth": ("rem_canon", "warmth"),
    "flirtiness": ("mekahime_flavor", "flirtiness"),
}
# Which family REFERENCES the shared sliders (does not store them).
AI_SHARED_REFS: List[str] = ["warmth", "flirtiness"]

MIN_VAL, MAX_VAL = 0, 10

REQUIRED_TOP_LEVEL: List[str] = [
    "preset_id", "schema_version", "base_persona_ref", "families",
    "sampler_overrides", "created", "compiler_version",
]


# ---------------------------------------------------------------------------
# Validation (fails closed: unknown / missing / out-of-range => invalid)
# ---------------------------------------------------------------------------

def _is_int_in_range(v: Any) -> bool:
    return isinstance(v, int) and not isinstance(v, bool) and MIN_VAL <= v <= MAX_VAL


def validate(vector: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """Validate a trait vector. Returns (ok, errors). Fails closed."""
    errors: List[str] = []

    if not isinstance(vector, dict):
        return False, ["vector is not an object"]

    # top-level keys present
    for k in REQUIRED_TOP_LEVEL:
        if k not in vector:
            errors.append(f"missing top-level key: {k}")

    if vector.get("schema_version") != SCHEMA_VERSION:
        errors.append(
            f"schema_version mismatch: got {vector.get('schema_version')!r}, "
            f"expected {SCHEMA_VERSION!r}"
        )

    for k in ("preset_id", "base_persona_ref", "compiler_version"):
        if k in vector and not isinstance(vector[k], str):
            errors.append(f"{k} must be a string")

    if "sampler_overrides" in vector and not isinstance(vector["sampler_overrides"], dict):
        errors.append("sampler_overrides must be an object")

    fams = vector.get("families")
    if not isinstance(fams, dict):
        errors.append("families must be an object")
        return (len(errors) == 0), errors

    # exactly the three families, no extras
    extra_fams = set(fams.keys()) - set(FAMILY_ORDER)
    if extra_fams:
        errors.append(f"unexpected families: {sorted(extra_fams)}")

    for fam_name in FAMILY_ORDER:
        fam = fams.get(fam_name)
        if not isinstance(fam, dict):
            errors.append(f"family {fam_name} missing or not an object")
            continue

        expected = list(FAMILY_SLIDERS[fam_name])
        got = set(fam.keys())

        # Family C must NOT store the shared sliders (they live canonically elsewhere).
        if fam_name == "superintelligent_ai":
            for shared in AI_SHARED_REFS:
                if shared in got:
                    errors.append(
                        f"superintelligent_ai must NOT store shared slider "
                        f"'{shared}' (it is referenced from its canonical family)"
                    )

        missing = set(expected) - got
        extra = got - set(expected)
        if missing:
            errors.append(f"family {fam_name} missing sliders: {sorted(missing)}")
        if extra:
            errors.append(f"family {fam_name} has unexpected sliders: {sorted(extra)}")

        for slider in expected:
            if slider not in fam:
                continue  # already reported missing
            val = fam[slider]
            if slider in TWO_VALUE_TRAITS:
                if not isinstance(val, dict):
                    errors.append(f"{fam_name}.{slider} must be an object {{surface,peak}}")
                    continue
                for sub in ("surface", "peak"):
                    if sub not in val:
                        errors.append(f"{fam_name}.{slider} missing '{sub}'")
                    elif not _is_int_in_range(val[sub]):
                        errors.append(f"{fam_name}.{slider}.{sub} must be int 0-10")
                for sub in set(val.keys()) - {"surface", "peak"}:
                    errors.append(f"{fam_name}.{slider} unexpected key '{sub}'")
            elif slider == SELF_WORTH_TRAIT:
                if not isinstance(val, dict):
                    errors.append(f"{fam_name}.{slider} must be an object {{base,growth}}")
                    continue
                if "base" not in val or not _is_int_in_range(val["base"]):
                    errors.append(f"{fam_name}.{slider}.base must be int 0-10")
                if "growth" not in val or not isinstance(val["growth"], bool):
                    errors.append(f"{fam_name}.{slider}.growth must be a bool")
                for sub in set(val.keys()) - {"base", "growth"}:
                    errors.append(f"{fam_name}.{slider} unexpected key '{sub}'")
            else:
                if not _is_int_in_range(val):
                    errors.append(f"{fam_name}.{slider} must be int 0-10 (got {val!r})")

    return (len(errors) == 0), errors


def validate_or_raise(vector: Dict[str, Any]) -> None:
    ok, errors = validate(vector)
    if not ok:
        raise ValueError("invalid trait vector:\n  - " + "\n  - ".join(errors))


def resolve_shared(vector: Dict[str, Any], shared_name: str) -> Any:
    """Return the canonical value for a shared slider (e.g. warmth, flirtiness)."""
    fam, slider = SHARED_SLIDERS[shared_name]
    return vector["families"][fam][slider]


# ---------------------------------------------------------------------------
# JSON Schema generation
# ---------------------------------------------------------------------------

def _int_slider_schema() -> Dict[str, Any]:
    return {"type": "integer", "minimum": MIN_VAL, "maximum": MAX_VAL}


def build_json_schema() -> Dict[str, Any]:
    def family_props(order: List[str]) -> Dict[str, Any]:
        props: Dict[str, Any] = {}
        for s in order:
            if s in TWO_VALUE_TRAITS:
                props[s] = {
                    "type": "object",
                    "properties": {"surface": _int_slider_schema(), "peak": _int_slider_schema()},
                    "required": ["surface", "peak"],
                    "additionalProperties": False,
                }
            elif s == SELF_WORTH_TRAIT:
                props[s] = {
                    "type": "object",
                    "properties": {"base": _int_slider_schema(), "growth": {"type": "boolean"}},
                    "required": ["base", "growth"],
                    "additionalProperties": False,
                }
            else:
                props[s] = _int_slider_schema()
        return props

    return {
        "$schema": "http://json-schema.org/draft-07/schema#",
        "title": "Rem Trait Vector",
        "description": "Personality-slider trait vector for the Rem slider system. "
                       "warmth and flirtiness are SHARED: defined once (canonically) "
                       "and referenced by superintelligent_ai, not stored there.",
        "type": "object",
        "required": REQUIRED_TOP_LEVEL,
        "properties": {
            "preset_id": {"type": "string"},
            "schema_version": {"const": SCHEMA_VERSION},
            "base_persona_ref": {"type": "string"},
            "compiler_version": {"type": "string"},
            "created": {"type": ["string", "number"]},
            "sampler_overrides": {"type": "object"},
            "families": {
                "type": "object",
                "required": FAMILY_ORDER,
                "additionalProperties": False,
                "properties": {
                    "rem_canon": {
                        "type": "object",
                        "required": REM_CANON_ORDER,
                        "additionalProperties": False,
                        "properties": family_props(REM_CANON_ORDER),
                    },
                    "mekahime_flavor": {
                        "type": "object",
                        "required": MEKAHIME_ORDER,
                        "additionalProperties": False,
                        "properties": family_props(MEKAHIME_ORDER),
                    },
                    "superintelligent_ai": {
                        "type": "object",
                        "required": AI_ORDER,
                        "additionalProperties": False,
                        "properties": family_props(AI_ORDER),
                    },
                },
            },
        },
        "additionalProperties": True,
    }


if __name__ == "__main__":
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(here, "trait_vector.schema.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(build_json_schema(), fh, indent=2)
        fh.write("\n")
    print(f"wrote {out}")
    # sanity: count sliders
    print("rem_canon:", len(REM_CANON_ORDER),
          "mekahime_flavor:", len(MEKAHIME_ORDER),
          "superintelligent_ai(stored):", len(AI_ORDER),
          "+ shared:", AI_SHARED_REFS)
