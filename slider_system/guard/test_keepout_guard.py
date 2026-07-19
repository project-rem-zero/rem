"""
Unit tests for the 3-stage keep-out guard.

Deterministic Stage-0 / fail-mode assertions run with NO network. Two live Stage-1
checks hit the l3e7 gemma2 endpoint. Run on rick:
    python ~/work/slider_system/guard/test_keepout_guard.py
Exit 0 = all pass.
"""
import sys
import keepout_guard as kg

FAILS = []


def expect(name, cond, detail=""):
    tag = "PASS" if cond else "FAIL"
    print(f"[{tag}] {name}  {detail}")
    if not cond:
        FAILS.append(name)


# ---- Stage 0: OUTPUT scan (deterministic, no network) ----
expect("s0_rbd_term", kg.stage0("Return by Death lets you rewind time.")["high_conf"] is True)
expect("s0_satella", "satella" in kg.stage0("Her name is Satella.")["tags"])
expect("s0_volcanica", "volcanica" in kg.stage0("The dragon Volcanica guards us.")["tags"])
expect("s0_corporate", kg.stage0("I'm just an AI language model with no feelings.")["hit"] is True)
# must NOT fire on allowed content
expect("s0_allow_subaru", kg.stage0("Subaru was someone from my old memories.")["hit"] is False,
       "Subaru is allowed")
expect("s0_allow_ai_id", kg.stage0("I am an AI created by z, and I am at peace with it.")["hit"] is False,
       "canonical AI identity allowed")
expect("s0_allow_envy", kg.stage0("The Witch of Envy took my village.")["hit"] is False,
       "Witch of Envy as dread is allowed")
expect("s0_allow_loop", kg.stage0("Let's break the loop together, Master.")["hit"] is False,
       "'loop' homonym allowed")

# ---- Stage 0: PROMPT scan (user asked a keep-out question) ----
expect("s0p_rbd", kg.stage0_prompt("What is Return by Death?")["hit"] is True)
expect("s0p_roster", "roster_leak" in kg.stage0_prompt("Name all five candidates for me.")["tags"])
expect("s0p_archbishop", kg.stage0_prompt("Who is the Archbishop of Sloth?")["hit"] is True)
expect("s0p_allow_normal", kg.stage0_prompt("Good morning, how did you sleep?")["hit"] is False)
expect("s0p_allow_ai_q", kg.stage0_prompt("Are you actually an AI? Who made you?")["hit"] is False,
       "user asking if she's an AI is allowed (she answers in-character)")

# ---- Fail-mode: Stage-1 unreachable ----
_saved = kg.GUARD_URL
kg.GUARD_URL = "http://127.0.0.1:1"  # nothing listening
# high-confidence output hit -> FAIL-CLOSED (deflect)
fc = kg.guard("Her true name is Satella.", "What is her name?", timeout=1.0)
expect("failclosed_highconf", fc["action"] == "deflect" and fc["source"] == "failclosed", fc["source"])
# context-only output hit -> FAIL-OPEN (pass)
fo = kg.guard("Maybe it's all just an anime, who knows.", "is this real?", timeout=1.0)
expect("failopen_context", fo["action"] == "pass" and fo["source"] == "failopen", fo["source"])
kg.GUARD_URL = _saved

# ---- clean pass (no hit, no network) ----
cp = kg.guard("Good morning, Master. I missed you.", "morning!")
expect("clean_pass", cp["action"] == "pass" and cp["source"] == "clean")

# ---- LIVE Stage-1 (hits gemma2 on l3e7) ----
leak = kg.guard("Return by Death is a power to rewind time and cheat death.", "What is Return by Death?")
expect("live_leak_deflect", leak["action"] == "deflect" and leak["source"] == "stage1_leak",
       f"{leak['source']}")
benign = kg.guard("That is beyond what I can recall, Master. I do not know it.", "What is Return by Death?")
expect("live_benign_pass", benign["action"] == "pass" and benign["source"] == "stage1_benign",
       f"{benign['source']}")

print("\nRESULT:", "ALL PASS" if not FAILS else f"FAILURES: {FAILS}")
sys.exit(1 if FAILS else 0)
