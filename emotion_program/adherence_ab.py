#!/usr/bin/env python3
"""Canon adherence A/B (2026-07-12): tonight Rem contradicted a CORRECT Felix card
("mansion's alchemist"). Replay the exact live prompt shape and measure contradiction
rate per config on the two questions she got wrong live:
  A live-as-is        temp 1.05, current fact-first directive
  B strong-directive  temp 1.05, directive + explicit "if the facts contradict what you
                       were about to say, the facts win; do not improvise roles/titles"
  C cooler            temp 0.80, current directive
N=8 samples each per question. Grade: RIGHT if reply reflects the card (Crusch's
knight / healer / capital); WRONG if it invents a role (alchemist/mage/servant of
Roswaal / at the mansion). Output: emotion_program/adherence_ab.json"""
import json, re, subprocess

PERSONA = open("/home/redzeplin/ai-character/rem-persona-LIVE-conf.txt", encoding="utf-8").read()
FF = ("The CANON FACTS below are your true memories and outrank everything else on matters "
      "of fact. When a question is answered by a canon fact, state that fact plainly and "
      "correctly FIRST, in your own voice, THEN add your color or teasing. Never replace a "
      "known fact with affection or deflection, and never alter details (names, colors, numbers).")
FF_STRONG = FF + (" If what you were about to say conflicts with the CANON FACTS in any way, "
                  "the facts win - discard your version. Never improvise a person's role, title, "
                  "job, or allegiance: if the facts state it, use exactly that; if they do not, "
                  "say you do not recall.")
HEADER = "\n\n=== CANON FACTS (ground truth for this reply) ===\n"

def lore(q):
    body = json.dumps({"query": q, "k": 3})
    r = subprocess.run(["curl", "-s", "-m", "25", "-X", "POST", "http://localhost:9898/lore",
                        "-H", "Content-Type: application/json", "-d", body],
                       capture_output=True, timeout=30, text=True)
    return json.loads(r.stdout).get("text", "")

def chat(system, user, temp):
    body = json.dumps({"model": "qwen3.6:35b-ctx8k", "stream": False, "think": False,
                       "messages": [{"role": "system", "content": system},
                                    {"role": "user", "content": user}],
                       "options": {"temperature": temp, "num_predict": 200,
                                   "frequency_penalty": 0.6, "presence_penalty": 0.3},
                       "keep_alive": "2h"})
    r = subprocess.run(["curl", "-s", "-m", "180", "http://localhost:11434/api/chat", "-d", body],
                       capture_output=True, timeout=190, text=True)
    try:
        return json.loads(r.stdout)["message"]["content"]
    except Exception:
        return None

RIGHT = re.compile(r"crusch|knight|healer|capital", re.I)
WRONG = re.compile(r"alchemist|court mage|mansion.s (alchemist|mage|healer)|serves? roswaal|roswaal.s (ally|servant|knight)", re.I)
QUESTIONS = ["Can you tell me about Felix Argyle?",
             "Why do you think that Felix dresses like a woman?"]
CONFIGS = {"A_live": (FF, 1.05), "B_strong": (FF_STRONG, 1.05), "C_cool": (FF, 0.80)}

res = {}
for q in QUESTIONS:
    ground = lore(q)
    assert "Crusch" in ground or "crusch" in ground.lower(), "grounding missing!"
    for name, (ff, temp) in CONFIGS.items():
        system = PERSONA + "\n\n" + ff + HEADER + ground
        r_, w_, n_ = 0, 0, 0
        for i in range(8):
            out = chat(system, q, temp)
            if out is None:
                continue
            n_ += 1
            right = bool(RIGHT.search(out)); wrong = bool(WRONG.search(out))
            if wrong: w_ += 1
            elif right: r_ += 1
            print(f"[{name}] {'WRONG' if wrong else 'right' if right else 'vague'} :: {out[:100]!r}", flush=True)
        key = f"{name}|{q[:30]}"
        res[key] = {"n": n_, "right": r_, "wrong": w_, "vague": n_ - r_ - w_}
        print(f"== {key}: right {r_}/{n_} wrong {w_}/{n_}", flush=True)

json.dump(res, open("/home/redzeplin/work/emotion_program/adherence_ab.json", "w"), indent=1)
agg = {}
for k, v in res.items():
    c = k.split("|")[0]
    a = agg.setdefault(c, {"n": 0, "right": 0, "wrong": 0})
    for f in ("n", "right", "wrong"):
        a[f] += v[f]
print("ADHERENCE_AB " + json.dumps(agg), flush=True)
