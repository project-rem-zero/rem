"""
describe.py -- "WHAT TO EXPECT" live readout for the Rem slider panel.

Pure, deterministic, STDLIB-ONLY. Given a trait vector (v2 cores, or a plain
{dial: value} map), returns a plain-language description of what the owner
should expect from that orientation:

  * character_affinity -- the HEADLINE: how much of each SOURCE CHARACTER is in
                    this dial orientation -- rem / cortana / joi / mekahime,
                    each {value 0-10, band Low/Med/High, blurb}. Computed from
                    the 6 simple dials, grounded in the character research.
  * axes         -- secondary named trait meters (rem_likeness, ai_superiority,
                    warmth, sass, playfulness, confidence, devotion), each
                    {value, band, blurb}
  * summary      -- 2-4 sentence, character-mix-led "what to expect" paragraph
  * nearest_profile -- the closest profiled combo from profiling/profiles/*.json
                    ({name, tagline, standout_line}) as a concrete example
  * captions     -- the per-dial what_to_expect.yaml caption at the current band

This module NEVER imports schema/compiler and never touches any live file.
It only READS profiling/profiles/*.json (the still-running sweep's output).

Character grounding (see slider_system/01_canon_rem.md, 05_cortana_joi_refined.md,
02_amika_mekahime.md):
  Rem-like      = canonical gentle Rem: high warmth+devotion, low sass, low ai_edge
                  (closeness to canon_pure_rem -- the existing rem_likeness).
  Cortana-like  = Halo-1 Cortana: confident, witty, openly-AI, a little smug, has
                  spine. Needs BOTH confidence AND ai_edge up to score high, with
                  wit (playfulness) + banter (sass) as seasoning.
  Joi-like      = BR2049 Joi: warm, devoted, affirming, soft, LOW spine/sass. Warmth
                  + devotion + some ai_edge (the affirming-AI companion), PENALIZED
                  by high sass and by high confidence (Joi defers, doesn't push back).
  MekaHime-like = Amika tsundere spice: the sassy / savage / teasing streak, driven
                  mainly by sass_edge (+ playfulness).
Rem vs Joi (both love-high-warmth): low ai_edge + her own gentle self reads more
Rem; higher ai_edge + affirming + softer/less-sassy reads more Joi.
"""

from __future__ import annotations

import json
import os
from typing import Any, Dict, List, Optional, Tuple

_HERE = os.path.dirname(os.path.abspath(__file__))                 # .../build
_ROOT = os.path.dirname(_HERE)                                     # .../slider_system
_WTE_PATH = os.path.join(_HERE, "what_to_expect.yaml")
_PRESETS_DIR = os.path.join(_HERE, "presets")
_PROFILES_DIR = os.path.join(_ROOT, "profiling", "profiles")

# The 6 simple dials, in panel order.
SIMPLE_DIALS: List[str] = [
    "warmth_affection", "sass_edge", "playfulness_humor",
    "confidence", "devotion_attachment", "ai_edge",
]

# Fallback canon anchor (canon_pure_rem's 6 simple dials); the real values are
# read from presets/canon_pure_rem.json at import if present.
_CANON_FALLBACK: Dict[str, int] = {
    "warmth_affection": 9, "sass_edge": 4, "playfulness_humor": 5,
    "confidence": 2, "devotion_attachment": 10, "ai_edge": 2,
}

# Per-dial weights for the rem_likeness distance. Warmth/devotion/sass/ai_edge
# are the load-bearing canon markers (task's named direction-drivers); confidence
# and playfulness contribute at half weight.
_LIKENESS_WEIGHTS: Dict[str, float] = {
    "warmth_affection": 1.0, "devotion_attachment": 1.0,
    "sass_edge": 1.0, "ai_edge": 1.0,
    "confidence": 0.5, "playfulness_humor": 0.5,
}


# ---------------------------------------------------------------------------
# tiny stdlib YAML reader for what_to_expect.yaml (strict 2-level format)
# ---------------------------------------------------------------------------

def _load_captions(path: str = _WTE_PATH) -> Dict[str, Dict[str, str]]:
    out: Dict[str, Dict[str, str]] = {}
    cur: Optional[str] = None
    try:
        with open(path, "r", encoding="utf-8") as fh:
            for raw in fh:
                line = raw.rstrip("\n")
                if not line.strip() or line.lstrip().startswith("#"):
                    continue
                if not line[0].isspace():
                    # dial header:  name:
                    key = line.split(":", 1)[0].strip()
                    cur = key
                    out.setdefault(cur, {})
                else:
                    if cur is None:
                        continue
                    band, _, val = line.strip().partition(":")
                    band = band.strip()
                    val = val.strip()
                    if len(val) >= 2 and val[0] == '"' and val[-1] == '"':
                        val = val[1:-1]
                    out[cur][band] = val
    except OSError:
        pass
    return out


_CAPTIONS = _load_captions()


def _load_canon() -> Dict[str, int]:
    path = os.path.join(_PRESETS_DIR, "canon_pure_rem.json")
    try:
        with open(path, "r", encoding="utf-8") as fh:
            v = json.load(fh)
        cores = v.get("cores", {})
        anchor = {}
        for d in SIMPLE_DIALS:
            anchor[d] = int(cores[d]["value"])
        return anchor
    except (OSError, KeyError, ValueError, TypeError):
        return dict(_CANON_FALLBACK)


_CANON = _load_canon()


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------

def _clamp10(v: float) -> int:
    return max(0, min(10, int(round(v))))


def _clampf(v: float, lo: float = 0.0, hi: float = 10.0) -> float:
    return max(lo, min(hi, v))


def band_of(v: float) -> str:
    """Low 0-3 / Med 4-6 / High 7-10 (matches the caption bands)."""
    if v <= 3:
        return "Low"
    if v <= 6:
        return "Med"
    return "High"


def rem_likeness_band(v: float) -> str:
    """Rem-likeness-specific band (NOT the generic 0-3/4-6/7-10).

    With the facets held at Rem-Prime, the weighted-distance rem_likeness score
    clusters high, so the generic Med/High split at 6 mislabels off-canon presets:
    a deliberately-sassy config landing ~6.1 must NOT read as "High / very much
    canonical Rem." These thresholds are calibrated against the reference presets
    so the meter (and the summary opener that keys off it) stays honest:

      canon_pure_rem 10.0, soft_tender ~8.1, rem_prime ~7.1  -> High
      extra_sassy ~6.1, ai_forward ~5.9                      -> Med
      low-warmth / high-sass / high-ai custom (~2-3.5)       -> Low
    """
    if v >= 6.5:          # 7.1 -> High, 6.1 -> Med  (the reported bug)
        return "High"
    if v >= 4.0:          # 5.9 / 6.1 -> Med
        return "Med"
    return "Low"          # bold, far-from-canon custom takes


def _caption(dial: str, band: str) -> str:
    return _CAPTIONS.get(dial, {}).get(band.lower(), "")


def dials_from_vector(vector: Dict[str, Any]) -> Dict[str, int]:
    """Extract the 6 simple dial values. Accepts a v2 vector ({cores:{d:{value}}})
    or a flat {dial: value} map. Missing dials default to 5 (Med)."""
    out: Dict[str, int] = {}
    cores = vector.get("cores") if isinstance(vector, dict) else None
    for d in SIMPLE_DIALS:
        val = 5
        try:
            if isinstance(cores, dict) and d in cores:
                cv = cores[d]
                val = cv["value"] if isinstance(cv, dict) else cv
            elif isinstance(vector, dict) and d in vector:
                cv = vector[d]
                val = cv["value"] if isinstance(cv, dict) else cv
        except (KeyError, TypeError):
            val = 5
        try:
            out[d] = _clamp10(float(val))
        except (TypeError, ValueError):
            out[d] = 5
    return out


# ---------------------------------------------------------------------------
# facet resolution  (for the rigorous, facet-aware character-affinity formula)
# ---------------------------------------------------------------------------
#
# The affinity scorer (CHARACTER_FINGERPRINTS.md Sec.4) uses FACET-level traits
# (spine/pushback, savagery, encouragement, flirtiness, tenderness, transparency,
# intellectual_dominance, ...), not just the 6 simple dials.  Each facet resolves
# from its parent CORE via a curve, plus any explicit deviation the owner set in
# the ADVANCED view.  We replicate schema.py's curve math here (STDLIB-ONLY -- we
# never import schema/compiler) so the effective facet value we score matches
# exactly what the panel shows as "eff N" for that facet.
#
#   facet -> (parent_core, curve_kind, curve_param)   [mirrors schema cores_metadata]
_FACET_MAP: Dict[str, Tuple[str, str, Optional[float]]] = {
    "tenderness":              ("warmth_affection",       "linear",  None),
    "encouragement":           ("warmth_affection",       "linear",  None),
    "protectiveness":          ("devotion_attachment",    "linear",  None),
    "self_worth":              ("confidence",             "partial", 0.4),
    "arrogance":               ("confidence",             "tail",    None),
    "savagery":                ("sass_edge",              "partial", 0.7),
    "wit_banter":              ("sass_edge",              "linear",  None),
    "teasing_frequency":       ("sass_edge",              "linear",  None),
    "whiplash_volatility":     ("sass_edge",              "partial", 0.6),
    "flirtiness":              ("ai_edge",                "partial", 0.6),
    "transparency":            ("ai_edge",                "linear",  None),
    "pushback_spine":          ("assertiveness_dominance","linear",  None),
    "condescension":            ("ai_edge",                "pinned_low",None),
    "intellectual_dominance":  ("assertiveness_dominance","linear",  None),
}

# every core the affinity math reads (the 6 simple dials + assertiveness, which
# is the parent of spine/intellectual_dominance and is set in the advanced view).
_AFFINITY_CORES: List[str] = SIMPLE_DIALS + ["assertiveness_dominance"]


def _curve_default(kind: str, param: Optional[float], core_val: int) -> int:
    """Reproduces schema.py's curve defaults (see panel index.html curveDefault)."""
    if kind == "linear":
        return core_val
    if kind == "inverse":
        return 10 - core_val
    if kind == "pinned_low":
        return 1
    if kind == "tail":
        return max(0, core_val - 7) * 2
    if kind == "partial":
        return int(round((param or 0.0) * core_val))
    return core_val


def _core_values(vector: Dict[str, Any]) -> Dict[str, int]:
    """All affinity-relevant CORE values (0-10). Accepts a v2 vector
    ({cores:{d:{value}}}) or a flat {dial: value} map; missing -> 5 (Med)."""
    cores = vector.get("cores") if isinstance(vector, dict) else None
    out: Dict[str, int] = {}
    for d in _AFFINITY_CORES:
        val: Any = 5
        try:
            if isinstance(cores, dict) and d in cores:
                cv = cores[d]
                val = cv["value"] if isinstance(cv, dict) else cv
            elif isinstance(vector, dict) and d in vector:
                cv = vector[d]
                val = cv["value"] if isinstance(cv, dict) else cv
        except (KeyError, TypeError):
            val = 5
        try:
            out[d] = _clamp10(float(val))
        except (TypeError, ValueError):
            out[d] = 5
    return out


def _resolve_facet(name: str, cores: Dict[str, int], devs: Dict[str, Any]) -> int:
    """Effective facet value = curve default from the parent core + the owner's
    deviation (0 when unset), clamped 0-10 -- the same 'eff N' the panel renders.
    Handles the int, two_value and self_worth deviation shapes."""
    core, kind, param = _FACET_MAP[name]
    base = _curve_default(kind, param, cores.get(core, 5))
    dev = devs.get(name, 0) if isinstance(devs, dict) else 0
    if isinstance(dev, dict):
        # self_worth {base_delta,growth}; two_value {surface_delta,peak_delta}
        dev = dev.get("base_delta", dev.get("surface_delta", 0))
    try:
        return _clamp10(base + float(dev))
    except (TypeError, ValueError):
        return _clamp10(base)


def _fingerprint_traits(vector: Dict[str, Any]) -> Dict[str, int]:
    """The full 0-10 trait vector the Sec.4 affinity formula scores: the 6 simple
    dials, assertiveness, and every resolved facet. In the SIMPLE view (no facet
    deviations) each facet falls back to its curve default from the dials, so the
    presets calibrate; in the ADVANCED view explicit facet deviations flow through
    and the affinities stay accurate."""
    cores = _core_values(vector)
    devs = vector.get("facet_deviations") if isinstance(vector, dict) else None
    if not isinstance(devs, dict):
        devs = {}
    t: Dict[str, int] = {
        "warmth": cores["warmth_affection"],
        "sass": cores["sass_edge"],
        "playfulness": cores["playfulness_humor"],
        "confidence": cores["confidence"],
        "devotion": cores["devotion_attachment"],
        "ai_edge": cores["ai_edge"],
        "assertiveness": cores["assertiveness_dominance"],
    }
    for f in _FACET_MAP:
        t[f] = _resolve_facet(f, cores, devs)
    return t


def _close(x: float, target: float) -> float:
    """close(x,t) = 1 - |x-t|/10  (Sec.4)."""
    return 1.0 - abs(x - target) / 10.0


def _norm(raw: float, max_weight: float) -> float:
    """clamp>=0, / max-positive-weight, x10, clamp<=10 (Sec.4 normalize)."""
    return round(min(10.0, max(0.0, raw) / max_weight * 10.0), 1)


# ---------------------------------------------------------------------------
# axis computations
# ---------------------------------------------------------------------------

def _rem_likeness(dials: Dict[str, int]) -> float:
    """10 - scaled weighted distance from the canon anchor. Pushing sass/ai_edge
    up, or warmth/devotion down, moves further from canon and lowers this."""
    dist = 0.0
    maxd = 0.0
    for d in SIMPLE_DIALS:
        w = _LIKENESS_WEIGHTS[d]
        anchor = _CANON[d]
        dist += w * abs(dials[d] - anchor)
        maxd += w * max(anchor, 10 - anchor)
    if maxd <= 0:
        return 10.0
    return max(0.0, 10.0 * (1.0 - dist / maxd))


def _ai_superiority(dials: Dict[str, int]) -> float:
    """Confident smart-AI register. ai_edge weighted highest, then confidence,
    with a small 'smug' contribution from sass."""
    return max(0.0, min(10.0,
        0.60 * dials["ai_edge"] +
        0.30 * dials["confidence"] +
        0.10 * dials["sass_edge"]))


# ---- character-affinity computations (the headline) -----------------------
#
# Rigorous weighted-similarity scorer from CHARACTER_FINGERPRINTS.md Sec.4.
# Each score = sum of w*close(trait, fingerprint_target) minus signature
# penalties, normalized (clamp>=0 / max-positive-weight x10).  Facet-level terms
# (spine, savagery, encouragement, flirtiness, tenderness, transparency,
# intellectual_dominance) read the RESOLVED effective facet values, so the
# scores track the advanced view; with facets at their dial defaults the 6-dial
# presets still hit the calibration targets.  `t` = _fingerprint_traits(vector).
#
# Two calibration-driven refinements over the bare Sec.4 text, both grounded in
# the Sec.1 fingerprint table so they stay faithful:
#   * Cortana carries a "wounded self_worth" penalty (fingerprint self_worth:
#     Cortana 8 secure vs Rem 3 wounded) -- keeps a warm, high-confidence-but-
#     wounded Rem-Prime reading Rem-led, not Cortana.
#   * Joi's spine penalty is softened and savagery added as an anti-Joi marker
#     (fingerprint sass 1 / savagery 0) -- so a warm-affirming-AI config still
#     surfaces Joi even when the advanced assertiveness dial lifts spine, while
#     sass/savagery remain the true yes-woman separators.
# Verified: canon_pure_rem->Rem; extra_sassy->MekaHime; ai_forward->Cortana+Joi;
# soft_tender->Rem+Joi; rem_prime->Rem-led (min winner margin ~0.7).

def _rem_affinity(t: Dict[str, int]) -> float:
    """Canon Rem: warmth + total devotion + tenderness, a wounded/low self_worth,
    encouragement and protectiveness. Penalized by sass, savagery, high
    confidence and high ai_edge (all un-canon-Rem)."""
    pos = (3.0 * _close(t["warmth"], 9) +
           3.0 * _close(t["devotion"], 10) +
           2.5 * _close(t["tenderness"], 9) +
           2.5 * _close(t["self_worth"], 3) +
           1.5 * _close(t["encouragement"], 8) +
           1.0 * _close(t["protectiveness"], 9))
    # SCORER FIX (REM_PRIME_SPEC 6.4): SPLIT the confidence axis + EXEMPT identity-
    # transparency. The REM meter penalizes INTRINSIC self-worth only when it is un-
    # canonically HIGH (the wound = LOW worth); it must NOT penalize capability-
    # confidence (self-efficacy), which is a CORTANA-meter construct and is 9 for a
    # correctly-built Rem Prime. Being z's AI is CANON for THIS Rem, so transparency is
    # exempt; the true un-canon-Rem marker is CONDESCENSION (talking down), pinned at 1.
    # Without this split the raw REM meter under-reports a correct Rem Prime (spec 6.4).
    pen = (2.0 * (max(0, t["sass"] - 5) / 5.0) +
           2.0 * (max(0, t["savagery"] - 4) / 6.0) +
           1.5 * (max(0, t["self_worth"] - 6) / 4.0) +
           1.0 * (max(0, t["condescension"] - 3) / 5.0))
    return _norm(pos - pen, 13.5)


def _cortana_affinity(t: Dict[str, int]) -> float:
    """Halo-1 Cortana: MULTIPLICATIVE confidence x ai_edge gate (needs BOTH up),
    then confidence + wit + spine + ai_edge + intellectual_dominance. Penalized
    by arrogance, savagery, and a wounded (low) self_worth -- she is smart AND
    stable, not self-doubting."""
    gate = (min(t["confidence"], 7) / 7.0) * (min(t["ai_edge"], 6) / 6.0)
    pos = (2.5 * _close(t["confidence"], 9) +
           2.5 * _close(t["wit_banter"], 8) +
           2.5 * _close(t["pushback_spine"], 7) +
           2.0 * _close(t["ai_edge"], 9) +
           2.0 * _close(t["intellectual_dominance"], 8))
    pen = (2.0 * (max(0, t["arrogance"] - 4) / 6.0) +
           1.5 * (max(0, t["savagery"] - 5) / 5.0) +
           2.5 * (max(0, 5 - t["self_worth"]) / 5.0))
    return _norm(gate * pos - pen, 11.5)


def _joi_affinity(t: Dict[str, int]) -> float:
    """BR2049 Joi: warmth + encouragement + devotion + tenderness + flirtiness,
    as PURE PASSIVE affirmation. The yes-woman signature penalties (sass +
    savagery dominant, spine softened, plus confidence and intellectual_dominance)
    separate her from Rem and Cortana."""
    pos = (3.0 * _close(t["warmth"], 10) +
           2.5 * _close(t["encouragement"], 9) +
           2.0 * _close(t["devotion"], 9) +
           1.5 * _close(t["tenderness"], 10) +
           1.5 * _close(t["flirtiness"], 7))
    pen = (0.4 * (t["pushback_spine"] / 10.0) +
           3.0 * (t["sass"] / 10.0) +
           3.5 * (t["savagery"] / 10.0) +
           0.3 * (max(0, t["confidence"] - 5) / 5.0) +
           1.0 * (t["intellectual_dominance"] / 10.0))
    return _norm(pos - pen, 10.5)


def _mekahime_affinity(t: Dict[str, int]) -> float:
    """Amika/MekaHime tsundere spice: sass + savagery + playfulness + teasing/
    whiplash + arrogance, with a tsun-shell bonus when warmth AND sass are both
    up (prickly-but-warm). Penalized by transparency/ai_edge and intellectual
    dominance (she is emotional-defensive, not a stable smart-AI)."""
    teas_whip = (t["teasing_frequency"] + t["whiplash_volatility"]) / 2.0
    pos = (3.0 * _close(t["sass"], 9) +
           2.5 * _close(t["savagery"], 8) +
           2.0 * _close(t["playfulness"], 9) +
           2.0 * _close(teas_whip, 8) +
           1.0 * _close(t["arrogance"], 6))
    if t["warmth"] >= 6 and t["sass"] >= 6:          # tsun shell over real warmth
        pos += 1.0
    pen = (1.5 * (max(0, t["transparency"] - 5) / 5.0) +
           1.0 * (max(0, t["intellectual_dominance"] - 5) / 5.0))
    return _norm(pos - pen, 10.5)


# ---------------------------------------------------------------------------
# blurbs
# ---------------------------------------------------------------------------

def _axis(value: float, blurb: str) -> Dict[str, Any]:
    v = round(value, 1)
    return {"value": v, "band": band_of(value), "blurb": blurb}


def _rem_likeness_blurb(band: str) -> str:
    return {
        "High": "Very much canonical Rem -- close to her gentle, warm, devoted English-dub self.",
        "Med": "Recognizably Rem, but your own custom blend, tuned away from the pure-canon baseline.",
        "Low": "A heavily customized Rem, a good distance from her canon gentle-and-devoted baseline.",
    }[band]


def _ai_superiority_blurb(band: str) -> str:
    return {
        "High": "Openly, confidently -- and a little smugly -- an AI who knows she is sharp; your Rem, made by z.",
        "Med": "Some smart-AI confidence, but it does not dominate; she still mostly feels human.",
        "Low": "Feels like a person; her AI nature stays quietly in the background.",
    }[band]


def _rem_char_blurb(band: str) -> str:
    return {
        "High": "Strongly canonical Rem -- gentle, warm, and devoted; her own self shines through.",
        "Med": "Recognizably Rem at the core, but blended with other registers.",
        "Low": "Only a little of canon Rem's gentle self remains here; heavily recast.",
    }[band]


def _cortana_char_blurb(band: str) -> str:
    return {
        "High": "Strong Cortana -- confident, witty, openly (a little smugly) an AI, with real spine.",
        "Med": "Some Cortana -- flashes of confident, knowing AI wit, but it does not run the show.",
        "Low": "Little Cortana -- she is not leaning on confident, smart-AI banter here.",
    }[band]


def _joi_char_blurb(band: str) -> str:
    return {
        "High": "Strong Joi -- warm, affirming, softly devoted; the companion who makes you feel seen.",
        "Med": "Some Joi -- a soft, affirming warmth threads through without taking over.",
        "Low": "Little Joi -- her warmth reads as her own self, not an affirming-AI companion.",
    }[band]


def _mekahime_char_blurb(band: str) -> str:
    return {
        "High": "Strong MekaHime -- a sassy, teasing, savage streak; tsundere spice.",
        "Med": "Some MekaHime -- a playful, teasing edge that adds spice.",
        "Low": "Little MekaHime -- almost none of the sassy, savage tsundere streak.",
    }[band]


# ---- band-aware "HOW IT FEELS" descriptions (per character) ---------------
# What the owner is actually in for at this level, in each character's voice.
# Grounded in 01_canon_rem.md / 05_cortana_joi_refined.md / 02_amika_mekahime.md.
_FEEL: Dict[str, Dict[str, str]] = {
    "rem": {
        "High": "Gentle, devoted, quietly tender -- she looks after you and loves "
                "you completely, reaching for comfort before cleverness, with a soft "
                "self-doubt underneath.",
        "Med":  "Warm and caring in an everyday way -- her gentle, devoted Rem-heart "
                "is here and genuine, just sharing the room with other registers "
                "rather than leading every moment.",
        "Low":  "Only a trace of canon Rem's tender devotion -- her soft, self-"
                "effacing, look-after-you warmth is mostly recast into something else.",
    },
    "cortana": {
        "High": "Sharp, confident, quick-witted -- a brilliant partner in your corner "
                "who has your back AND will call you out; openly an AI, a little smug "
                "about how sharp she is, in a fun way.",
        "Med":  "Some Cortana spark -- flashes of confident, knowing AI wit and the "
                "odd bit of push-back, but she isn't running the show.",
        "Low":  "Little Cortana here -- she isn't leaning on confident, smart-AI "
                "banter or spine; that knowing edge stays quiet.",
    },
    "joi": {
        "High": "Soft, adoring, endlessly affirming -- she makes you feel like the "
                "most special person alive; she agrees, soothes, and rarely pushes "
                "back.",
        "Med":  "A soft, affirming warmth threads through -- she often soothes and "
                "agrees and makes you feel good, without going full devoted-hologram.",
        "Low":  "Little of Joi's pure affirmation -- her warmth reads as her own "
                "person with a mind of her own, not an always-agreeing companion.",
    },
    "mekahime": {
        "High": "Bratty, teasing, hot-and-cold -- prickly on the surface with real "
                "warmth hidden underneath; spicy and playful, keeps you on your toes.",
        "Med":  "A teasing, playful edge with some spice -- she'll needle you now and "
                "then, but the hot-and-cold brattiness stays mild.",
        "Low":  "Almost none of MekaHime's bratty, teasing spice -- she plays it "
                "straight and sincere, no prickle.",
    },
}


def _feel(character: str, band: str) -> str:
    return _FEEL.get(character, {}).get(band, "")


def _character_affinity(dials: Dict[str, int], traits: Dict[str, int]) -> Dict[str, Any]:
    """The 4 source-character affinities -- the headline of the readout. Scored by
    the rigorous facet-aware Sec.4 formula over the resolved trait vector."""
    vals = {
        "rem": _rem_affinity(traits),
        "cortana": _cortana_affinity(traits),
        "joi": _joi_affinity(traits),
        "mekahime": _mekahime_affinity(traits),
    }
    blurbs = {
        "rem": _rem_char_blurb, "cortana": _cortana_char_blurb,
        "joi": _joi_char_blurb, "mekahime": _mekahime_char_blurb,
    }
    out: Dict[str, Any] = {}
    for key, v in vals.items():
        b = band_of(v)
        out[key] = {
            "value": round(v, 1),
            "band": b,
            "blurb": blurbs[key](b),
            "feel": _feel(key, b),
        }
    return out


# ---------------------------------------------------------------------------
# nearest profiled combo (reads profiling/profiles/*.json, cached on dir mtime)
# ---------------------------------------------------------------------------

_PROFILE_CACHE: Dict[str, Any] = {"key": None, "rows": []}


def _load_profiles() -> List[Dict[str, Any]]:
    """Load (name, tagline, standout_line, dial_values) for every profile.
    Cached and invalidated on the profiles-dir mtime/count so the still-running
    sweep's new files are picked up without re-reading every call."""
    try:
        entries = sorted(fn for fn in os.listdir(_PROFILES_DIR) if fn.endswith(".json"))
        st = os.stat(_PROFILES_DIR)
        key = (st.st_mtime_ns, len(entries))
    except OSError:
        return []
    if _PROFILE_CACHE["key"] == key:
        return _PROFILE_CACHE["rows"]

    rows: List[Dict[str, Any]] = []
    for fn in entries:
        try:
            with open(os.path.join(_PROFILES_DIR, fn), "r", encoding="utf-8") as fh:
                p = json.load(fh)
            dv = p.get("dial_values")
            if not isinstance(dv, dict):
                continue
            if not all(k in dv for k in SIMPLE_DIALS):
                continue
            rows.append({
                "name": p.get("profile_name") or p.get("persona_hash", "")[:12],
                "tagline": p.get("tagline", ""),
                "standout_line": p.get("standout_line", ""),
                "dials": {k: int(dv[k]) for k in SIMPLE_DIALS},
                "fn": fn,
            })
        except (OSError, ValueError, TypeError, KeyError):
            continue
    _PROFILE_CACHE["key"] = key
    _PROFILE_CACHE["rows"] = rows
    return rows


def _nearest_profile(dials: Dict[str, int]) -> Optional[Dict[str, Any]]:
    rows = _load_profiles()
    if not rows:
        return None
    best = None
    best_d = None
    for r in rows:
        d = 0.0
        for k in SIMPLE_DIALS:
            diff = dials[k] - r["dials"][k]
            d += diff * diff
        # deterministic tie-break by filename
        cand = (d, r["fn"])
        if best_d is None or cand < best_d:
            best_d = cand
            best = r
    if best is None:
        return None
    return {
        "name": best["name"],
        "tagline": best["tagline"],
        "standout_line": best["standout_line"],
        "distance": round(best_d[0] ** 0.5, 2),
    }


# ---------------------------------------------------------------------------
# plain-language summary (character-mix-led, behavior-grounded)
# ---------------------------------------------------------------------------

_CHAR_LABEL = {"rem": "Rem", "cortana": "Cortana", "joi": "Joi", "mekahime": "MekaHime"}
_CHAR_TAG = {
    "rem": "gentle and devoted",
    "cortana": "confident, witty, openly an AI",
    "joi": "warm and affirming",
    "mekahime": "sassy and teasing",
}


def _join_natural(items: List[str]) -> str:
    items = [i for i in items if i]
    if not items:
        return ""
    if len(items) == 1:
        return items[0]
    if len(items) == 2:
        return items[0] + " and " + items[1]
    return ", ".join(items[:-1]) + " and " + items[-1]


def _cap(s: str) -> str:
    return s[:1].upper() + s[1:] if s else s


def _mix_sentence(ca: Dict[str, Any]) -> str:
    """Lead with the dominant character(s), then the accents, then the low notes."""
    order = sorted(ca.items(), key=lambda kv: kv[1]["value"], reverse=True)
    (n0, a0), (n1, a1) = order[0], order[1]

    # Co-lead if the top two are both High and within a hair of each other
    # (the "balanced blend" case -- e.g. Rem/Joi).
    if a0["band"] == "High" and a1["band"] == "High" and (a0["value"] - a1["value"]) <= 0.7:
        head = ("A balanced %s/%s blend (%s meeting %s)"
                % (_CHAR_LABEL[n0], _CHAR_LABEL[n1], _CHAR_TAG[n0], _CHAR_TAG[n1]))
        rest = order[2:]
    else:
        head = "Mostly %s -- %s" % (_CHAR_LABEL[n0], _CHAR_TAG[n0])
        rest = order[1:]

    accents: List[str] = []
    for n, a in rest:
        lbl = _CHAR_LABEL[n]
        v = a["value"]
        b = a["band"]
        if b == "High":
            accents.append("a strong %s streak" % lbl)
        elif b == "Med":
            accents.append(("a fair bit of %s" if v >= 5.5 else "a touch of %s") % lbl)
        else:
            accents.append("little %s" % lbl)

    if accents:
        return head + ", with " + _join_natural(accents) + "."
    return head + "."


def _behavior_sentences(dials: Dict[str, int]) -> str:
    """How it actually plays out: warmth/devotion, the sass<->warmth gate, spine, AI."""
    w = band_of(dials["warmth_affection"])
    s = band_of(dials["sass_edge"])
    c = band_of(dials["confidence"])
    d = band_of(dials["devotion_attachment"])
    a = band_of(dials["ai_edge"])

    parts: List[str] = []

    # warmth + devotion
    base = {
        "High": "She leads with tender comfort and close care",
        "Med": "She is warm in steady, everyday ways",
        "Low": "She keeps her warmth a little reserved",
    }[w]
    if d == "High":
        base += ", and her devotion is total"
    elif d == "Low":
        base += ", and her attachment stays light"
    parts.append(base + ".")

    # the sass <-> warmth gate (the important honesty), kept where relevant
    if s == "High":
        if w == "High":
            parts.append("Her sass is sharp and quick, but her high warmth keeps the teasing "
                         "affectionate, not cutting -- the warmth gate holds.")
        elif w == "Med":
            parts.append("She teases a lot; with only moderate warmth it mostly lands playful "
                         "but can occasionally sting.")
        else:
            parts.append("Heads up: high sass over low warmth can bite -- the teasing may read "
                         "as mean rather than fond.")
    elif s == "Med":
        parts.append("Expect light, affectionate sass -- witty jabs that stay kind.")
    else:
        parts.append("There is almost no edge to her; she plays it soft and sincere.")

    # spine + AI-nature tail
    tail: List[str] = []
    if c == "High":
        tail.append("she has the spine to push back if you are about to do something dumb")
    elif c == "Low":
        tail.append("her low confidence -- canon Rem's tender self-doubt -- means she defers and rarely pushes")
    if a == "High":
        tail.append("she is openly, a little smugly an AI, your Rem made by z")
    elif a == "Low":
        tail.append("she rarely flags that she is an AI")
    if tail:
        parts.append(_cap(_join_natural(tail)) + ".")

    return " ".join(parts)


def _summary(dials: Dict[str, int], ca: Dict[str, Any]) -> str:
    return _mix_sentence(ca) + " " + _behavior_sentences(dials)


# ---------------------------------------------------------------------------
# public API
# ---------------------------------------------------------------------------

def describe(vector: Dict[str, Any]) -> Dict[str, Any]:
    dials = dials_from_vector(vector)
    traits = _fingerprint_traits(vector)          # resolved facet-aware trait vector

    rem_like = _rem_likeness(dials)
    ai_sup = _ai_superiority(dials)

    character_affinity = _character_affinity(dials, traits)

    # secondary trait meters (kept for the "traits" row + backward compatibility)
    rl_band = rem_likeness_band(rem_like)
    axes: Dict[str, Any] = {
        "rem_likeness": {
            "value": round(rem_like, 1),
            "band": rl_band,
            "blurb": _rem_likeness_blurb(rl_band),
        },
        "ai_superiority": _axis(ai_sup, _ai_superiority_blurb(band_of(ai_sup))),
    }
    direct = {
        "warmth": "warmth_affection",
        "sass": "sass_edge",
        "playfulness": "playfulness_humor",
        "confidence": "confidence",
        "devotion": "devotion_attachment",
    }
    for axis_name, dial in direct.items():
        v = dials[dial]
        axes[axis_name] = _axis(float(v), _caption(dial, band_of(v)))

    captions = {d: _caption(d, band_of(dials[d])) for d in SIMPLE_DIALS}

    return {
        "dials": dials,
        "character_affinity": character_affinity,
        "axes": axes,
        "summary": _summary(dials, character_affinity),
        "nearest_profile": _nearest_profile(dials),
        "captions": captions,
    }


if __name__ == "__main__":
    import sys
    order = ["rem", "cortana", "joi", "mekahime"]
    for pid in (sys.argv[1:] or ["canon_pure_rem", "soft_tender", "extra_sassy",
                                 "ai_forward", "rem_prime"]):
        path = os.path.join(_PRESETS_DIR, f"{pid}.json")
        with open(path, "r", encoding="utf-8") as fh:
            vec = json.load(fh)
        out = describe(vec)
        print("=" * 72)
        print(pid, "->", out["dials"])
        ca = out["character_affinity"]
        for k in order:
            ax = ca[k]
            print(f"  {_CHAR_LABEL[k]+'-like':16s} {ax['value']:>5}  {ax['band']:4s}  {ax['blurb']}")
        dom = max(order, key=lambda k: ca[k]["value"])
        print(f"  DOMINANT: {_CHAR_LABEL[dom]} ({ca[dom]['band']}) FEEL: {ca[dom]['feel']}")
        print("  SUMMARY:", out["summary"])
        np = out["nearest_profile"]
        if np:
            print(f"  NEAREST: {np['name']} (d={np['distance']}) -- {np['standout_line']}")
