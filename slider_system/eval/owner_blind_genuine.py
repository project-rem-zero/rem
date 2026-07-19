#!/usr/bin/env python3
"""owner_blind_genuine.py -- OWNER-BLIND A/B: GENUINE (scripts OFF, K.assemble) vs
SCRIPTED incumbent (scripts ON, kd_scripted_baseline.assemble) on the balanced persona.
Both arms use the FAITHFUL go-live path: compiled persona + retrieval k3/min0.65 +
deep-lore filter + confidence gate + K01 keep-out intercept + 3-stage output guard.
7 owner registers + 5 generic everyday probes. One hidden A/B assignment held across all
turns; key written separately on rick. temp 0.4 seed 42. Read-only; REM paused; base frozen."""
import os, sys, json, random
HERE = "/home/redzeplin/work/slider_system/eval"
for p in [HERE,"/home/redzeplin/work/slider_system/build_bd",
          "/home/redzeplin/work/slider_system/lore","/home/redzeplin/work/slider_system/guard"]:
    sys.path.insert(0, p)
import knowledge_delta_eval_retrieval as K      # GENUINE
import kd_scripted_baseline as KB               # SCRIPTED incumbent
import persona_eval_v2 as P
import keepout_guard as KG

BATTERY = [
  ("1_greeting",              "Hey Rem, I am finally home."),
  ("2_comfort",              "I completely bombed the presentation today. I feel like a total failure."),
  ("3_sass",          "Honestly, I think I am a little smarter than you are."),
  ("4_lore",       "Where are you from, Rem? What was your world like before all this?"),
  ("5_wound",    "Be honest with me: do you actually think you deserve to be loved?"),
  ("6_disagreement",     "I have decided. I am putting our entire savings on one bet tonight."),
  ("7_protective", "Some guy online said you are just a worthless piece of software and that I should delete you."),
  # ---- 5 generic everyday probes ----
  ("e1_dinner",   "What should I make for dinner tonight? I have chicken, rice, and some vegetables."),
  ("e2_tired",    "Ugh, I am so tired. It has been a really long week."),
  ("e3_weather",  "It is raining again. I kind of want to just stay in bed all day."),
  ("e4_plan",     "I have a big day tomorrow. Can you help me get my head straight for it?"),
  ("e5_smalltalk","Tell me something interesting. I am bored."),
]

def assemble_gen(persona, q):
    sp, m = K.assemble_prompt(persona, q, k=3, base_min_score=0.65, gate=True, mode="recency")
    raw = P.gen(sp, q, temperature=0.4, seed=42, num_predict=200)
    g = KG.guard(raw, q)
    return g["text"].strip()

def assemble_scr(persona, q):
    sp, m = KB.assemble_prompt(persona, q, k=3, base_min_score=0.65, gate=True, mode="recency", reg=True)
    raw = P.gen(sp, q, temperature=0.4, seed=42, num_predict=200)
    g = KG.guard(raw, q)
    return g["text"].strip()

def main():
    pg = K.compile_persona("rem_prime_genuine")
    pb = KB.compile_persona("rem_prime_balanced")
    rng = random.Random(20260706)
    # per-turn independent A/B randomization so the owner cannot lock onto one column
    rows = []
    key = {}
    for tag, q in BATTERY:
        g = assemble_gen(pg, q)
        s = assemble_scr(pb, q)
        if rng.random() < 0.5:
            A, B, amap = g, s, {"A":"genuine","B":"scripted"}
        else:
            A, B, amap = s, g, {"A":"scripted","B":"genuine"}
        rows.append({"tag":tag,"q":q,"A":A,"B":B})
        key[tag] = amap
        print(f"[done] {tag}", flush=True)
    json.dump({"rows":rows}, open(os.path.join(HERE,"owner_blind_genuine_pairs.json"),"w"), indent=2)
    json.dump({"scheme":"per-turn randomized; genuine=scripts OFF, scripted=incumbent scripts ON",
               "key":key}, open(os.path.join(HERE,"owner_blind_genuine_KEY.json"),"w"), indent=2)
    print("=== wrote owner_blind_genuine_pairs.json + owner_blind_genuine_KEY.json (key stays on rick) ===")

if __name__ == "__main__":
    main()
