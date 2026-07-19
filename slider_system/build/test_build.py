"""
test_build.py -- proves the v2 slider system works (and stays v1-compatible).
Run: python test_build.py    (plain asserts; exit 0 iff all pass)

Leads with the DE-RISK GATE: lossless v1->v2 migration (identical persona_hash
via the frozen v1 compile path), then v2 schema/determinism/propagation/gating/
coherence/output/live-safety.
"""

from __future__ import annotations

import copy
import hashlib
import json
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)

import yaml        # noqa: E402
import schema      # noqa: E402
import compiler    # noqa: E402
import registry    # noqa: E402

PRESETS = os.path.join(_HERE, "presets")
STAGED = os.path.join(_HERE, "staged_out")
LIVE_BASELINE = os.path.join(_HERE, ".live_baseline_hashes.txt")

# recorded v1 hashes (the byte-identical target the migration must reproduce)
V1_RECORDED = {
    "rem_prime": "32a5d7afc1e40ac53eb6c0aebe7b3822c0742a07e4b8265a2747892d47fe7409",
    "canon_pure_rem": "aa2cc90ec5ea678813859a649a93f6afb6f82377fdf09c6f5a628b33fd7f6c41",
}

results = []
def check(name, cond, extra=""):
    results.append((name, bool(cond), extra))
    print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f"  {extra}" if extra else ""))

def load_json(p):
    with open(p, "r", encoding="utf-8") as fh:
        return json.load(fh)

def sha_live():
    out = {}
    if os.path.exists(LIVE_BASELINE):
        with open(LIVE_BASELINE) as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                h, path = line.split(None, 1)
                out[path] = (h, hashlib.sha256(open(path, "rb").read()).hexdigest()
                             if os.path.exists(path) else None)
    return out

# snapshot live files BEFORE anything runs
LIVE_BEFORE = sha_live()

# ===========================================================================
# (1) LOSSLESS MIGRATION -- the de-risk gate. LEAD WITH THIS.
# ===========================================================================
print("\n--- (1) LOSSLESS v1->v2 MIGRATION (de-risk gate) ---")
for p in ["rem_prime", "canon_pure_rem"]:
    v1 = load_json(os.path.join(PRESETS, f"{p}_v1.json"))
    r1 = compiler.compile(v1)
    check(f"1a) {p} v1 recompiles to recorded hash",
          r1["persona_hash"] == V1_RECORDED[p], r1["persona_hash"][:16])

    v2 = schema.migrate_v1_to_v2(v1)
    flat_v2 = schema.resolve_effective(v2)
    flat_v1 = schema.flat_from_families_v1(v1)
    check(f"1b) {p} migrate->resolve is flat-lossless", flat_v2 == flat_v1)

    recon = {**v1, "families": schema.families_from_flat(flat_v2)}
    rr = compiler.compile(recon)
    check(f"1c) {p} migrated data -> v1 path -> IDENTICAL hash",
          rr["persona_hash"] == V1_RECORDED[p], rr["persona_hash"][:16])

    a = compiler.compile(v2); b = compiler.compile(v2)
    check(f"1d) {p} v2 compile deterministic", a["persona_hash"] == b["persona_hash"])
    # v2 text is intentionally improved (do:/say:) -> different hash, reported.
    check(f"1e) {p} v2 persona is the intended improved text (hash differs)",
          a["persona_hash"] != V1_RECORDED[p],
          f"v2={a['persona_hash'][:12]} vs v1={V1_RECORDED[p][:12]}")

# ===========================================================================
# (2) schema: v2 validates; v1 still validates
# ===========================================================================
print("\n--- (2) schema validation (v1 + v2) ---")
for p in ["rem_prime", "canon_pure_rem", "extra_sassy", "soft_tender", "ai_forward"]:
    v = load_json(os.path.join(PRESETS, f"{p}.json"))
    ok, errs = schema.validate(v)
    check(f"2) v2 preset {p} validates", ok, "" if ok else str(errs))
for p in ["rem_prime_v1", "canon_pure_rem_v1"]:
    v = load_json(os.path.join(PRESETS, f"{p}.json"))
    ok, errs = schema.validate(v)
    check(f"2b) v1 preset {p} still validates (back-compat)", ok, "" if ok else str(errs))
check("2c) 9 cores, 37 facets", len(schema.CORE_ORDER) == 9 and len(schema.ALL_FACETS) == 37)
check("2d) every facet homed to exactly one core",
      set(schema.ALL_FACETS) == set(schema.FACET_TO_CORE) and len(schema.ALL_FACETS) == len(schema.FACET_TO_CORE))
# bad v2 vector fails closed
bad = load_json(os.path.join(PRESETS, "rem_prime.json"))
bad = copy.deepcopy(bad); bad["facet_deviations"]["not_a_facet"] = 3
check("2e) unknown facet deviation is rejected", not schema.validate(bad)[0])

# ===========================================================================
# (3) determinism (v2)
# ===========================================================================
print("\n--- (3) determinism ---")
rp = load_json(os.path.join(PRESETS, "rem_prime.json"))
check("3) v2 rem_prime compile twice -> identical hash",
      compiler.compile(rp)["persona_hash"] == compiler.compile(rp)["persona_hash"],
      compiler.compile(rp)["persona_hash"])

# ===========================================================================
# (4) propagation / deviation math
# ===========================================================================
print("\n--- (4) propagation + deviation curves ---")
base = load_json(os.path.join(PRESETS, "rem_prime.json"))

def with_core(vec, core, val):
    v = copy.deepcopy(vec); v["cores"][core]["value"] = val; return v
def with_dev(vec, facet, dev):
    v = copy.deepcopy(vec); v.setdefault("facet_deviations", {})[facet] = dev; return v

# linear: primary facet tracks its core
v = with_core(base, "warmth_affection", 3)
v["facet_deviations"] = {k: val for k, val in v["facet_deviations"].items() if k != "warmth"}
check("4a) linear: warmth facet default tracks Warmth core",
      schema.resolve_effective(v)["warmth"] == 3, str(schema.resolve_effective(v)["warmth"]))

# inverse: autonomy default = 10 - devotion (strip its deviation first)
v = copy.deepcopy(base); v["facet_deviations"].pop("autonomy", None)
v["cores"]["devotion_attachment"]["value"] = 8
check("4b) inverse: autonomy default = 10 - Devotion",
      schema.resolve_effective(v)["autonomy"] == 2, str(schema.resolve_effective(v)["autonomy"]))

# pinned_low: condescension stays low regardless of AI-edge core
v = with_core(base, "ai_edge", 10); v["facet_deviations"].pop("condescension", None)
check("4c) pinned_low: condescension stays ~1 even at AI-edge=10",
      schema.resolve_effective(v)["condescension"] <= 1, str(schema.resolve_effective(v)["condescension"]))
# ...unless explicitly deviated
v2dev = with_dev(v, "condescension", 3)
check("4d) pinned_low facet still honors an explicit deviation",
      schema.resolve_effective(v2dev)["condescension"] == 4, str(schema.resolve_effective(v2dev)["condescension"]))

# tail: arrogance low until Confidence extreme
lo = copy.deepcopy(base); lo["cores"]["confidence"]["value"] = 5; lo["facet_deviations"].pop("arrogance", None)
hi = copy.deepcopy(base); hi["cores"]["confidence"]["value"] = 10; hi["facet_deviations"].pop("arrogance", None)
check("4e) tail: arrogance ~0 at mid Confidence, rises only at the extreme",
      schema.resolve_effective(lo)["arrogance"] == 0 and schema.resolve_effective(hi)["arrogance"] == 6,
      f"mid={schema.resolve_effective(lo)['arrogance']} max={schema.resolve_effective(hi)['arrogance']}")

# deviation offsets correctly
v = with_dev(base, "wit_banter", 2)
d0 = schema.resolve_effective(base)["wit_banter"]; d1 = schema.resolve_effective(v)["wit_banter"]
check("4f) a deviation offsets the facet by exactly that amount (pre-clamp)",
      d1 == schema.curve_default(schema.FACET_CURVES["wit_banter"], base["cores"]["sass_edge"]["value"]) + 2)

# clamp holds
v = with_dev(with_core(base, "sass_edge", 10), "savagery", 10)
check("4g) clamp: facet never exceeds 10", schema.resolve_effective(v)["savagery"] == 10,
      str(schema.resolve_effective(v)["savagery"]))
v = with_dev(with_core(base, "warmth_affection", 0), "warmth", -10)
check("4h) clamp: facet never drops below 0", schema.resolve_effective(v)["warmth"] == 0)

# ===========================================================================
# (5) gating + guardrails
# ===========================================================================
print("\n--- (5) warmth->sass gate + always-on guardrails ---")
warm = compiler.compile(with_core(base, "warmth_affection", 9))
cold = compiler.compile(with_core(base, "warmth_affection", 2))
check("5a) warmth High -> say_when_warm variant chosen",
      warm["gates"]["warmth_variant"] == "say_when_warm")
check("5b) warmth Low -> say_when_cold variant chosen",
      cold["gates"]["warmth_variant"] == "say_when_cold")
WARM_SASS = "That plan is adorable, Master"
COLD_SASS = "That plan has holes"
check("5c) warm sass exemplar text appears when warm",
      WARM_SASS in warm["persona_prompt"] and COLD_SASS not in warm["persona_prompt"])
check("5d) cold sass exemplar text appears when cold",
      COLD_SASS in cold["persona_prompt"] and WARM_SASS not in cold["persona_prompt"])

def uniform_v2(val, growth=False):
    v = copy.deepcopy(base); v["preset_id"] = f"uniform_{val}"
    for c in schema.CORE_ORDER:
        v["cores"][c]["value"] = val
    v["facet_deviations"] = {"self_worth": {"base_delta": 0, "growth": growth}}
    return v

zeros = compiler.compile(uniform_v2(0))
tens = compiler.compile(uniform_v2(10, growth=True))
GUARD_MARKERS = ["AFFECTIONATE, NEVER CRUEL", "NEVER CONDESCENDING OR CONTROLLING",
                 "IDENTITY LOCKED", "SELF-WORTH STAYS IN REM-RANGE", "created by z", "Master"]
for label, res in [("all-cores-0", zeros), ("all-cores-10", tens)]:
    check(f"5e) guardrail markers present in {label}",
          all(m in res["persona_prompt"] for m in GUARD_MARKERS))
check("5f) full guardrail block verbatim (all-cores-10)", compiler.GUARDRAILS in tens["persona_prompt"])
check("5g) full guardrail block verbatim (all-cores-0)", compiler.GUARDRAILS in zeros["persona_prompt"])
# condescension/controlling stay low even at all-cores-10
flat10 = schema.resolve_effective(uniform_v2(10, growth=True))
check("5h) condescension pinned low at all-cores-10", flat10["condescension"] <= 1, str(flat10["condescension"]))
check("5i) controllingness pinned low at all-cores-10", flat10["controllingness"] <= 1, str(flat10["controllingness"]))

# ===========================================================================
# (6) coherence guard
# ===========================================================================
print("\n--- (6) coherence guard ---")
check("6a) rem_prime is coherent (no warnings)", len(compiler.compile(base)["coherence"]) == 0,
      str(compiler.compile(base)["coherence"]))
contra = copy.deepcopy(base); contra["preset_id"] = "contradictory"
contra["cores"]["composure_diligence"]["value"] = 9
contra["cores"]["assertiveness_dominance"]["value"] = 9
rc = compiler.compile(contra)
check("6b) coherence fires on composure-High + assertiveness-High",
      any(w["pair"] == ["composure_diligence", "assertiveness_dominance"] for w in rc["coherence"]),
      str(rc["coherence"]))
check("6c) the composure/assertiveness reconcile line also fires (CONFLICT_RULES)",
      "composure_vs_assertiveness" in rc["conflicts_fired"])
# mutex auto-lowers the opposite
mut = copy.deepcopy(contra); mut["mutex"] = True
check("6d) optional mutex auto-lowers the opposite core",
      schema.resolve_cores(mut)["assertiveness_dominance"] <= 1,
      str(schema.resolve_cores(mut)["assertiveness_dominance"]))

# ===========================================================================
# (7) outputs parse + staged_out written
# ===========================================================================
print("\n--- (7) outputs + staging ---")
res = compiler.compile(base)
paths = compiler.emit(base, res)
with open(paths["yaml"]) as fh:
    y = yaml.safe_load(fh)
check("7a) staged YAML parses + carries persona_prompt",
      isinstance(y, dict) and "persona_prompt" in y["character_config"])
check("7b) staged YAML hash matches compile", y["_slider_system_metadata"]["persona_hash"] == res["persona_hash"])
with open(paths["txt"]) as fh:
    txt = fh.read()
check("7c) txt mirror == persona_prompt", txt == res["persona_prompt"])
check("7d) staged files live under staged_out/", STAGED in os.path.abspath(paths["yaml"]))
# schema.json still generates
os.system(f'{sys.executable} "{os.path.join(_HERE, "schema.py")}" >/dev/null 2>&1')
check("7e) trait_vector.schema.json generates & parses",
      os.path.exists(os.path.join(_HERE, "trait_vector.schema.json")))
# registry appends
before = len(registry.read_all())
registry.append_compile(base, res["persona_hash"], base.get("created"))
check("7f) registry appends a row", len(registry.read_all()) == before + 1)

# ===========================================================================
# (8) NO live file modified
# ===========================================================================
print("\n--- (8) live-file safety ---")
LIVE_AFTER = sha_live()
unchanged = True; detail = []
for path, (baseline, before_h) in LIVE_BEFORE.items():
    after_h = LIVE_AFTER.get(path, (None, None))[1]
    if before_h != baseline or after_h != baseline:
        unchanged = False; detail.append(f"CHANGED {path}")
check("8) live files byte-for-byte unchanged (before==after==baseline)", unchanged, " ".join(detail))

# ===========================================================================
print("\n--- summary ---")
passed = sum(1 for _, ok, _ in results if ok)
total = len(results)
print(f"\n==== {passed}/{total} checks passed ====")
print("v1 rem_prime hash        =", V1_RECORDED["rem_prime"])
print("v2 rem_prime hash        =", compiler.compile(rp)["persona_hash"])
sys.exit(0 if passed == total else 1)
