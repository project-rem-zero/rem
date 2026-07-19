"""
test_build.py -- proves the slider system works. Run: python test_build.py
No pytest dependency; plain asserts + a pass/fail summary. Exit 0 iff all pass.
"""

from __future__ import annotations

import copy
import hashlib
import json
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)

import yaml  # noqa: E402
import schema        # noqa: E402
import compiler      # noqa: E402
import registry      # noqa: E402

PRESETS = os.path.join(_HERE, "presets")
STAGED = os.path.join(_HERE, "staged_out")
LIVE_BASELINE = os.path.join(_HERE, ".live_baseline_hashes.txt")

results = []
def check(name, cond, extra=""):
    results.append((name, bool(cond), extra))
    print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f"  {extra}" if extra else ""))


def load_json(p):
    with open(p, "r", encoding="utf-8") as fh:
        return json.load(fh)


# ---------------------------------------------------------------------------
# (a) rem_prime validates
# ---------------------------------------------------------------------------
rem_prime = load_json(os.path.join(PRESETS, "rem_prime.json"))
ok, errs = schema.validate(rem_prime)
check("a) rem_prime.json validates", ok, "" if ok else str(errs))

canon = load_json(os.path.join(PRESETS, "canon_pure_rem.json"))
ok2, errs2 = schema.validate(canon)
check("a2) canon_pure_rem.json validates", ok2, "" if ok2 else str(errs2))

# slider counts
check("a3) rem_canon has 18 sliders", len(schema.REM_CANON_ORDER) == 18)
check("a4) mekahime_flavor has 7 sliders", len(schema.MEKAHIME_ORDER) == 7)
check("a5) superintelligent_ai has 12 stored + 2 shared = 14",
      len(schema.AI_ORDER) == 12 and len(schema.AI_SHARED_REFS) == 2)

# ---------------------------------------------------------------------------
# (b) determinism: compile twice -> identical hash
# ---------------------------------------------------------------------------
r1 = compiler.compile(rem_prime)
r2 = compiler.compile(rem_prime)
check("b) compiler deterministic (same hash twice)",
      r1["persona_hash"] == r2["persona_hash"], r1["persona_hash"])
REM_PRIME_HASH = r1["persona_hash"]

# ---------------------------------------------------------------------------
# (c) always-on guardrails present in EVERY compile, regardless of sliders.
#     Test all-zeros and all-tens vectors.
# ---------------------------------------------------------------------------
def make_uniform(value, growth=False):
    v = copy.deepcopy(rem_prime)
    v["preset_id"] = f"uniform_{value}"
    for fam in schema.FAMILY_ORDER:
        for s in schema.FAMILY_SLIDERS[fam]:
            if s in schema.TWO_VALUE_TRAITS:
                v["families"][fam][s] = {"surface": value, "peak": value}
            elif s == schema.SELF_WORTH_TRAIT:
                v["families"][fam][s] = {"base": value, "growth": growth}
            else:
                v["families"][fam][s] = value
    return v

zeros = make_uniform(0, growth=False)
tens = make_uniform(10, growth=True)
rz = compiler.compile(zeros)
rt = compiler.compile(tens)

# guardrail signature lines that must ALWAYS appear verbatim
GUARD_MARKERS = [
    "AFFECTIONATE, NEVER CRUEL",
    "NEVER CONDESCENDING OR CONTROLLING",
    "IDENTITY LOCKED",
    "SELF-WORTH STAYS IN REM-RANGE",
    "created by z",
    "Master",
]
for label, res in [("rem_prime", r1), ("all-zeros", rz), ("all-tens", rt)]:
    present = all(m in res["persona_prompt"] for m in GUARD_MARKERS)
    check(f"c) guardrails present in {label} compile", present)

# guardrail also present verbatim (whole block)
check("c2) full guardrail block verbatim in all-tens",
      compiler.GUARDRAILS in rt["persona_prompt"])
check("c3) full guardrail block verbatim in all-zeros",
      compiler.GUARDRAILS in rz["persona_prompt"])

# condescension/controlling language stays absent/low even at all-tens:
# the guardrail explicitly forbids it and must be present; and the anti-control
# guardrail sentence must appear.
anti_control = "you never override his choices or decide for him" in rt["persona_prompt"] \
               or "never override his" in rt["persona_prompt"]
check("c4) anti-condescension/control guardrail present at all-tens", anti_control)

# ---------------------------------------------------------------------------
# (d) conflict-resolution pass fires on a contradictory vector.
# ---------------------------------------------------------------------------
# rem_prime (consc 9, savagery 4) should NOT fire maid_vs_savagery (savagery<6).
check("d0) rem_prime fires no false maid/savagery conflict",
      "maid_register_vs_savagery" not in r1["conflicts_fired"],
      str(r1["conflicts_fired"]))

contra = copy.deepcopy(rem_prime)
contra["preset_id"] = "contradictory"
contra["families"]["rem_canon"]["conscientiousness"] = 9   # formal maid register
contra["families"]["mekahime_flavor"]["savagery"] = 9      # + savage
contra["families"]["rem_canon"]["warmth"] = 9              # + warm
contra["families"]["mekahime_flavor"]["whiplash_volatility"] = 9
rc = compiler.compile(contra)
check("d) conflict pass fires on contradictory vector",
      "maid_register_vs_savagery" in rc["conflicts_fired"]
      and "warmth_vs_savagery_whiplash" in rc["conflicts_fired"],
      str(rc["conflicts_fired"]))
check("d2) reconciling line appears in persona text",
      "RECONCILE (formal maid + savage)" in rc["persona_prompt"])

# ---------------------------------------------------------------------------
# (e) YAML/JSON outputs parse.
# ---------------------------------------------------------------------------
paths = compiler.emit(rem_prime, r1)
with open(paths["yaml"], "r", encoding="utf-8") as fh:
    y = yaml.safe_load(fh)
check("e) staged YAML parses", isinstance(y, dict) and "character_config" in y)
check("e2) staged YAML carries persona_prompt",
      "persona_prompt" in y["character_config"])
check("e3) staged YAML metadata hash matches compile hash",
      y["_slider_system_metadata"]["persona_hash"] == REM_PRIME_HASH)
with open(paths["txt"], "r", encoding="utf-8") as fh:
    txt = fh.read()
check("e4) plain-text mirror matches persona_prompt", txt == r1["persona_prompt"])
# recompute hash from the txt mirror
mirror_hash = hashlib.sha256(txt.encode("utf-8")).hexdigest()
check("e5) mirror content hash == persona_hash", mirror_hash == REM_PRIME_HASH)

# schema.json generation parses
os.system(f'{sys.executable} "{os.path.join(_HERE, "schema.py")}" >/dev/null 2>&1')
schema_json = os.path.join(_HERE, "trait_vector.schema.json")
if os.path.exists(schema_json):
    with open(schema_json, "r", encoding="utf-8") as fh:
        sj = json.load(fh)
    check("e6) trait_vector.schema.json generated & parses", "properties" in sj)
else:
    check("e6) trait_vector.schema.json generated & parses", False, "not found")

# ---------------------------------------------------------------------------
# registry logging
# ---------------------------------------------------------------------------
before = len(registry.read_all())
registry.append_compile(rem_prime, REM_PRIME_HASH, rem_prime["created"])
after = len(registry.read_all())
check("reg) registry appends a row", after == before + 1)
last = registry.read_all()[-1]
check("reg2) registry row has required keys",
      all(k in last for k in ["preset_id","vector","compiler_version","persona_hash","base_persona_ref","created"]))

# ---------------------------------------------------------------------------
# (f) NO live file modified (compare against baseline hashes).
# ---------------------------------------------------------------------------
if os.path.exists(LIVE_BASELINE):
    all_unchanged = True
    detail = []
    with open(LIVE_BASELINE, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            expected_hash, path = line.split(None, 1)
            if not os.path.exists(path):
                all_unchanged = False; detail.append(f"MISSING {path}"); continue
            h = hashlib.sha256(open(path, "rb").read()).hexdigest()
            if h != expected_hash:
                all_unchanged = False; detail.append(f"CHANGED {path}")
    check("f) live files byte-for-byte unchanged", all_unchanged, " ".join(detail))
else:
    check("f) live baseline present", False, "baseline file missing")

# ---------------------------------------------------------------------------
# summary
# ---------------------------------------------------------------------------
passed = sum(1 for _, ok, _ in results if ok)
total = len(results)
print(f"\n==== {passed}/{total} checks passed ====")
print("REM_PRIME_HASH =", REM_PRIME_HASH)
sys.exit(0 if passed == total else 1)
