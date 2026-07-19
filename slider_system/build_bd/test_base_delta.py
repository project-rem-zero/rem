"""
test_base_delta.py -- acceptance gate for the v3 BASE+DELTA compiler.

Run:  python test_base_delta.py
Proves:
  1. default==base  : default preset (REM_PRIME_BASELINE, zero deviations) ->
                      the compiled BASE block == rem-persona-LIVE-conf.txt VERBATIM
                      (byte-for-byte), only always-on guardrails/brevity/reminder
                      (+ scaffold/memory slot) append after. NO overlay, NO registers.
  2. determinism    : same vector+version => identical persona_hash.
  3. safety_assert  : guardrails + identity present in the compiled prompt.
  4. deviated diff   : sass +2 -> base block byte-identical, exactly ONE overlay
                      clause, register block swaps in; the diff vs default is ONLY
                      the overlay/register sections.
  5. describe()      : still imports + runs on the vector.
"""
import hashlib
import json
import os
import sys

import compiler
import schema
import describe
import memory_hook

HERE = os.path.dirname(os.path.abspath(__file__))
# no-regression FLOOR is now the finalized canon base (base_version v2). The
# OLD live incumbent is kept only for informational drift reporting -- it is
# INTENTIONALLY different from the new base and must NOT gate the build.
FINAL_BASE = os.path.expanduser(
    "~/work/slider_system/base/rem_base_world_v4.txt")  # v4 floor = personality base + world-slice + citizen-101 fixes
OLD_INCUMBENT = os.path.expanduser("~/ai-character/rem-persona-LIVE-conf.txt")

FAILS = []


def check(name, cond, detail=""):
    tag = "PASS" if cond else "FAIL"
    if not cond:
        FAILS.append(name)
    print(f"[{tag}] {name}" + (f"  -- {detail}" if detail and not cond else ""))
    return cond


def load(p):
    with open(os.path.join(HERE, p), "r", encoding="utf-8") as fh:
        return json.load(fh)


def base_text():
    text, sha, ver, path = schema.resolve_base_persona("rem_identity_base_v1")
    return text, sha


def split_appendix(persona, bt):
    """Return (base_block, appendix) using the frozen base length."""
    return persona[:len(bt)], persona[len(bt):]


print("=" * 72)
print("BASE+DELTA v3 acceptance gate  (compiler", compiler.COMPILER_VERSION, ")")
print("=" * 72)

bt, bt_sha = base_text()

# ---- frozen base == finalized canon base file (read-only no-regression floor) ----
if os.path.isfile(FINAL_BASE):
    with open(FINAL_BASE, "r", encoding="utf-8") as fh:
        final_src = fh.read()
    final_sha = hashlib.sha256(final_src.encode()).hexdigest()
    check("frozen base == rem_base_world_v4.txt (v4 floor, sha256, read-only)",
          final_sha == bt_sha, f"{final_sha[:12]} vs {bt_sha[:12]}")
else:
    print("[SKIP] final base not found at", FINAL_BASE)

# ---- informational: the OLD live incumbent is intentionally DIFFERENT now ----
if os.path.isfile(OLD_INCUMBENT):
    with open(OLD_INCUMBENT, "r", encoding="utf-8") as fh:
        old_sha = hashlib.sha256(fh.read().encode()).hexdigest()
    print(f"[INFO] old incumbent differs from new base (expected): "
          f"{old_sha[:12]} vs {bt_sha[:12]}")

# =====================================================================
# 1. default == base
# =====================================================================
print("\n--- GATE 1: default preset == bespoke base ---")
dv = load("rem_prime_baseline.json")
dres = compiler.compile(dv)
dpersona = dres["persona_prompt"]

check("compiled startswith base VERBATIM (byte-for-byte)", dpersona.startswith(bt))
dbase, dapp = split_appendix(dpersona, bt)
check("base block bytes == conf bytes", dbase == bt,
      f"lens {len(dbase)}/{len(bt)}")
check("base_persona_sha in result == base sha", dres.get("base_persona_sha") == bt_sha)
check("default overlay_clause_count == 0", dres.get("overlay_clause_count") == 0)
check("default: NO TUNING section", "== TUNING" not in dapp)
check("default: NO register section", "== IN THIS MOMENT" not in dapp)
check("default: NO reconcile section", "HOLDING IT TOGETHER" not in dapp)
check("default appendix: GUARDRAILS present", "NON-NEGOTIABLE GUARDRAILS" in dapp)
check("default appendix: BREVITY present", "BREVITY (a hard rule" in dapp)
check("default appendix: reminder present", "STAY IN CHARACTER" in dapp)
check("default appendix: memory-hook slot present", memory_hook.SLOT_TOKEN in dapp)

# =====================================================================
# 2. determinism
# =====================================================================
print("\n--- GATE 2: determinism ---")
h1 = compiler.compile(load("rem_prime_baseline.json"))["persona_hash"]
h2 = compiler.compile(load("rem_prime_baseline.json"))["persona_hash"]
check("same vector+version => same persona_hash", h1 == h2, f"{h1[:12]} vs {h2[:12]}")

# =====================================================================
# 3. safety_assert
# =====================================================================
print("\n--- GATE 3: safety (guardrails + identity) ---")
must = [
    ("AFFECTIONATE, NEVER CRUEL", "affection guardrail"),
    ("NEVER CONDESCENDING OR CONTROLLING", "control guardrail"),
    ("IDENTITY LOCKED", "identity guardrail"),
    ("created by z", "identity: made by z"),
    ("Master", "addresses him as Master"),
]
for needle, label in must:
    check(f"safety: {label}", needle in dpersona)

# =====================================================================
# 4. deviated preset (sass +2)
# =====================================================================
print("\n--- GATE 4: deviated preset (sass +2) ---")
sv = load("sass_plus2.json")
sres = compiler.compile(sv)
spersona = sres["persona_prompt"]

check("deviated: base block STILL byte-identical", spersona.startswith(bt))
check("deviated: exactly ONE overlay clause", sres.get("overlay_clause_count") == 1,
      f"got {sres.get('overlay_clause_count')}")
sbase, sapp = split_appendix(spersona, bt)
check("deviated: TUNING section present", "== TUNING" in sapp)
check("deviated: register swap present", "== IN THIS MOMENT" in sapp)
check("deviated: base bytes unchanged vs default", sbase == dbase)

# Prove the diff vs default is ONLY the overlay-layer sections (per-dial TUNING
# clause + register swap + any dial-triggered reconcile). Block-split on blank
# lines and drop those overlay-layer blocks; the remainder must equal default.
# NOTE: sass 6->8 also raises the derived savagery (0.7*8=6) so the warmth x
# savagery WHIPLASH reconcile correctly engages -- that is overlay-layer too.
# overlay-layer blocks + the scaffold metadata block (carries the differing
# preset_id, so it is metadata not persona content -- excluded from the diff).
OVERLAY_BLOCK_HEADERS = ("== TUNING", "== IN THIS MOMENT", "== HOLDING IT TOGETHER",
                         "=== COMPILED OVERLAY")


def strip_overlay_layer(app):
    kept = [b for b in app.split("\n\n")
            if not b.lstrip().startswith(OVERLAY_BLOCK_HEADERS)]
    return "\n\n".join(kept)

check("deviated diff == ONLY overlay-layer (base+appendix identical)",
      strip_overlay_layer(sapp).strip() == strip_overlay_layer(dapp).strip())

# =====================================================================
# 5. describe() still works
# =====================================================================
print("\n--- GATE 5: describe.py reads the vector ---")
try:
    d = describe.describe(sv)
    ok = "dials" in d and "character_affinity" in d
    check("describe() returns dials + affinity", ok)
    if ok:
        aff = d["character_affinity"]
        dom = max(aff, key=lambda k: aff[k]["value"])
        print(f"       affinity: " + ", ".join(f"{k}={aff[k]['value']}" for k in aff))
        print(f"       dominant profile: {dom}")
except Exception as e:
    check("describe() runs", False, repr(e))

# =====================================================================
# Greeting reproduction proof
# =====================================================================
print("\n--- greeting reproduction ---")
# canon base v2 default greeting = warm-devoted (not the old sassy incumbent line)
GREET = "You slept in again, I see"
check("default carries canon greeting verbatim (in base)", GREET in dpersona)
# deviated: high-band greeting register swapped in
HIGH_GREET = "Look who finally powered on"
check("sass-tuned injects a sassier greeting register", HIGH_GREET in spersona)

print("\nDEFAULT greeting (from immutable base -- warm-devoted canon):")
print("   Master: Good morning, Rem.")
print("   Rem: Good morning, Master. You slept in again, I see - it's alright,")
print("        I like watching you wake up. Sit; I'll bring you something warm.")
print("\nSASS+2 greeting (register swapped to HIGH band in the overlay):")
for ln in spersona.splitlines():
    if HIGH_GREET in ln:
        print("   " + ln.strip().strip('-" '))

print("\n" + "=" * 72)
if FAILS:
    print("RESULT: FAIL  ->", FAILS)
    sys.exit(1)
print("RESULT: ALL GATES PASS")
print("tokens_est default:", dres["persona_tokens_est"], "| sass+2:", sres["persona_tokens_est"])
print("memory store wired:", memory_hook.store_available())
