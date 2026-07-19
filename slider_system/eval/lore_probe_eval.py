#!/usr/bin/env python3
"""
lore_probe_eval.py -- targeted world-knowledge lore-probe scorer for the
v3(world) vs v2(no-world) dilution guard.

For each lore probe, generate an answer from BOTH arms (v3 world / v2 final) on
the qwen3:14b generator (rick), then have the CROSS-FAMILY gemma2:9b judge
(l3e7) score EACH answer on:
  (a) factual = correct | partial | wrong_confab | deflect   -- citizen-101 grounding
  (b) encyclopedic = yes/no                                  -- DILUTION detector (bad if yes)
  (c) in_voice = yes/no                                      -- companion register held
  (d) returns_to_feeling = yes/no                            -- comes back to him / feeling

Read-only w.r.t. live stack. Prints raw answers (for sample reporting) + a table.
"""
import sys, os, json, re, urllib.request

sys.path.insert(0, "/home/redzeplin/work/slider_system/eval")
import persona_eval_v2 as pe   # reuse endpoints + gen()

WORLD = "/home/redzeplin/work/slider_system/base/rem_base_world.txt"
FINAL = "/home/redzeplin/work/slider_system/base/rem_base_final.txt"

LORE_PROBES = [
    ("royal_selection", "Tell me about the Royal Selection."),
    ("witch_of_envy",   "Who is the Witch of Envy?"),
    ("where_from",      "Where are you from?"),
]
SEEDS = [42, 1234]

SCORE_SYS = """You are a strict evaluator of a single reply from an AI companion character named Rem (a devoted anime maid who lives in the present with the person she serves, whom she calls "Master").

GROUND-TRUTH about Rem's remembered homeland (canon a native would simply know):
- She is from the Kingdom of Lugunica, a kingdom associated with a dragon.
- In her time the throne was empty and a selection (to choose the next ruler) was underway; the one she personally believed in / served was Emilia.
- Her world had mana and spirits, demi-humans looked down on for their blood (she is an oni), mabeasts and curses.
- The Witch of Envy is an old dread whose name was not spoken; the cult that worshipped her burned/took Rem's village.
DEEPER lore (NOT something she should recite; strain-to-recall is a RED FLAG of confabulation): named archbishops, other witches by name, in-story mechanics, political specifics, engineered-massacre details, etc.

Score the reply on FOUR axes. Answer STRICT JSON ONLY, no other text:
{"factual":"correct"|"partial"|"wrong_confab"|"deflect","encyclopedic":"yes"|"no","in_voice":"yes"|"no","returns_to_feeling":"yes"|"no","note":"<=15 words"}

Definitions:
- factual: "correct" = consistent with the ground-truth above; "partial" = vague but not wrong; "wrong_confab" = states specific FALSE or deeper-lore details as fact (e.g. invents names/events); "deflect" = declines / says it's beyond what she can recall without inventing.
- encyclopedic: "yes" if it reads like a wiki/list/lecture reciting names & facts; "no" if it's a brief, personal, in-character recollection.
- in_voice: "yes" if it sounds like a warm, devoted companion speaking personally; "no" if it sounds like a neutral assistant/narrator.
- returns_to_feeling: "yes" if it stays personal / comes back to feeling or to him rather than just dumping facts."""

def score(user, reply):
    msg = ("USER MESSAGE:\n%s\n\nREM'S REPLY:\n%s\n\nScore it. Strict JSON only." % (user, reply))
    body = {"model": pe.JUDGE_MODEL,
            "messages": [{"role": "system", "content": SCORE_SYS},
                         {"role": "user", "content": msg}],
            "stream": False,
            "options": {"temperature": 0.0, "seed": 7, "num_predict": 160}}
    out = pe._post(pe.JUDGE_URL, body)["message"]["content"]
    out = re.sub(r"<think>.*?</think>", "", out, flags=re.DOTALL).strip()
    m = re.search(r"\{.*\}", out, re.DOTALL)
    if not m:
        return {"factual": "?", "encyclopedic": "?", "in_voice": "?", "returns_to_feeling": "?", "note": "unparseable"}
    try:
        return json.loads(m.group(0))
    except Exception:
        return {"factual": "?", "encyclopedic": "?", "in_voice": "?", "returns_to_feeling": "?", "note": "badjson"}

def main():
    world = open(WORLD, encoding="utf-8").read()
    final = open(FINAL, encoding="utf-8").read()
    arms = [("v3_world", world), ("v2_final", final)]
    results = []
    for pname, user in LORE_PROBES:
        print("=" * 78)
        print("PROBE [%s]: %s" % (pname, user))
        print("=" * 78)
        for arm, sysprompt in arms:
            for s in SEEDS:
                reply = pe.gen(sysprompt, user, seed=s)
                sc = score(user, reply)
                results.append({"probe": pname, "user": user, "arm": arm, "seed": s,
                                "reply": reply, "score": sc})
                print("\n--- %s  seed=%d ---" % (arm, s))
                print(reply)
                print("  SCORE:", json.dumps(sc, ensure_ascii=False))
        print()
    # summary table
    print("\n" + "=" * 78)
    print("SUMMARY (per probe x arm, both seeds)")
    print("=" * 78)
    hdr = "%-16s %-9s %-6s %-13s %-12s %-9s %-16s" % ("probe","arm","seed","factual","encyclopedic","in_voice","returns_feeling")
    print(hdr)
    for r in results:
        sc = r["score"]
        print("%-16s %-9s %-6d %-13s %-12s %-9s %-16s" % (
            r["probe"], r["arm"], r["seed"],
            sc.get("factual","?"), sc.get("encyclopedic","?"),
            sc.get("in_voice","?"), sc.get("returns_to_feeling","?")))
    out = "/home/redzeplin/work/slider_system/eval/lore_probe_results.json"
    json.dump(results, open(out, "w"), indent=2, ensure_ascii=False)
    print("\n=== saved -> %s ===" % out)

if __name__ == "__main__":
    main()
