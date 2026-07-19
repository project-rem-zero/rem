"""
schema.py -- Trait-vector data model for the Rem Personality-Slider System.

v2 RESTRUCTURE (additive, fully back-compatible with v1):
  * v1 stays valid forever -- validate() dispatches on schema_version.
  * v2 adds a 3-level tree: family -> 9 CORE dials -> 37 FACETS.
    The 37 v1 sliders become the FACET layer verbatim (nothing deleted).
  * PROPAGATION + DEVIATION: a core dial sets its facets' defaults via a
    response CURVE; the vector stores only a signed DEVIATION from that
    default (0 = "track the macro"). resolve_effective() -> flat39.
  * migrate_v1_to_v2() INVERTS the propagation, so a migrated v2 vector
    resolves to the byte-identical flat values (proves the migration is
    lossless).

THREE FAMILIES  (labels kept; each core dial belongs to exactly one)
  rem            -- faithful English-dub Rem core
  mekahime       -- tsundere/sassy overlay ("the spice")
  cortana_joi    -- Halo-1 Cortana + Joi AI-nature

VALUE TYPES (facet layer, unchanged from v1)
  - Most facets are plain ints 0-10.
  - TWO-VALUE traits: neuroticism, emotional_volatility  -> {surface,peak}.
  - self_worth -> {base:int, growth:bool}.

In v2 the two-value / self_worth deviations are stored via *_delta sub-keys:
  neuroticism/emotional_volatility -> {surface_delta, peak_delta}
  self_worth                       -> {base_delta, growth}
"""

from __future__ import annotations

import hashlib
import json
import os
from typing import Any, Dict, List, Tuple

SCHEMA_VERSION = "1.0.0"        # v1 (still valid)
SCHEMA_VERSION_V2 = "2.0.0"     # v2 (this restructure)

# ---------------------------------------------------------------------------
# v1 slider ordering (FIXED). Unchanged -- v1 vectors compile identically.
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

# Special value-typed sliders.
TWO_VALUE_TRAITS: List[str] = ["neuroticism", "emotional_volatility"]
SELF_WORTH_TRAIT: str = "self_worth"

# Shared sliders: name -> (canonical_family, canonical_slider).
SHARED_SLIDERS: Dict[str, Tuple[str, str]] = {
    "warmth": ("rem_canon", "warmth"),
    "flirtiness": ("mekahime_flavor", "flirtiness"),
}
AI_SHARED_REFS: List[str] = ["warmth", "flirtiness"]

MIN_VAL, MAX_VAL = 0, 10

REQUIRED_TOP_LEVEL: List[str] = [
    "preset_id", "schema_version", "base_persona_ref", "families",
    "sampler_overrides", "created", "compiler_version",
]


# ===========================================================================
# v2 CORE-DIAL LAYER
# ===========================================================================
# 9 core dials, each grouped under one of the 3 families. Every one of the 37
# v1 sliders is a FACET of exactly one core dial (its single "home").
#
# NOTE on whiplash_volatility: it is not named in the plan's dial table; it is
# the tsundere mean<->sweet swing (a Sass/Edge phenomenon, distinct from the
# rem_canon emotional_volatility which lives under Composure), so it is homed
# under sass_edge. Documented here so the mapping stays honest.

CORE_ORDER: List[str] = [
    "warmth_affection",         # 1
    "sass_edge",                # 2
    "assertiveness_dominance",  # 3
    "confidence",               # 4
    "devotion_attachment",      # 5
    "playfulness_humor",        # 6
    "openness_curiosity",       # 7
    "composure_diligence",      # 8
    "ai_edge",                  # 9
]

CORE_LABELS: Dict[str, str] = {
    "warmth_affection": "Warmth / Affection",
    "sass_edge": "Sass / Edge",
    "assertiveness_dominance": "Assertiveness / Dominance",
    "confidence": "Confidence",
    "devotion_attachment": "Devotion / Attachment",
    "playfulness_humor": "Playfulness / Humor",
    "openness_curiosity": "Openness / Curiosity",
    "composure_diligence": "Composure / Diligence",
    "ai_edge": "AI-edge / Meta-awareness",
}

# family display groups for the tiered UI (Rem / MekaHime / Cortana-Joi)
CORE_FAMILY: Dict[str, str] = {
    "warmth_affection": "rem",
    "sass_edge": "mekahime",
    "assertiveness_dominance": "cortana_joi",
    "confidence": "cortana_joi",
    "devotion_attachment": "rem",
    "playfulness_humor": "rem",
    "openness_curiosity": "rem",
    "composure_diligence": "rem",
    "ai_edge": "cortana_joi",
}

FAMILY_LABELS: Dict[str, str] = {
    "rem": "Rem (who she fundamentally is)",
    "mekahime": "MekaHime (the spice overlay)",
    "cortana_joi": "Cortana / Joi (her AI nature)",
}

# core -> ordered facets (its home sliders). Sum = 37.
CORE_FACETS: Dict[str, List[str]] = {
    "warmth_affection": ["warmth", "tenderness", "encouragement", "agreeableness"],
    "sass_edge": ["sass", "teasing_frequency", "savagery", "wit_banter",
                  "playful_smugness", "crudeness", "whiplash_volatility"],
    "assertiveness_dominance": ["assertiveness", "intellectual_dominance", "dominance",
                                "pushback_spine", "controllingness"],
    "confidence": ["confidence", "self_worth", "arrogance"],
    "devotion_attachment": ["devotion", "self_sacrifice", "protectiveness",
                            "clinginess", "autonomy", "jealousy"],
    "playfulness_humor": ["playfulness", "extraversion"],
    "openness_curiosity": ["openness", "curiosity"],
    "composure_diligence": ["conscientiousness", "diligence", "neuroticism",
                            "emotional_volatility", "shyness"],
    "ai_edge": ["transparency", "flirtiness", "condescension"],
}

# The "home" facet whose value == the core dial (deviation is 0 by construction).
PRIMARY_FACET: Dict[str, str] = {
    "warmth_affection": "warmth",
    "sass_edge": "sass",
    "assertiveness_dominance": "assertiveness",
    "confidence": "confidence",
    "devotion_attachment": "devotion",
    "playfulness_humor": "playfulness",
    "openness_curiosity": "openness",
    "composure_diligence": "conscientiousness",
    "ai_edge": "transparency",
}

# reverse index: facet -> core
FACET_TO_CORE: Dict[str, str] = {
    f: core for core, facets in CORE_FACETS.items() for f in facets
}

ALL_FACETS: List[str] = [f for core in CORE_ORDER for f in CORE_FACETS[core]]  # 37

# The 6 dials exposed in the Tier-1 "simple" view (Low/Med/High).
SIMPLE_CORES: List[str] = [
    "warmth_affection", "sass_edge", "playfulness_humor",
    "confidence", "devotion_attachment", "ai_edge",
]

# ---------------------------------------------------------------------------
# RESPONSE CURVES: facet default as a function of its parent core "macro".
#   linear        default = macro
#   inverse       default = 10 - macro                       (autonomy)
#   pinned_low    default = 1  (regardless of macro)         (guardrail facets)
#   tail          default = max(0, macro-7)*2  -> 0..6       (arrogance/clinginess/jealousy)
#   partial:k     default = round(k*macro)                   (damped facets)
# Two-value traits carry a (surface_curve, peak_curve) pair.
# self_worth carries a base curve; growth is a pass-through flag.
# ---------------------------------------------------------------------------

FACET_CURVES: Dict[str, Any] = {
    # warmth_affection
    "warmth": ("linear", None),
    "tenderness": ("linear", None),
    "encouragement": ("linear", None),
    "agreeableness": ("linear", None),
    # sass_edge
    "sass": ("linear", None),
    "teasing_frequency": ("linear", None),
    "savagery": ("partial", 0.7),
    "wit_banter": ("linear", None),
    "playful_smugness": ("linear", None),
    "crudeness": ("partial", 0.4),
    "whiplash_volatility": ("partial", 0.6),
    # assertiveness_dominance
    "assertiveness": ("linear", None),
    "intellectual_dominance": ("linear", None),
    "dominance": ("partial", 0.6),
    "pushback_spine": ("linear", None),
    "controllingness": ("pinned_low", None),   # guardrail facet
    # confidence
    "confidence": ("linear", None),
    "self_worth": ("partial", 0.4),            # base curve; "midpoint" per plan
    "arrogance": ("tail", None),               # guardrail tail
    # devotion_attachment
    "devotion": ("linear", None),
    "self_sacrifice": ("linear", None),
    "protectiveness": ("linear", None),
    "clinginess": ("tail", None),
    "autonomy": ("inverse", None),
    "jealousy": ("tail", None),
    # playfulness_humor
    "playfulness": ("linear", None),
    "extraversion": ("partial", 0.7),
    # openness_curiosity
    "openness": ("linear", None),
    "curiosity": ("linear", None),
    # composure_diligence
    "conscientiousness": ("linear", None),
    "diligence": ("linear", None),
    "neuroticism": (("inverse", None), ("linear", None)),        # (surface, peak)
    "emotional_volatility": (("inverse", None), ("linear", None)),
    "shyness": ("partial", 0.6),
    # ai_edge
    "transparency": ("linear", None),
    "flirtiness": ("partial", 0.6),
    "condescension": ("pinned_low", None),     # guardrail facet
}

# deviations from migration can exceed the +-5 the panel exposes to power users.
DEV_MIN, DEV_MAX = -10, 10


# ===========================================================================
# BASE + DELTA (v3): the bespoke persona is the IMMUTABLE BASE; dials are a
# thin OVERLAY of deltas computed AGAINST the baseline the base already embodies.
# ===========================================================================
#
# base_persona_ref is now LOAD-BEARING: it resolves to the actual bespoke
# persona TEXT at compile time (read-only), which is hashed into
# base_persona_sha and injected VERBATIM at the head of the compiled prompt.
#
# BASE_REGISTRY maps a logical ref -> {version -> relative path under
# base_persona/}. Add a new version by dropping a file in build_bd/base_persona/
# and registering it here. The default version is resolved when base_version is
# omitted from the vector.

_HERE = os.path.dirname(os.path.abspath(__file__))
BASE_PERSONA_DIR = os.path.join(_HERE, "base_persona")

BASE_REGISTRY: Dict[str, Dict[str, str]] = {
    # logical ref -> {version: filename under base_persona/}
    "rem_identity_base_v1": {
        "v1": "rem-persona-LIVE-conf.txt",   # OLD live incumbent (playful-sassy drift)
        "v2": "rem_base_final.txt",          # CANON personality base (warm-devoted; winner+audit+depth) -- KEPT INTACT for the A/B
        "v3": "rem_base_world.txt",          # v2 + citizen-101 WORLD-KNOWLEDGE slice fused into the early wound beat (A/B dilution-guarded)
        "v4": "rem_base_world_v4.txt",       # v3 + citizen-101 gap fixes (throne/plague, half-elf/Witch fear, parents) + deflect-dont-define guard
    },
}
BASE_DEFAULT_VERSION: Dict[str, str] = {
    "rem_identity_base_v1": "v4",            # default base = canon Rem + world-slice + citizen-101 fixes (v4); v3/v2 stay resolvable for the A/B
}


def resolve_base_persona(base_ref: str, base_version: str | None = None
                         ) -> Tuple[str, str, str, str]:
    """Resolve a base_persona_ref (+ optional base_version) to the bespoke
    persona TEXT. Returns (text, sha256_hex, version, abs_path).

    Read-only. Raises if the ref/version/file is unknown -- the base is
    LOAD-BEARING, so a missing base must fail closed (never silently compile a
    persona with no immutable floor)."""
    if base_ref not in BASE_REGISTRY:
        raise ValueError(f"unknown base_persona_ref: {base_ref!r} "
                         f"(known: {sorted(BASE_REGISTRY)})")
    versions = BASE_REGISTRY[base_ref]
    ver = base_version or BASE_DEFAULT_VERSION.get(base_ref)
    if ver not in versions:
        raise ValueError(f"unknown base_version {ver!r} for {base_ref!r} "
                         f"(known: {sorted(versions)})")
    path = os.path.join(BASE_PERSONA_DIR, versions[ver])
    if not os.path.isfile(path):
        raise FileNotFoundError(f"base persona file missing: {path}")
    with open(path, "r", encoding="utf-8") as fh:
        text = fh.read()
    sha = hashlib.sha256(text.encode("utf-8")).hexdigest()
    return text, sha, ver, path


# ---------------------------------------------------------------------------
# REM_PRIME_BASELINE -- the 9-core vector the bespoke BASE already embodies.
# Deltas are computed vs THIS baseline (not vs 0). At this exact vector, with
# zero facet deviations, the overlay is EMPTY and the compiled prompt == the
# bespoke base + always-on guardrails/brevity/reminder (the no-regression floor).
#
# RE-TUNED (base v2, canon rem_base_final) to the base's EMBODIED register: the
# finalized base LIVES in WARM-DEVOTED by default (canon-true Rem), so sass is
# fond-deadpan LOW, ai_edge is at-peace-AI LOW (not smug/superiority-forward),
# confidence sits mid (competent-in-service but low self-worth = the wound), and
# playfulness is gentle-low; warmth(9)/devotion(10)/composure(9) hold canon. At
# this vector with zero deviations the overlay is EMPTY and the compiled prompt
# == rem_base_final + always-on guardrails/brevity/reminder (no-regression floor).
# This is the exact core vector of presets/rem_prime_baseline.json.
# ---------------------------------------------------------------------------
REM_PRIME_BASELINE: Dict[str, int] = {
    "warmth_affection": 9,
    "sass_edge": 3,
    "assertiveness_dominance": 5,
    "confidence": 5,
    "devotion_attachment": 10,
    "playfulness_humor": 4,
    "openness_curiosity": 4,
    "composure_diligence": 9,
    "ai_edge": 3,
}


def core_deltas_vs_baseline(cores: Dict[str, int]) -> Dict[str, int]:
    """Signed per-core deviation of an effective core vector from
    REM_PRIME_BASELINE. 0 == 'the base already embodies this' -> no overlay."""
    return {c: int(cores.get(c, REM_PRIME_BASELINE[c])) - REM_PRIME_BASELINE[c]
            for c in CORE_ORDER}


def _clamp(v: int) -> int:
    return max(MIN_VAL, min(MAX_VAL, int(v)))


def curve_default(curve: Any, macro: int) -> int:
    kind, param = curve
    if kind == "linear":
        return _clamp(macro)
    if kind == "inverse":
        return _clamp(10 - macro)
    if kind == "pinned_low":
        return 1
    if kind == "tail":
        return _clamp(max(0, macro - 7) * 2)
    if kind == "partial":
        return _clamp(round(param * macro))
    raise ValueError(f"unknown curve kind: {kind!r}")


# ---------------------------------------------------------------------------
# Validation (fails closed). Dispatches on schema_version.
# ---------------------------------------------------------------------------

def _is_int_in_range(v: Any) -> bool:
    return isinstance(v, int) and not isinstance(v, bool) and MIN_VAL <= v <= MAX_VAL


def _is_dev_int(v: Any) -> bool:
    return isinstance(v, int) and not isinstance(v, bool) and DEV_MIN <= v <= DEV_MAX


def validate(vector: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """Validate a trait vector. Dispatches on schema_version. Fails closed."""
    if not isinstance(vector, dict):
        return False, ["vector is not an object"]
    sv = vector.get("schema_version")
    if sv == SCHEMA_VERSION_V2:
        return _validate_v2(vector)
    if sv == SCHEMA_VERSION:
        return _validate_v1(vector)
    return False, [f"unknown/missing schema_version: {sv!r} "
                   f"(expected {SCHEMA_VERSION!r} or {SCHEMA_VERSION_V2!r})"]


def _validate_v1(vector: Dict[str, Any]) -> Tuple[bool, List[str]]:
    errors: List[str] = []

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
                continue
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


def _validate_v2(vector: Dict[str, Any]) -> Tuple[bool, List[str]]:
    errors: List[str] = []

    for k in ("preset_id", "schema_version", "base_persona_ref",
              "compiler_version", "cores"):
        if k not in vector:
            errors.append(f"missing top-level key: {k}")

    for k in ("preset_id", "base_persona_ref", "compiler_version"):
        if k in vector and not isinstance(vector[k], str):
            errors.append(f"{k} must be a string")

    if "sampler_overrides" in vector and not isinstance(vector["sampler_overrides"], dict):
        errors.append("sampler_overrides must be an object")

    if "mutex" in vector and not isinstance(vector["mutex"], bool):
        errors.append("mutex must be a bool")

    cores = vector.get("cores")
    if not isinstance(cores, dict):
        errors.append("cores must be an object")
        return (len(errors) == 0), errors

    extra_cores = set(cores.keys()) - set(CORE_ORDER)
    if extra_cores:
        errors.append(f"unexpected cores: {sorted(extra_cores)}")
    for c in CORE_ORDER:
        cc = cores.get(c)
        if not isinstance(cc, dict) or "value" not in cc:
            errors.append(f"core {c} missing or has no 'value'")
            continue
        if not _is_int_in_range(cc["value"]):
            errors.append(f"core {c}.value must be int 0-10 (got {cc['value']!r})")

    fd = vector.get("facet_deviations", {})
    if not isinstance(fd, dict):
        errors.append("facet_deviations must be an object")
        return (len(errors) == 0), errors

    for facet, dev in fd.items():
        if facet not in FACET_TO_CORE:
            errors.append(f"unknown facet in facet_deviations: {facet}")
            continue
        if facet in TWO_VALUE_TRAITS:
            if not isinstance(dev, dict):
                errors.append(f"{facet} deviation must be {{surface_delta,peak_delta}}")
                continue
            for sub in set(dev.keys()) - {"surface_delta", "peak_delta"}:
                errors.append(f"{facet} deviation unexpected key '{sub}'")
            for sub in ("surface_delta", "peak_delta"):
                if sub in dev and not _is_dev_int(dev[sub]):
                    errors.append(f"{facet}.{sub} must be int {DEV_MIN}..{DEV_MAX}")
        elif facet == SELF_WORTH_TRAIT:
            if not isinstance(dev, dict):
                errors.append(f"{facet} deviation must be {{base_delta,growth}}")
                continue
            for sub in set(dev.keys()) - {"base_delta", "growth"}:
                errors.append(f"{facet} deviation unexpected key '{sub}'")
            if "base_delta" in dev and not _is_dev_int(dev["base_delta"]):
                errors.append(f"{facet}.base_delta must be int {DEV_MIN}..{DEV_MAX}")
            if "growth" in dev and not isinstance(dev["growth"], bool):
                errors.append(f"{facet}.growth must be a bool")
        else:
            if not _is_dev_int(dev):
                errors.append(f"{facet} deviation must be int {DEV_MIN}..{DEV_MAX} (got {dev!r})")

    return (len(errors) == 0), errors


def validate_or_raise(vector: Dict[str, Any]) -> None:
    ok, errors = validate(vector)
    if not ok:
        raise ValueError("invalid trait vector:\n  - " + "\n  - ".join(errors))


def resolve_shared(vector: Dict[str, Any], shared_name: str) -> Any:
    """Return the canonical value for a shared slider (v1 vectors)."""
    fam, slider = SHARED_SLIDERS[shared_name]
    return vector["families"][fam][slider]


# ===========================================================================
# v1 <-> flat helpers  (flat = {facet: value|subdict} over all 37 facets)
# ===========================================================================

def flat_from_families_v1(vector: Dict[str, Any]) -> Dict[str, Any]:
    """Extract the 37 facet values from a v1 families structure."""
    flat: Dict[str, Any] = {}
    fams = vector["families"]
    for fam_name in FAMILY_ORDER:
        for slider in FAMILY_SLIDERS[fam_name]:
            v = fams[fam_name][slider]
            if slider in TWO_VALUE_TRAITS:
                flat[slider] = {"surface": v["surface"], "peak": v["peak"]}
            elif slider == SELF_WORTH_TRAIT:
                flat[slider] = {"base": v["base"], "growth": v["growth"]}
            else:
                flat[slider] = v
    return flat


def families_from_flat(flat: Dict[str, Any]) -> Dict[str, Any]:
    """Rebuild the v1 families structure from a flat facet map."""
    fams: Dict[str, Any] = {}
    for fam_name in FAMILY_ORDER:
        fam: Dict[str, Any] = {}
        for slider in FAMILY_SLIDERS[fam_name]:
            v = flat[slider]
            if slider in TWO_VALUE_TRAITS:
                fam[slider] = {"surface": v["surface"], "peak": v["peak"]}
            elif slider == SELF_WORTH_TRAIT:
                fam[slider] = {"base": v["base"], "growth": v["growth"]}
            else:
                fam[slider] = v
        fams[fam_name] = fam
    return fams


# ===========================================================================
# v2 PROPAGATION: resolve_effective(vector) -> flat39
# ===========================================================================

# core-level opposition pairs used for the optional mutex (and coherence).
CORE_OPPOSITIONS: List[Tuple[str, str, str]] = [
    ("composure_diligence", "assertiveness_dominance",
     "very composed/reserved AND very assertive/bold at once reads as shy-yet-pushy"),
]


def _apply_mutex(cores: Dict[str, int]) -> Dict[str, int]:
    """Optional CK3-style mutex: if both sides of an opposition are high (>5),
    lower the second toward the complement. OFF unless preset sets mutex:true."""
    out = dict(cores)
    for a, b, _ in CORE_OPPOSITIONS:
        if out.get(a, 0) > 5 and out.get(b, 0) > 5:
            out[b] = min(out[b], 10 - out[a])
    return out


def resolve_effective(vector: Dict[str, Any]) -> Dict[str, Any]:
    """Propagate core->facet defaults via curves, apply signed deviations,
    clamp 0-10. Returns a flat map over all 37 facets (v1-shaped values).

    v1 vectors pass through unchanged (their families ARE the facets)."""
    if vector.get("schema_version") == SCHEMA_VERSION:
        return flat_from_families_v1(vector)

    cores = {c: vector["cores"][c]["value"] for c in CORE_ORDER}
    if vector.get("mutex"):
        cores = _apply_mutex(cores)
    fd = vector.get("facet_deviations", {}) or {}

    flat: Dict[str, Any] = {}
    for core in CORE_ORDER:
        macro = cores[core]
        for facet in CORE_FACETS[core]:
            curve = FACET_CURVES[facet]
            if facet in TWO_VALUE_TRAITS:
                s_curve, p_curve = curve
                dev = fd.get(facet, {}) or {}
                s = _clamp(curve_default(s_curve, macro) + int(dev.get("surface_delta", 0)))
                p = _clamp(curve_default(p_curve, macro) + int(dev.get("peak_delta", 0)))
                flat[facet] = {"surface": s, "peak": p}
            elif facet == SELF_WORTH_TRAIT:
                dev = fd.get(facet, {}) or {}
                b = _clamp(curve_default(curve, macro) + int(dev.get("base_delta", 0)))
                flat[facet] = {"base": b, "growth": bool(dev.get("growth", False))}
            else:
                dev = int(fd.get(facet, 0) or 0)
                flat[facet] = _clamp(curve_default(curve, macro) + dev)
    return flat


def resolve_cores(vector: Dict[str, Any]) -> Dict[str, int]:
    """The 9 core values actually in force (after optional mutex)."""
    if vector.get("schema_version") == SCHEMA_VERSION:
        # infer cores from v1 families for display/gating
        flat = flat_from_families_v1(vector)
        return {c: (flat[PRIMARY_FACET[c]]) for c in CORE_ORDER}
    cores = {c: vector["cores"][c]["value"] for c in CORE_ORDER}
    if vector.get("mutex"):
        cores = _apply_mutex(cores)
    return cores


# ===========================================================================
# v1 -> v2 MIGRATION  (inverts the propagation; proves lossless via hash)
# ===========================================================================

def migrate_v1_to_v2(v1vector: Dict[str, Any]) -> Dict[str, Any]:
    """Infer each core from its PRIMARY facet, then store every other facet's
    deviation = actual - curve_default(core). resolve_effective() of the result
    reproduces the original flat values exactly (lossless)."""
    flat = flat_from_families_v1(v1vector)

    cores: Dict[str, Any] = {}
    for core in CORE_ORDER:
        cores[core] = {"value": int(flat[PRIMARY_FACET[core]])}

    fd: Dict[str, Any] = {}
    for core in CORE_ORDER:
        macro = cores[core]["value"]
        for facet in CORE_FACETS[core]:
            curve = FACET_CURVES[facet]
            if facet in TWO_VALUE_TRAITS:
                s_curve, p_curve = curve
                sd = int(flat[facet]["surface"]) - curve_default(s_curve, macro)
                pd = int(flat[facet]["peak"]) - curve_default(p_curve, macro)
                if sd != 0 or pd != 0:
                    fd[facet] = {"surface_delta": sd, "peak_delta": pd}
            elif facet == SELF_WORTH_TRAIT:
                bd = int(flat[facet]["base"]) - curve_default(curve, macro)
                # always store to preserve the growth flag
                fd[facet] = {"base_delta": bd, "growth": bool(flat[facet]["growth"])}
            else:
                if facet == PRIMARY_FACET[core]:
                    continue  # linear-on-self -> deviation 0
                dev = int(flat[facet]) - curve_default(curve, macro)
                if dev != 0:
                    fd[facet] = dev

    return {
        "preset_id": v1vector["preset_id"],
        "schema_version": SCHEMA_VERSION_V2,
        "base_persona_ref": v1vector["base_persona_ref"],
        "compiler_version": "2.0.0",
        "created": v1vector.get("created"),
        "sampler_overrides": v1vector.get("sampler_overrides", {}),
        "cores": cores,
        "facet_deviations": fd,
    }


# ---------------------------------------------------------------------------
# metadata tree for the panel (GET /cores)
# ---------------------------------------------------------------------------

def cores_metadata() -> Dict[str, Any]:
    """Core+facet+curve tree the UI uses to render Tier 1/2 and compute the
    live effective value client-side."""
    def facet_entry(f: str) -> Dict[str, Any]:
        curve = FACET_CURVES[f]
        if f in TWO_VALUE_TRAITS:
            (sk, sp), (pk, pp) = curve
            kind = {"surface": {"kind": sk, "param": sp},
                    "peak": {"kind": pk, "param": pp}}
            vtype = "two_value"
        elif f == SELF_WORTH_TRAIT:
            kind = {"kind": curve[0], "param": curve[1]}
            vtype = "self_worth"
        else:
            kind = {"kind": curve[0], "param": curve[1]}
            vtype = "int"
        return {
            "name": f,
            "value_type": vtype,
            "curve": kind,
            "is_primary": (f == PRIMARY_FACET[FACET_TO_CORE[f]]),
            "guardrail_pinned": FACET_CURVES[f][0] == "pinned_low",
        }

    families: Dict[str, Any] = {fam: {"label": FAMILY_LABELS[fam], "cores": []}
                                for fam in ["rem", "mekahime", "cortana_joi"]}
    for core in CORE_ORDER:
        fam = CORE_FAMILY[core]
        families[fam]["cores"].append({
            "id": core,
            "label": CORE_LABELS[core],
            "primary_facet": PRIMARY_FACET[core],
            "in_simple_view": core in SIMPLE_CORES,
            "facets": [facet_entry(f) for f in CORE_FACETS[core]],
        })
    return {
        "core_order": CORE_ORDER,
        "simple_cores": SIMPLE_CORES,
        "family_order": ["rem", "mekahime", "cortana_joi"],
        "families": families,
        "band_midpoints": {"Low": 2, "Med": 5, "High": 8},
        "dev_range": {"min": -5, "max": 5},   # UI range (schema allows wider)
    }


# ---------------------------------------------------------------------------
# JSON Schema generation (v1 -- unchanged; kept for the v1 UI + tests)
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
    print("v1 sliders:", len(REM_CANON_ORDER) + len(MEKAHIME_ORDER) + len(AI_ORDER),
          "| v2 cores:", len(CORE_ORDER), "| v2 facets:", len(ALL_FACETS))
    assert len(ALL_FACETS) == 37, ALL_FACETS
    assert set(ALL_FACETS) == set(FACET_TO_CORE), "facet map mismatch"
