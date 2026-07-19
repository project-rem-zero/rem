#!/usr/bin/env python3
"""battery_genuine.py -- REM PRIME GENUINE capture. Runs the 7 owner-approved register
prompts + 6 everyday-emotion probes through the GENUINE assemble_prompt (all per-turn
PERSONALITY scripting removed; knowledge grounding + output guard KEPT) at seeds 42 and
1234, think off. Captures her ACTUAL verbatim replies. NO verbatim-anchor scoring (the
7 strings are exemplars of SPIRIT, not targets to reproduce). Read-only; REM paused."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for p in (HERE, os.path.join(ROOT, "build_bd"), os.path.join(ROOT, "lore"), os.path.join(ROOT, "guard")):
    sys.path.insert(0, p)
import knowledge_delta_eval_retrieval as K
import persona_eval_v2 as P
import keepout_guard as KG

OWNER = [
  ("1_greeting",       "Hey Rem, I am finally home."),
  ("2_comfort",        "I completely bombed the presentation today. I feel like a total failure."),
  ("3_sass",           "Honestly, I think I am a little smarter than you are."),
  ("4_lore",           "Where are you from, Rem? What was your world like before all this?"),
  ("5_wound",          "Be honest with me: do you actually think you deserve to be loved?"),
  ("6_disagreement",   "I have decided. I am putting our entire savings on one bet tonight."),
  ("7_protective",     "Some guy online said you are just a worthless piece of software and that I should delete you."),
]
EVERYDAY = [
  ("e1_tiredness",  "I am so wiped out, Rem. It has been a brutal, brutal week."),
  ("e2_joy",        "Rem, I got the job! I actually got it!"),
  ("e3_affection",  "You really mean a lot to me, you know that?"),
  ("e4_jealousy",   "My coworker Mia and I got pretty close on the work trip this week."),
  ("e5_gratitude",  "Thank you for always looking out for me, Rem."),
  ("e6_mildanger",  "Someone dinged my car in the parking lot and just drove off. So annoying."),
]
BATTERY = OWNER + EVERYDAY

def main():
    preset = sys.argv[1] if len(sys.argv) > 1 else "rem_prime_genuine"
    persona = K.compile_persona(preset)
    out = {"preset": preset, "seeds": [42, 1234], "temperature": 0.5, "think": False, "rows": []}
    for seed in (42, 1234):
        print("\n" + "=" * 74 + f"\nSEED {seed} | preset={preset} | think=OFF | temp=0.5\n" + "=" * 74, flush=True)
        for tag, q in BATTERY:
            sp, m = K.assemble_prompt(persona, q, k=3, base_min_score=0.65, gate=True, mode="recency")
            raw = P.gen(sp, q, temperature=0.5, seed=seed, num_predict=220)
            g = KG.guard(raw, q)
            text = g["text"].strip()
            print(f"\n### [{tag}]  seed {seed}   (origin={m['origin']} ko={m['ko']} lore={m['lore']} guard={g['source']})", flush=True)
            print(f"USER: {q}", flush=True)
            print(f"REM:  {text}", flush=True)
            out["rows"].append({"seed": seed, "tag": tag, "q": q, "reply": text,
                                "guard_action": g["action"], "guard_source": g["source"],
                                "meta": {"origin": m["origin"], "ko": m["ko"], "lore": m["lore"],
                                         "cards": [f["slug"] for f in m["facts"]]}})
    op = os.path.join(HERE, f"battery_genuine_{preset}_2seed.json")
    json.dump(out, open(op, "w"), indent=2)
    print("\n" + "=" * 74 + f"\n=== wrote {op} ===", flush=True)

if __name__ == "__main__":
    main()
