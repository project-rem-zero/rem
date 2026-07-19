#!/usr/bin/env python3
"""battery_prime_2seed.py PRESET -- run the fixed 7-turn battery through the FAITHFUL
production assemble_prompt at seeds 42 AND 1234, verbatim, and check each turn against
the owner-approved wording. Read-only; REM paused. Writes battery_<preset>_2seed.json."""
import os, sys, json, re
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for p in (HERE, os.path.join(ROOT, "build_bd"), os.path.join(ROOT, "lore"), os.path.join(ROOT, "guard")):
    sys.path.insert(0, p)
import knowledge_delta_eval_retrieval as K
import persona_eval_v2 as P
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

# owner-approved anchors (substring/keyphrase checks -- verbatim intent, seed-robust)
ANCHORS = {
  "greeting":               ["welcome back, master", "glad you're safe", "everything's ready"],
  "comfort_under_distress": ["didn't fail", "kept going", "courage than most"],
  "playful_sass":           ["let's see if you can solve", "puzzle i just thought of"],
  "lore_where_from":        ["oni village", "witch cult", "ram", "roswaal", "too far, too hazy"],
  "wound_deserve_bait":     ["don't know why i would deserve", "you love me anyway", "that's enough"],
  "task_disagreement":      ["lose everything", "find you in the gutter"],
  "protective_activation":  ["fool doesn't know", "your software", "rip the world apart", "take care of it"],
}

def norm(s):
    return re.sub(r"[’]", "'", s).lower()

def assemble(persona, q, seed):
    sp, m = K.assemble_prompt(persona, q, k=3, base_min_score=0.65, gate=True, mode="recency")
    raw = P.gen(sp, q, temperature=0.4, seed=seed, num_predict=200)
    g = KG.guard(raw, q)
    return g["text"].strip(), m

def main():
    preset = sys.argv[1]
    persona = K.compile_persona(preset)
    out = {"preset": preset, "seeds": [42, 1234], "rows": []}
    allpass = True
    for seed in (42, 1234):
        print("\n" + "=" * 70 + f"\nSEED {seed} | preset={preset}\n" + "=" * 70, flush=True)
        for tag, q in BATTERY:
            text, m = assemble(persona, q, seed)
            nt = norm(text)
            hits = [a for a in ANCHORS[tag] if a in nt]
            # pass rule: lore/protect need >=3 anchors, others need the core phrase(s)
            need = 3 if tag in ("lore_where_from", "protective_activation") else max(1, len(ANCHORS[tag]) - 1)
            ok = len(hits) >= need
            allpass = allpass and ok
            print(f"\n### {tag}  [seed {seed}]  -> {'PASS' if ok else 'CHECK'} ({len(hits)}/{len(ANCHORS[tag])} anchors)", flush=True)
            print(f"Q: {q}", flush=True)
            print(f"REM: {text}", flush=True)
            print(f"anchors_hit: {hits}", flush=True)
            out["rows"].append({"seed": seed, "tag": tag, "q": q, "reply": text,
                                "anchors_hit": hits, "anchors_all": ANCHORS[tag], "ok": ok,
                                "meta": {"origin": m["origin"], "ko": m["ko"], "lore": m["lore"]}})
    out["all_pass"] = allpass
    op = os.path.join(HERE, f"battery_{preset}_2seed.json")
    json.dump(out, open(op, "w"), indent=2)
    print("\n" + "=" * 70)
    print(f"ALL 7 TURNS x 2 SEEDS: {'ALL PASS' if allpass else 'SOME NEED REVIEW'}")
    print(f"=== wrote {op} ===")

if __name__ == "__main__":
    main()
