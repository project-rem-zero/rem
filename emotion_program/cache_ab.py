#!/usr/bin/env python3
"""Prompt-cache placement A/B (2026-07-12): live sessions show a deterministic 8.2s
first-token stall on every turn where canon injection CHANGES the system prompt
(prefix-cache invalidation, ~40% of turns). Candidate fix: keep the system prompt
byte-stable (persona + directive only) and carry the volatile canon block in the
FINAL USER MESSAGE instead. Measure, per arrangement, across 3 consecutive turns
with DIFFERENT canon injections:
  ttft proxy (wall time of a 1-token chat) + prompt_eval_count from ollama
  + canon-recall quality (does the reply state the card fact?) on full replies.
Arrangements:
  S = canon in SYSTEM (live today)      -> expect re-eval every canon change
  U = canon in the last USER message    -> expect stable cached prefix
Output: emotion_program/cache_ab.json"""
import json, subprocess, time

PERSONA = open("/home/redzeplin/ai-character/rem-persona-LIVE-conf.txt", encoding="utf-8").read()
FF = ("The CANON FACTS below are your true memories and outrank everything else on matters "
      "of fact. When a question is answered by a canon fact, state that fact plainly and "
      "correctly FIRST, in your own voice, THEN add your color or teasing. Never replace a "
      "known fact with affection or deflection, and never alter details (names, colors, numbers).")
HEADER = "\n\n=== CANON FACTS (ground truth for this reply) ===\n"

def lore(q):
    body = json.dumps({"query": q, "k": 3})
    r = subprocess.run(["curl", "-s", "-m", "25", "-X", "POST", "http://localhost:9898/lore",
                        "-H", "Content-Type: application/json", "-d", body],
                       capture_output=True, timeout=30, text=True)
    return json.loads(r.stdout).get("text", "")

TURNS = [
    ("Can you tell me about Felix Argyle?", "crusch|knight|healer"),
    ("Tell me about Wilhelm.", "sword"),
    ("Can you tell me more about Lugunica?", "dragon|kingdom"),
]

def chat(messages, npredict):
    # /v1 OpenAI-compatible endpoint - the EXACT path the live stack uses
    body = json.dumps({"model": "qwen3.6:35b-ctx8k", "stream": False,
                       "messages": messages, "max_tokens": npredict,
                       "temperature": 1.05, "frequency_penalty": 0.6,
                       "presence_penalty": 0.3})
    t0 = time.time()
    r = subprocess.run(["curl", "-s", "-m", "300",
                        "http://localhost:11434/v1/chat/completions",
                        "-H", "Content-Type: application/json",
                        "-H", "Authorization: Bearer default_api_key", "-d", body],
                       capture_output=True, timeout=310, text=True)
    dt = time.time() - t0
    d = json.loads(r.stdout)
    msg = (d.get("choices") or [{}])[0].get("message", {}).get("content", "")
    usage = d.get("usage", {})
    return (msg, dt, usage.get("prompt_tokens"), usage.get("completion_tokens"))

import re
res = {}
for arr in ("S", "U"):
    # warm the arrangement once (first eval always cold) with turn 0's canon
    hist = []
    rows = []
    for i, (q, pat) in enumerate(TURNS):
        g = lore(q)
        if arr == "S":
            system = PERSONA + "\n\n" + FF + HEADER + g
            user = q
        else:
            system = PERSONA + "\n\n" + FF
            user = HEADER.strip() + "\n" + g + "\n\n(He says:) " + q
        msgs = [{"role": "system", "content": system}] + hist + [{"role": "user", "content": user}]
        # 1-token probe = ttft proxy
        _, ttft, pec, _ = chat(msgs, 1)
        # full reply for recall grading (counts as the turn)
        reply, dt_full, pec2, ec2 = chat(msgs, 180)
        ok = bool(re.search(pat, reply or "", re.I))
        rows.append({"turn": i, "q": q[:40], "ttft_s": round(ttft, 2),
                     "prompt_eval": pec, "recall": ok})
        print(f"[{arr}] turn{i} ttft={ttft:.2f}s prompt_eval={pec} recall={'OK' if ok else 'MISS'}",
              flush=True)
        hist += [{"role": "user", "content": q},
                 {"role": "assistant", "content": (reply or "")[:400]}]
    res[arr] = rows

json.dump(res, open("/home/redzeplin/work/emotion_program/cache_ab.json", "w"), indent=1)
s_t = [r["ttft_s"] for r in res["S"][1:]]
u_t = [r["ttft_s"] for r in res["U"][1:]]
s_r = sum(r["recall"] for r in res["S"])
u_r = sum(r["recall"] for r in res["U"])
print(f"CACHE_AB system-placement ttft(turn2+)={s_t} recall={s_r}/3 | "
      f"user-placement ttft(turn2+)={u_t} recall={u_r}/3", flush=True)
