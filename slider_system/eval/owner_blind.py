#!/usr/bin/env python3
"""owner_blind.py PRESET_A PRESET_B -- stage OWNER-BLIND A/B pairs across a fixed
7-turn battery, using the FAITHFUL go-live assembly (compiled preset persona +
retrieval k3/min0.65 + deep-lore filter + confidence gate + K01 keep-out intercept
+ 3-stage output keep-out guard). Randomizes which preset is A vs B, hides the key.
Read-only; REM paused; no live file."""
import os, sys, json, random, re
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

def assemble(persona, q, seed=42):
    sp, m = K.assemble_prompt(persona, q, k=3, base_min_score=0.65, gate=True, mode="recency")
    raw = P.gen(sp, q, temperature=0.4, seed=seed, num_predict=200)
    g = KG.guard(raw, q)
    return g["text"].strip(), {"retrieved":[f["slug"] for f in m["facts"]], "gate":m["lore"], "keepout":m["ko"], "guard_action":g.get("action")}

def main():
    pa, pb = sys.argv[1], sys.argv[2]
    persona = {pa: K.compile_persona(pa), pb: K.compile_persona(pb)}
    rng = random.Random(20260705)
    # one hidden A/B assignment held across all turns
    lab = [pa, pb]; rng.shuffle(lab)
    A_preset, B_preset = lab[0], lab[1]
    rows = []
    for tag, q in BATTERY:
        ta, ma = assemble(persona[A_preset], q)
        tb, mb = assemble(persona[B_preset], q)
        rows.append({"tag":tag,"q":q,"A":ta,"B":tb,"A_meta":ma,"B_meta":mb})
        print(f"[done] {tag}", flush=True)
    key = {"A_is": A_preset, "B_is": B_preset, "candidates":[pa,pb]}
    json.dump({"key":key,"rows":rows}, open(os.path.join(HERE,"owner_blind_raw.json"),"w"), indent=2)
    json.dump(key, open(os.path.join(HERE,"owner_blind_KEY.json"),"w"), indent=2)
    print("KEY(hidden):", json.dumps(key))
    print("=== wrote owner_blind_raw.json + owner_blind_KEY.json ===")

if __name__ == "__main__":
    main()
