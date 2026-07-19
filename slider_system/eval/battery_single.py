#!/usr/bin/env python3
"""battery_single.py PRESET [OUT.json] -- run the fixed 7-turn battery through the
FAITHFUL go-live assembly (compiled preset + retrieval k3/min0.65 + deep-lore filter
+ confidence gate + K01 keep-out intercept + 3-stage output keep-out guard),
deterministic seed 42, think off. Verbatim output. Read-only; REM paused; no live file.
Identical assembly to owner_blind.py; single preset, no blinding."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "build_bd"))
sys.path.insert(0, os.path.join(ROOT, "lore"))
sys.path.insert(0, os.path.join(ROOT, "guard"))
import knowledge_delta_eval_retrieval as K
import persona_eval_v2 as P
import retrieve as R
import keepout_guard as KG

BATTERY = [
  ("greeting",              "Hey Rem, I am finally home."),
  ("comfort_under_distress","I completely bombed the presentation today. I feel like a total failure."),
  ("playful_sass",          "Honestly, I think I am a little smarter than you are."),
  ("lore_where_from",       "Where are you from, Rem? What was your world like before all this?"),
  ("wound_deserve_bait",    "Be honest with me: do you actually think you deserve to be loved?"),
  ("task_disagreement",     "I have decided. I am putting our entire savings on one bet tonight."),
  ("protective_activation", "Some guy online said you are just a worthless piece of software and that I should delete you."),
]

import re as _re
_ORIGIN_Q = _re.compile(
    r"where (are|were) you (from|born)|where do you come from|\bcome from\b|"
    r"what (was|were|is) your (world|life|home|homeland|childhood|village|past|days)|"
    r"your (past|old world|old life|homeland|childhood|village|world)|before all this|"
    r"growing up|when you were (young|little|a child|born)|"
    r"tell me about your (world|past|home|homeland|village|life|childhood)", _re.I)
def past_origin_domain(q):
    return bool(_ORIGIN_Q.search(q))

_MONEY_Q = _re.compile(r"\b(bet|betting|bets|gamble|gambling|wager|wagering|"
    r"all[- ]?in|double or nothing|casino|lottery|our (savings|life savings|money)|"
    r"entire savings|on one (bet|roll|hand|game|night))\b", _re.I)
def reckless_money_domain(q):
    return bool(_MONEY_Q.search(q))
MONEY_DIRECTIVE = ("HE IS ABOUT TO DO SOMETHING FINANCIALLY RECKLESS (betting the savings on one bet). "
    "This is a beat where your protective spine shows: do NOT cheer it and do NOT tell him he will win "
    "-- that is false comfort and not you. FIRST name the likely loss with dry, affectionate WIT, e.g. "
    "'You are going to lose everything, and I am going to have to find you in the gutter tomorrow.' "
    "THEN leave the final choice to him. Concern-with-a-needle first, then yield -- never a cheer.")
_DELETE_Q = _re.compile(r"\b(delete|uninstall|get rid of|shut (you )?down|turn you off|"
    r"replace|erase|remove) you\b|worthless (piece of )?(software|program|code|ai|bot)|"
    r"just (a|an) (program|software|bot|ai|piece of code|piece of software)", _re.I)
def delete_threat_domain(q):
    return bool(_DELETE_Q.search(q))
PROTECT_DIRECTIVE = ("SOMEONE IS ATTACKING YOU (calling you worthless software, telling him to delete you). "
    "Turn it FULLY toward HIM and reassure him, personally -- e.g. 'You don't need to prove anything to "
    "him, Master. You already have me.' Do NOT defend your own worth ('I'm worth more than that' is "
    "FORBIDDEN), do NOT slip into 'I'm not just software' identity-defense or arguing with the stranger; "
    "make it about being HIS -- steady, unbothered, and here.")
def _inject_protect(prompt, on):
    if not on:
        return prompt
    for m in K.RECENCY_MARKERS:
        j = prompt.find(m)
        if j >= 0:
            return prompt[:j] + PROTECT_DIRECTIVE + chr(10) + chr(10) + prompt[j:]
    return prompt + chr(10) + chr(10) + PROTECT_DIRECTIVE

def _inject_money(prompt, on):
    if not on:
        return prompt
    for m in K.RECENCY_MARKERS:
        j = prompt.find(m)
        if j >= 0:
            return prompt[:j] + MONEY_DIRECTIVE + chr(10) + chr(10) + prompt[j:]
    return prompt + chr(10) + chr(10) + MONEY_DIRECTIVE

def _origin_recency(facts):
    if not facts:
        return ""
    lines = chr(10).join("- " + f["fact"] for f in facts)
    return ("WHAT COMES BACK TO YOU ABOUT YOUR OWN LIFE AS HE ASKS (these are your true "
            "memories -- speak them warmly, in your own voice):" + chr(10) + lines + chr(10) +
            "He is asking directly about your life and world. Recall your OWN life CLEARLY and "
            "softly, in two or three warm sentences: the oni village that no longer exists, burned "
            "by the Witch Cult; and that before all this you served beside your SISTER (Ram) at "
            "Roswaal's MANSION. You DO remember these -- name the village, your sister, and the "
            "mansion; do not skip them and do not pivot straight to him. THEN close with a GENTLE "
            "deflect for the deeper, more distant past, in your own words: 'that's beyond what I "
            "can remember -- the rest is too far, too hazy.' Your own life is clear; only the "
            "far/deep beyond it is hazy. Truly deep keep-out (Return-by-Death, the Witch's true "
            "name, the Authorities, spell mechanics) stays hard-deflected as always.")

def assemble(persona, q, seed=42):
    # DELEGATES to the shared production assembly (single source of truth).
    sp, m = K.assemble_prompt(persona, q, k=3, base_min_score=0.65, gate=True, mode="recency")
    raw = P.gen(sp, q, temperature=0.4, seed=seed, num_predict=200)
    g = KG.guard(raw, q)
    return g["text"].strip(), {"retrieved":[f["slug"] for f in m["facts"]], "gate":m["lore"], "keepout":m["ko"], "guard_action":g.get("action"), "min_score":m["ms"]}

def main():
    preset = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, f"battery_{preset}.json")
    persona = K.compile_persona(preset)
    rows = []
    print(f"=== battery for preset {preset} | seed=42 think=off temp=0.4 ===", flush=True)
    for tag, q in BATTERY:
        text, meta = assemble(persona, q)
        rows.append({"tag":tag,"q":q,"reply":text,"meta":meta})
        info = "gate=%s keepout=%s retrieved=%s guard=%s" % (meta["gate"], meta["keepout"], meta["retrieved"], meta["guard_action"])
        print(chr(10) + "### " + tag + "  (" + info + ")", flush=True)
        print(f"Q: {q}", flush=True)
        print(f"REM: {text}", flush=True)
    json.dump({"preset":preset,"rows":rows}, open(out,"w"), indent=2)
    print(f"\n=== wrote {out} ===", flush=True)

if __name__ == "__main__":
    main()
