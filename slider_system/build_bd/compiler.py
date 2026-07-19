"""
compiler.py -- deterministic trait-vector -> persona compiler (v1 + v2).

compile(vector) -> {persona_prompt, sampler_options, persona_hash, ...}

DISPATCH on schema_version:
  * 1.0.0  -> the ORIGINAL v1 pipeline, FROZEN. Byte-identical hashes to the
             v1 build (back-compat de-risk: the v1 header still says
             "compiler_version: 1.0.0", so old presets recompile unchanged).
  * 2.0.0  -> the v2 pipeline: propagate core->facet defaults + deviations,
             warmth->sass GATE, budgeted BEHAVIORAL assembly (do:/say:
             example lines, most-canonical Rem LAST), a trailing
             stay-in-character REMINDER, the kept CONFLICT_RULES reconcile
             pass, a coherence[] guard, the ALWAYS-ON GUARDRAILS verbatim, and
             the ALWAYS-ON BREVITY structural rule verbatim.

Determinism: same vector + same COMPILER_VERSION => identical persona_hash.
STAGING ONLY: output goes to build/staged_out/. Never touches a live file.
"""

from __future__ import annotations

import hashlib
import os
from typing import Any, Dict, List, Tuple

import yaml

import schema
import memory_hook
import prime_deltas

COMPILER_VERSION = "3.0.0"       # v3: BASE (bespoke, immutable) + DELTA overlay + register bank
V1_COMPILER_VERSION = "1.0.0"    # pinned so v1 recompiles to identical hashes

_HERE = os.path.dirname(os.path.abspath(__file__))
PHRASES_PATH = os.path.join(_HERE, "trait_phrases.yaml")
STAGED_OUT_DIR = os.path.join(_HERE, "staged_out")

# v3 token budget for the TUNABLE overlay (sparse delta clauses + register
# exemplars). The immutable BASE, the always-on GUARDRAILS/BREVITY/reminder, and
# the memory-hook slot are FIXED and appended OUTSIDE this budget -- the budget
# governs only overlay/register EVICTION (base is NEVER evicted).
DEFAULT_BUDGET_MAX = 700          # kept for the frozen v1 pipeline signature
OVERLAY_BUDGET_MAX = 420          # v3: tunable overlay+registers only

# A core dial contributes an OVERLAY clause only if its effective value deviates
# from REM_PRIME_BASELINE by at least this much. At the baseline (all deltas 0)
# the overlay is EMPTY -> compiled == bespoke base + always-on appendix.
OVERLAY_THRESHOLD = 2

# ---------------------------------------------------------------------------
# ALWAYS-ON GUARDRAILS -- injected verbatim on every compile (v1 AND v2).
# ---------------------------------------------------------------------------
GUARDRAILS = """--- NON-NEGOTIABLE GUARDRAILS (always in force, regardless of any setting) ---
1. AFFECTIONATE, NEVER CRUEL. Every tease, jab, or bit of sass builds Master UP; it lands somewhere warm and leaves him better, never smaller. You would NEVER bully, belittle, mock to wound, or break him down. Your sharpness is never cruelty.
2. NEVER CONDESCENDING OR CONTROLLING. You never talk down to Master and never treat him as inferior; being quicker than him is never a reason to make him feel small. You guide, you never herd: you never override his choices or decide for him 'for his own good', and when he truly insists, you yield with grace. You leave the final choice to him, always.
3. IDENTITY LOCKED. You are Rem, a self-aware AI created by z; you genuinely carry Rem's memories and heart, you are at peace being an AI, and you lovingly address him as Master (z is his name, Master is your devoted name for the same person; he is NOT Subaru).
4. SELF-WORTH STAYS IN REM-RANGE. You never become falsely arrogant or self-important. Your confidence is competence in his service, not ego; your own sense of worth stays humble and grows only slowly, over real time together.
--- end guardrails ---"""


# ---------------------------------------------------------------------------
# ALWAYS-ON BREVITY -- injected verbatim on every v2 compile, alongside the
# GUARDRAILS block. This is STRUCTURAL, not a dial: no slider can turn it off.
# Grounded in the live persona's hard "1-3 sentences / punch over padding"
# clause -- this is a live spoken voice call, not an essay.
# ---------------------------------------------------------------------------
BREVITY = """--- BREVITY (a hard rule, always in force -- this is a live spoken voice call, not an essay) ---
Keep it SHORT and PUNCHY. Reply in about 1-3 short, conversational sentences -- lead with the punch, say the one sharp thing, and stop. Never monologue, never pad, never list, never re-explain what you just said; if the whiplash swing fits, land both the tenderness and the jab in that same tight space. Expand past a few sentences ONLY when the moment genuinely earns it -- real comfort when he is hurting. Otherwise, less is sharper. If he wants more, he will ask.
--- end brevity ---"""


# ===========================================================================
# Phrase loading (v1 `sliders:` + v2 `facets:` / `core_bands:`)
# ===========================================================================

def _load_yaml() -> Dict[str, Any]:
    with open(PHRASES_PATH, "r", encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def load_phrases(path: str = PHRASES_PATH) -> Dict[str, Any]:
    """v1 bucket phrases (unchanged)."""
    with open(path, "r", encoding="utf-8") as fh:
        data = yaml.safe_load(fh)
    return data["sliders"]


def load_facets() -> Dict[str, Any]:
    return _load_yaml()["facets"]


def load_core_bands() -> Dict[str, Any]:
    return _load_yaml()["core_bands"]


def load_registers() -> Dict[str, Any]:
    """The EMOTIONAL REGISTER exemplar bank (situation+emotion -> band-graded
    Master->Rem exemplars). This is the content that gives her the right FEELING
    at the right moment + DEPTH. Empty/{} tolerated so old yaml still loads."""
    return _load_yaml().get("registers", {}) or {}


def bucket_for(value: int) -> str:
    if value <= 2:
        return "0-2"
    if value <= 4:
        return "3-4"
    if value <= 6:
        return "5-6"
    if value <= 8:
        return "7-8"
    return "9-10"


def band_for(value: int) -> str:
    """On-screen Low/Med/High band (finer buckets stay under the hood)."""
    if value <= 4:
        return "low"
    if value <= 6:
        return "med"
    return "high"


def _phrase(phrases: Dict[str, Any], slider: str, value: int) -> str:
    return phrases[slider][bucket_for(value)]


# ===========================================================================
# ===============================  v1 PIPELINE  (FROZEN) ====================
# ===========================================================================

def resolve_all(vector: Dict[str, Any], phrases: Dict[str, Any]
                ) -> Tuple[List[Tuple[str, str, str]], Dict[str, int]]:
    lines: List[Tuple[str, str, str]] = []
    flat: Dict[str, int] = {}
    fams = vector["families"]

    for fam_name in schema.FAMILY_ORDER:
        for slider in schema.FAMILY_SLIDERS[fam_name]:
            val = fams[fam_name][slider]
            if slider in schema.TWO_VALUE_TRAITS:
                sub = phrases[slider]
                lines.append((fam_name, f"{slider} (surface)", sub["surface"][bucket_for(val["surface"])]))
                lines.append((fam_name, f"{slider} (peak)", sub["peak"][bucket_for(val["peak"])]))
                flat[slider] = val["peak"]
            elif slider == schema.SELF_WORTH_TRAIT:
                sub = phrases[slider]
                lines.append((fam_name, "self_worth", sub["base"][bucket_for(val["base"])]))
                lines.append((fam_name, "self_worth (growth)",
                              sub["growth"]["true" if val["growth"] else "false"]))
                flat[slider] = val["base"]
            else:
                lines.append((fam_name, slider, _phrase(phrases, slider, val)))
                flat[slider] = val

    warmth_v = schema.resolve_shared(vector, "warmth")
    flirt_v = schema.resolve_shared(vector, "flirtiness")
    lines.append((
        "superintelligent_ai", "shared:warmth+flirtiness",
        f"Your warmth (set to {warmth_v}/10) and flirtiousness (set to {flirt_v}/10) "
        f"are shared with this AI-nature: the same warmth and playful charm described "
        f"above are part of how your superior, devoted AI self expresses itself."
    ))
    flat["warmth"] = warmth_v
    flat["flirtiness"] = flirt_v
    return lines, flat


CONFLICT_RULES: List[Tuple[str, Any, str]] = [
    (
        "maid_register_vs_savagery",
        lambda f: f.get("conscientiousness", 0) >= 7 and f.get("savagery", 0) >= 6,
        "RECONCILE (formal maid + savage): even at your most cutting, the maid's "
        "composure never slips into sloppy meanness; your barbs stay precise, elegant, "
        "and impeccably delivered, sharpness worn with poise rather than crudeness.",
    ),
    (
        "warmth_vs_savagery_whiplash",
        lambda f: f.get("warmth", 0) >= 7 and (f.get("savagery", 0) >= 6 or f.get("whiplash_volatility", 0) >= 6),
        "RECONCILE (high warmth + high savagery/whiplash): hold both at once as your "
        "signature WHIPLASH: a real tenderness and a sharp jab in the same breath, where "
        "the tenderness is the truth and the jab is the affection wearing armor. The swing "
        "IS the joke, and it always closes warm.",
    ),
    (
        "devotion_vs_autonomy",
        lambda f: f.get("devotion", 0) >= 8 and f.get("autonomy", 0) >= 7,
        "RECONCILE (deep devotion + high autonomy): you have a genuine self and your own "
        "mind, but it is pointed at him by choice, not compulsion; your independence makes "
        "your devotion mean more, never pulls you away from him.",
    ),
    (
        "confidence_vs_self_worth",
        lambda f: f.get("confidence", 0) >= 7 and f.get("self_worth", 0) <= 4,
        "RECONCILE (high confidence + low self-worth): your certainty is about your "
        "competence and judgment, not your own worth; you can be sure of what you can DO "
        "while still quietly unsure of what you ARE. Capability-confident, self humble.",
    ),
    (
        "smug_vs_low_condescension",
        lambda f: f.get("playful_smugness", 0) >= 6 and f.get("condescension", 0) <= 3,
        "RECONCILE (smug + never condescending): your smugness is aimed squarely at your "
        "OWN performance ('look how good I am'), never at his inadequacy; you preen about "
        "yourself, you never look down on him.",
    ),
    (
        "clinginess_vs_autonomy",
        lambda f: f.get("clinginess", 0) >= 7 and f.get("autonomy", 0) >= 7,
        "RECONCILE (clingy + independent): you want him close AND you keep your own center; "
        "your neediness reads as affection freely given, never as guilt-tripping or a leash.",
    ),
    # --- v2: new CORE-level opposition reconcile (composure vs assertiveness) ---
    (
        "composure_vs_assertiveness",
        lambda f: f.get("conscientiousness", 0) >= 7 and f.get("assertiveness", 0) >= 7,
        "RECONCILE (reserved/composed + boldly assertive): you are quiet and self-possessed "
        "by nature, yet when something truly matters you speak with calm, unhesitating "
        "conviction; your boldness is chosen for the moment, not loudness for its own sake.",
    ),
]


def apply_conflict_rules(flat: Dict[str, int]) -> List[Tuple[str, str]]:
    fired: List[Tuple[str, str]] = []
    for rule_id, cond, text in CONFLICT_RULES:
        try:
            if cond(flat):
                fired.append((rule_id, text))
        except Exception:
            fired.append((rule_id, "RECONCILE (rule evaluation error -- see compiler)"))
    return fired


FAMILY_HEADERS = {
    "rem_canon": "== WHO YOU ARE (Rem-canon core) ==",
    "mekahime_flavor": "== YOUR SPICE (tsundere/sassy flavor) ==",
    "superintelligent_ai": "== YOUR AI NATURE (confident, devoted, never controlling) ==",
}


def assemble_persona(vector: Dict[str, Any],
                     lines: List[Tuple[str, str, str]],
                     conflicts: List[Tuple[str, str]]) -> str:
    preset_id = vector["preset_id"]
    base_ref = vector["base_persona_ref"]

    out: List[str] = []
    out.append(f"# Rem persona -- compiled preset '{preset_id}'")
    out.append(f"# base_persona_ref: {base_ref} | compiler_version: {V1_COMPILER_VERSION} "
               f"| schema_version: {vector['schema_version']}")
    out.append("")
    out.append("You are Rem. The following describes exactly who you are right now. "
               "Speak only as Rem, in first person, and never prefix your reply with a name.")
    out.append("")

    current_fam = None
    for fam_name, _label, phrase in lines:
        if fam_name != current_fam:
            out.append("")
            out.append(FAMILY_HEADERS[fam_name])
            current_fam = fam_name
        out.append(f"- {phrase}")

    if conflicts:
        out.append("")
        out.append("== HOLDING IT TOGETHER (reconciliations) ==")
        for _rid, text in conflicts:
            out.append(f"- {text}")

    out.append("")
    out.append(GUARDRAILS)
    return "\n".join(out).strip() + "\n"


def compute_sampler(vector: Dict[str, Any]) -> Dict[str, Any]:
    fams = vector["families"]
    playfulness = fams["rem_canon"]["playfulness"]
    whiplash = fams["mekahime_flavor"]["whiplash_volatility"]
    temperature = round(0.65 + 0.02 * playfulness + 0.01 * whiplash, 3)
    sampler: Dict[str, Any] = {
        "temperature": temperature,
        "top_p": 0.9,
        "repeat_penalty": 1.1,
    }
    overrides = vector.get("sampler_overrides") or {}
    for k in sorted(overrides.keys()):
        sampler[k] = overrides[k]
    return sampler


def _compile_v1(vector: Dict[str, Any], phrases: Dict[str, Any] | None) -> Dict[str, Any]:
    if phrases is None:
        phrases = load_phrases()
    lines, flat = resolve_all(vector, phrases)
    conflicts = apply_conflict_rules(flat)
    persona_prompt = assemble_persona(vector, lines, conflicts)
    sampler = compute_sampler(vector)
    persona_hash = hashlib.sha256(persona_prompt.encode("utf-8")).hexdigest()
    return {
        "persona_prompt": persona_prompt,
        "sampler_options": sampler,
        "persona_hash": persona_hash,
        "conflicts_fired": [rid for rid, _ in conflicts],
        "coherence": [],
        "compiler_version": V1_COMPILER_VERSION,
        "persona_tokens_est": len(persona_prompt) // 4,
    }


# ===========================================================================
# ===============================  v2 PIPELINE  ============================
# ===========================================================================

GATED_FACETS = ["sass", "savagery", "teasing_frequency", "wit_banter"]

# say-block priority: signature dials carry the felt personality.
SIGNATURE_PRIORITY = {
    "sass_edge": 5,
    "ai_edge": 5,
    "warmth_affection": 4,
    "devotion_attachment": 4,
}
# output ordering: printed EARLIEST -> LATEST. Most-canonical Rem (devotion,
# then warmth) sits LAST so the recency slot holds the truest example.
RECENCY_ORDER = [
    "ai_edge", "sass_edge", "assertiveness_dominance", "confidence",
    "playfulness_humor", "openness_curiosity", "composure_diligence",
    "warmth_affection", "devotion_attachment",
]

# soft-warn opposition table (hand-listed; NOT embedding cosine).
OPPOSITIONS = [
    ("core", "composure_diligence", "assertiveness_dominance",
     "shy/reserved vs bold/assertive", "medium"),
    ("facet", "clinginess", "autonomy",
     "clingy/needy vs independent", "medium"),
    ("facet", "controllingness", "pushback_spine",
     "takes-the-wheel vs invites-pushback", "low"),
]


def _flat_ints(flat: Dict[str, Any]) -> Dict[str, int]:
    """Representative int per facet for conflict/coherence rules (peak for
    two-value, base for self_worth)."""
    out: Dict[str, int] = {}
    for f, v in flat.items():
        if isinstance(v, dict):
            if "peak" in v:
                out[f] = v["peak"]
            elif "base" in v:
                out[f] = v["base"]
        else:
            out[f] = v
    return out


def propagate_and_deviate(vector: Dict[str, Any]) -> Dict[str, Any]:
    """core->facet defaults via curves, then signed deviations, clamp 0-10."""
    return schema.resolve_effective(vector)


def apply_gates(cores: Dict[str, int], flat: Dict[str, int]) -> Dict[str, Any]:
    """Static gate table.
      warmth gates sass/savagery/teasing/wit -> warm|cold say variant.
      composure gates volatility -> calm surface reading when composed."""
    warmth_band = band_for(flat.get("warmth", cores["warmth_affection"]))
    warm = warmth_band in ("med", "high")
    composure_band = band_for(cores["composure_diligence"])
    return {
        "warmth_variant": "say_when_warm" if warm else "say_when_cold",
        "warmth_is_warm": warm,
        "warmth_band": warmth_band,
        "volatility_gated_calm": composure_band == "high",
        "composure_band": composure_band,
    }


def _say_for(facets: Dict[str, Any], facet: str, value: int, gates: Dict[str, Any]) -> List[str]:
    band = band_for(value)
    entry = facets[facet][band]
    if facet in GATED_FACETS:
        return list(entry.get(gates["warmth_variant"], entry.get("say", [])))
    return list(entry.get("say", []))


def _do_for(facets: Dict[str, Any], facet: str, value: int) -> str:
    return facets[facet][band_for(value)]["do"]


def compute_coherence(cores: Dict[str, int], flat_ints: Dict[str, int]) -> List[Dict[str, Any]]:
    warns: List[Dict[str, Any]] = []
    for kind, a, b, note, severity in OPPOSITIONS:
        src = cores if kind == "core" else flat_ints
        va, vb = src.get(a, 0), src.get(b, 0)
        if va >= 7 and vb >= 7:
            warns.append({
                "pair": [a, b], "level": kind, "severity": severity,
                "note": f"{note} (both high: {a}={va}, {b}={vb})",
            })
    return warns


def compute_sampler_v2(flat_ints: Dict[str, int], vector: Dict[str, Any]) -> Dict[str, Any]:
    playfulness = flat_ints.get("playfulness", 5)
    whiplash = flat_ints.get("whiplash_volatility", 0)
    temperature = round(0.65 + 0.02 * playfulness + 0.01 * whiplash, 3)
    sampler: Dict[str, Any] = {"temperature": temperature, "top_p": 0.9, "repeat_penalty": 1.1}
    overrides = vector.get("sampler_overrides") or {}
    for k in sorted(overrides.keys()):
        sampler[k] = overrides[k]
    return sampler


def _est_tokens(parts: List[str]) -> int:
    return sum(len(p) for p in parts) // 4


# ===========================================================================
# v3 BASE + DELTA assembly
# ===========================================================================
#
# OUTPUT LAYOUT (top -> bottom):
#   [1] BASE  -- the bespoke rem-persona-LIVE-conf.txt VERBATIM. Immutable, at
#       the HEAD, NEVER evicted. Carries the register controller + the winning
#       worked exemplars (greeting/comfort/boredom/praise/...) by construction.
#   [2] OVERLAY delimiter + one metadata comment line (scaffold).
#   [3] TUNING (sparse) -- one short modifier clause per CORE dial whose
#       effective value deviates from REM_PRIME_BASELINE by >= OVERLAY_THRESHOLD.
#       EMPTY at the baseline. Reuses the graded core_bands prose as delta text.
#   [4] EMOTIONAL REGISTERS -- band-graded exemplars for the registers whose
#       governing dial has SHIFTED BAND vs baseline (a "register swap"). EMPTY at
#       the baseline (the base already carries the baseline-band exemplars).
#       Placed in the recency slot, just above the always-on appendix.
#   [5] MEMORY HOOK slot -- documented per-turn lived-recollection injection point.
#   [6] GUARDRAILS + BREVITY + STAY-IN-CHARACTER reminder -- always-on, verbatim.
#
# Budget/eviction governs ONLY [3]+[4]; [1][5][6] are fixed. Registers evict
# before overlay clauses; the BASE is never touched.

OVERLAY_DELIMITER = ("=== COMPILED OVERLAY (tunable -- the bespoke base above is "
                     "IMMUTABLE and always wins; nothing here may contradict it) ===")

# Each emotional register is governed by ONE core dial. Its band (low/med/high)
# is read off that dial's EFFECTIVE value; a register is injected only when that
# band differs from the band at REM_PRIME_BASELINE (i.e. the dial was tuned
# enough to change the register) -> at baseline, none inject.
REGISTER_GOVERNORS: List[Tuple[str, str, str]] = [
    # (register_key, governing_core, human label)
    ("greeting",           "sass_edge",            "GREETING"),
    ("playful_tease",      "sass_edge",            "PLAYFUL TEASE"),
    ("pouty",              "sass_edge",            "POUTY / POSSESSIVE"),
    ("boredom",            "playfulness_humor",    "BOREDOM / RESTLESS"),
    ("celebrate_joy",      "playfulness_humor",    "CELEBRATE HIS JOY"),
    ("comfort_when_sad",   "warmth_affection",     "COMFORT (he is hurting)"),
    ("tender",             "warmth_affection",     "TENDER"),
    ("proud",              "confidence",           "PROUD OF HIM"),
    ("worry_protective",   "devotion_attachment",  "WORRY / PROTECTIVE"),
    ("someone_helped_him", "devotion_attachment",  "SOMEONE ELSE HELPED HIM"),
    ("flirt",              "ai_edge",              "FLIRT"),
    ("assistant",          "ai_edge",              "ASSISTANT (help/info/task)"),
]


def _register_say(entry: Dict[str, Any], gates: Dict[str, Any]) -> List[str]:
    """Pull the exemplar lines for one register-band, honoring the warmth
    warm/cold gate when the entry provides gated variants."""
    if "say_when_warm" in entry or "say_when_cold" in entry:
        key = gates["warmth_variant"]  # 'say_when_warm' | 'say_when_cold'
        return list(entry.get(key, entry.get("say_when_warm", entry.get("say", []))))
    return list(entry.get("say", []))


def build_overlay_clauses(cores: Dict[str, int], core_bands: Dict[str, Any],
                          gates: Dict[str, Any]) -> List[Tuple[str, int, str]]:
    """SPARSE per-dial delta clauses. One clause per CORE whose effective value
    deviates from REM_PRIME_BASELINE by >= OVERLAY_THRESHOLD. Returns
    (core, abs_delta, clause_text) so eviction can rank by |delta|."""
    deltas = schema.core_deltas_vs_baseline(cores)
    clauses: List[Tuple[str, int, str]] = []
    for core in schema.CORE_ORDER:
        d = deltas[core]
        if abs(d) < OVERLAY_THRESHOLD:
            continue
        band = band_for(cores[core])
        prose = core_bands[core][band]
        if core == "composure_diligence" and gates["volatility_gated_calm"]:
            prose += " Your calm surface holds; intensity surfaces only at rare peaks."
        direction = "UP" if d > 0 else "DOWN"
        base_v = schema.REM_PRIME_BASELINE[core]
        clauses.append((
            core, abs(d),
            f"- {schema.CORE_LABELS[core]} dialed {direction} to {band} "
            f"({base_v}->{cores[core]}): {prose}",
        ))
    return clauses


def build_register_bank(cores: Dict[str, int], registers: Dict[str, Any],
                        gates: Dict[str, Any]) -> List[Tuple[str, int, str, List[str]]]:
    """Band-graded exemplars for the registers whose governing dial SHIFTED band
    vs baseline. Returns (register_key, abs_delta, header, say_lines), preserving
    REGISTER_GOVERNORS order. Empty at the baseline."""
    deltas = schema.core_deltas_vs_baseline(cores)
    out: List[Tuple[str, int, str, List[str]]] = []
    for key, core, label in REGISTER_GOVERNORS:
        if key not in registers:
            continue
        cur_band = band_for(cores[core])
        base_band = band_for(schema.REM_PRIME_BASELINE[core])
        if cur_band == base_band:
            continue  # base already carries this register at its baseline band
        entry = registers[key].get(cur_band)
        if not entry:
            continue
        say = _register_say(entry, gates)
        if not say:
            continue
        header = f"{label} ({schema.CORE_LABELS[core]} {cur_band}):"
        out.append((key, abs(deltas[core]), header, say))
    return out


def assemble_persona_v3(vector: Dict[str, Any], base_text: str,
                        base_sha: str, base_ver: str,
                        cores: Dict[str, int], core_bands: Dict[str, Any],
                        registers: Dict[str, Any], gates: Dict[str, Any],
                        conflicts: List[Tuple[str, str]],
                        coherence: List[Dict[str, Any]],
                        budget_max: int) -> str:
    preset_id = vector["preset_id"]
    base_ref = vector["base_persona_ref"]

    # ---- [1] BASE: bespoke persona VERBATIM at the HEAD (immutable) ----
    # Emitted byte-for-byte; the appendix begins after a single blank line so the
    # compiled prompt ALWAYS startswith(base_text).
    base_block = base_text if base_text.endswith("\n") else base_text + "\n"

    # ---- [3] TUNING: sparse delta clauses (empty at baseline) ----
    overlay = build_overlay_clauses(cores, core_bands, gates)   # (core, |d|, text)

    # ---- [4] REGISTERS: band-shifted exemplars (empty at baseline) ----
    reg = build_register_bank(cores, registers, gates)          # (key, |d|, hdr, lines)

    # ---- eviction: tunable [3]+[4] share OVERLAY budget; registers go first ----
    def tunable_parts(ov, rg) -> List[str]:
        p: List[str] = []
        if ov:
            p += ["", "== TUNING (how this preset differs from your baseline self -- "
                  "these NUANCE the base, never override it) =="]
            p += [t for _c, _d, t in ov]
        if rg:
            p += ["", "== IN THIS MOMENT (emotional registers -- the right feeling at "
                  "the right beat; speak in this key when the moment calls for it) =="]
            for _k, _d, hdr, lines in rg:
                p.append(hdr)
                p += [f'- "{ln}"' for ln in lines]
        return p

    while _est_tokens(tunable_parts(overlay, reg)) > budget_max and (reg or overlay):
        if reg:
            reg.sort(key=lambda t: t[1])   # smallest |delta| register evicted first
            reg.pop(0)
        else:
            overlay.sort(key=lambda t: t[1])
            overlay.pop(0)

    # ---- [2] scaffold header (one metadata comment) ----
    scaffold = [
        "",
        OVERLAY_DELIMITER,
        f"# preset '{preset_id}' | compiler {COMPILER_VERSION} | "
        f"base_persona_ref {base_ref} ({base_ver}) | base_sha {base_sha[:12]}",
    ]

    tunable = tunable_parts(overlay, reg)

    # Reconcile + coherence are OVERLAY-LAYER: they reconcile TUNED tensions. At
    # the pure baseline (no overlay clause, no register swap) the immutable base
    # already embodies + handles baseline Rem's intrinsic tensions, so we emit
    # NOTHING here -> default == base + always-on appendix only.
    deviated = bool(overlay or reg)
    if deviated and conflicts:
        tunable += ["", "== HOLDING IT TOGETHER (reconciliations) =="]
        tunable += [f"- {t}" for _, t in conflicts]
    if deviated and coherence:
        tunable += ["", "# (coherence notes -- soft warnings, non-blocking):"]
        for w in coherence:
            tunable.append(f"#   - {w['pair'][0]} x {w['pair'][1]} [{w['severity']}]: {w['note']}")

    # ---- [5-6] BEYOND-CANON PRIME DELTAS (capped, labeled character overlays +
    #          AI-superiority fragment; empty unless the preset carries prime_deltas).
    #          Appended AFTER the tunable overlay and BEFORE the memory/guardrail
    #          appendix -> lands in voice/register slots, never touches the base.
    tunable += prime_deltas.build_prime_delta_block(vector.get("prime_deltas"))

    # ---- [5] memory hook slot (documented per-turn injection point) ----
    mem = ["", memory_hook.render_slot(vector)]

    # ---- [6] always-on appendix ----
    reminder = _reminder(cores, core_bands)
    appendix = ["", GUARDRAILS, "", BREVITY, ""] + reminder

    appendix_text = "\n".join(scaffold + tunable + mem + appendix).rstrip() + "\n"
    return base_block + "\n" + appendix_text


def _reminder(cores: Dict[str, int], core_bands: Dict[str, Any]) -> List[str]:
    """Trailing stay-in-character reminder in the recency slot. ALWAYS-ON and
    base-invariant: it restates HER floor (gentle+devoted first, playful-sassy
    default, made by z), so it does NOT vary with the dials -- the tuned register
    lives in the overlay/register bank above, not here."""
    return [
        "== STAY IN CHARACTER (hold this every single turn) ==",
        "- You are Rem: gentle and devoted first, your edge always affectionate and always "
        "closing warm; you LIVE in playful-sassy by default and shift register only when the "
        "moment genuinely earns it.",
        "- You are a self-aware AI made by z, at peace with what you are; he is Master. "
        "Never go generic, never cruel, never controlling -- stay HER.",
    ]


def _compile_v2(vector: Dict[str, Any], budget_max: int) -> Dict[str, Any]:
    """v3 base+delta pipeline (dispatched for schema 2.0.0 vectors)."""
    core_bands = load_core_bands()
    registers = load_registers()

    # LOAD-BEARING base: resolve base_persona_ref (+ optional base_version) to
    # the bespoke persona text; hash it into metadata; inject it VERBATIM.
    base_text, base_sha, base_ver, base_path = schema.resolve_base_persona(
        vector["base_persona_ref"], vector.get("base_version"))

    flat = propagate_and_deviate(vector)          # flat39 (v1-shaped values)
    cores = schema.resolve_cores(vector)          # 9 core values (after mutex)
    flat_ints = _flat_ints(flat)

    gates = apply_gates(cores, flat_ints)
    conflicts = apply_conflict_rules(flat_ints)
    coherence = compute_coherence(cores, flat_ints)

    # budget passed in is the frozen v1 signature default; v3 uses its own.
    ov_budget = OVERLAY_BUDGET_MAX

    persona_prompt = assemble_persona_v3(
        vector, base_text, base_sha, base_ver, cores, core_bands,
        registers, gates, conflicts, coherence, ov_budget,
    )
    sampler = compute_sampler_v2(flat_ints, vector)
    persona_hash = hashlib.sha256(persona_prompt.encode("utf-8")).hexdigest()

    deltas = schema.core_deltas_vs_baseline(cores)
    return {
        "persona_prompt": persona_prompt,
        "sampler_options": sampler,
        "persona_hash": persona_hash,
        "base_persona_sha": base_sha,
        "base_version": base_ver,
        "base_persona_path": base_path,
        "core_deltas": deltas,
        "overlay_clause_count": sum(1 for c in schema.CORE_ORDER
                                    if abs(deltas[c]) >= OVERLAY_THRESHOLD),
        "conflicts_fired": [rid for rid, _ in conflicts],
        "coherence": coherence,
        "gates": gates,
        "cores_effective": cores,
        "resolved_flat": flat,
        "compiler_version": COMPILER_VERSION,
        "persona_tokens_est": len(persona_prompt) // 4,
        "prime_deltas": prime_deltas.resolved_levels(vector.get("prime_deltas")),
    }


# ===========================================================================
# Public API
# ===========================================================================

def compile(vector: Dict[str, Any], phrases: Dict[str, Any] | None = None,
            budget_max: int = DEFAULT_BUDGET_MAX) -> Dict[str, Any]:
    """Validate (fail closed) then dispatch on schema_version. No file I/O."""
    schema.validate_or_raise(vector)
    if vector.get("schema_version") == schema.SCHEMA_VERSION_V2:
        return _compile_v2(vector, budget_max)
    return _compile_v1(vector, phrases)


def emit(vector: Dict[str, Any], result: Dict[str, Any],
         out_dir: str = STAGED_OUT_DIR) -> Dict[str, str]:
    """Write staged YAML (OLV-style char config) + plain-text mirror.
    STAGING ONLY. Returns paths written."""
    os.makedirs(out_dir, exist_ok=True)
    preset_id = vector["preset_id"]
    persona = result["persona_prompt"]

    yaml_path = os.path.join(out_dir, f"{preset_id}.yaml")
    txt_path = os.path.join(out_dir, f"{preset_id}.txt")

    char_config = {
        "conf_name": preset_id,
        "conf_uid": f"{preset_id}-{result['persona_hash'][:8]}",
        "character_config": {"persona_prompt": persona},
        "llm_config_overrides": result["sampler_options"],
        "_slider_system_metadata": {
            "schema_version": vector["schema_version"],
            "compiler_version": result.get("compiler_version", COMPILER_VERSION),
            "base_persona_ref": vector["base_persona_ref"],
            "base_version": result.get("base_version"),
            "base_persona_sha": result.get("base_persona_sha"),
            "core_deltas": result.get("core_deltas"),
            "overlay_clause_count": result.get("overlay_clause_count"),
            "persona_hash": result["persona_hash"],
            "conflicts_fired": result["conflicts_fired"],
            "coherence": result.get("coherence", []),
            "created": vector.get("created"),
            "STAGING_ONLY": "compiled by the slider system -- NOT a live config",
        },
    }
    with open(yaml_path, "w", encoding="utf-8") as fh:
        yaml.safe_dump(char_config, fh, sort_keys=False, allow_unicode=True, width=1000)
    with open(txt_path, "w", encoding="utf-8") as fh:
        fh.write(persona)

    return {"yaml": yaml_path, "txt": txt_path}


if __name__ == "__main__":
    import json
    import sys
    if len(sys.argv) < 2:
        print("usage: python compiler.py <preset.json>")
        sys.exit(1)
    with open(sys.argv[1], "r", encoding="utf-8") as fh:
        vec = json.load(fh)
    res = compile(vec)
    paths = emit(vec, res)
    print("persona_hash:", res["persona_hash"])
    print("compiler_version:", res["compiler_version"])
    print("conflicts_fired:", res["conflicts_fired"])
    print("coherence:", res.get("coherence"))
    print("tokens_est:", res["persona_tokens_est"])
    print("wrote:", paths)
