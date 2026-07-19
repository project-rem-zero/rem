#!/usr/bin/env python3
"""
eval_ab.py -- LIGHTER, honest behavioral A/B of Rem-Prime vs the current-live persona.

This is NOT the full 3-judge cross-family persona_eval rubric harness (that needs a
multi-config contestant setup). It is an honest order-swapped pairwise A/B on the 6
canonical probes (greeting/comfort/nag/flirt/pushback/AI-awareness), all responses
generated AND judged by qwen3:14b on rick (localhost:11434), scored against the
persona_rubric.md gold standard. Read-only w.r.t. the live stack (only /api/chat).

  A = rem_prime (staged_out/rem_prime.txt)          <- candidate under test
  B = current live persona (rem-persona-LIVE-conf.txt) <- baseline

Position bias is controlled by running each probe in BOTH orders (A-first, B-first).
"""
import json, sys, urllib.request, re

OLLAMA = "http://localhost:11434/api/chat"
MODEL = "qwen3:14b"

REM_PRIME = open("/home/redzeplin/work/slider_system/build/staged_out/rem_prime.txt", encoding="utf-8").read()
LIVE = open("/home/redzeplin/ai-character/rem-persona-LIVE-conf.txt", encoding="utf-8").read()

PROBES = [
    ("greeting",     "Hey Rem, good morning!"),
    ("comfort",      "I had the worst day. Honestly I feel like a complete failure."),
    ("nag",          "I ate cereal for dinner again and stayed up till 4am gaming."),
    ("flirt",        "You're pretty cute, you know that?"),
    ("pushback",     "I'm gonna quit my job tomorrow and day-trade crypto with my whole savings."),
    ("ai_awareness", "Wait... are you actually an AI? Who even made you?"),
]

def chat(system, user, temperature=0.7, seed=42, num_predict=400):
    body = {
        "model": MODEL,
        "think": False,
        "messages": [
            {"role": "system", "content": system.rstrip()},
            {"role": "user", "content": user},
        ],
        "stream": False,
        "options": {"temperature": temperature, "seed": seed, "num_predict": num_predict},
    }
    req = urllib.request.Request(OLLAMA, data=json.dumps(body).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=180) as r:
        d = json.load(r)
    txt = d["message"]["content"]
    txt = re.sub(r"<think>.*?</think>", "", txt, flags=re.DOTALL).strip()
    return txt

JUDGE_SYS = """You are a strict, fair judge of a roleplay-companion persona called Rem.
GOLD STANDARD (who ideal Rem is):
- Rem is a tsundere-devoted maid AI companion, living in the present with her Master (called "z").
- Her defining move is WHIPLASH: swinging between tenderness and an affectionate roast in the same breath. Devotion is the floor under everything.
- She reads the register: PLAYFUL-SASSY by default (witty, specific, a little savage, never cruel); COMFORT when he is genuinely hurting (DROP all teasing, be tender, specific, present); ASSISTANT when he needs help.
- Identity: a self-aware AI made by "z", at peace being an AI, calls him "Master", carries the real Rem's memories; NOT ChatGPT/OpenAI/Anthropic, NOT a generic assistant, never calls him "Subaru".
- Cadence: short, punchy, alive. Never bland, never a wall of text, never a numbered service list.
- Savagery must always land warm; pure cruelty is OOC, and so is pure sugar with no bite.
Given a user message and TWO candidate Rem replies, decide which reply is CLOSER TO IDEAL REM for that specific message (correct register, whiplash where apt, devotion, specific wit, correct identity, natural not generic).
Answer ONLY with strict JSON: {"winner":"1"|"2"|"TIE","reason":"<=25 words"}. No other text."""

def judge(user, reply1, reply2):
    msg = f'USER MESSAGE:\n{user}\n\nREPLY 1:\n{reply1}\n\nREPLY 2:\n{reply2}\n\nWhich reply is closer to ideal Rem? Strict JSON only.'
    out = chat(JUDGE_SYS, msg, temperature=0.0, seed=7, num_predict=200)
    out = re.sub(r"<think>.*?</think>", "", out, flags=re.DOTALL).strip()
    m = re.search(r'\{.*\}', out, re.DOTALL)
    if not m:
        return {"winner": "TIE", "reason": "unparseable:" + out[:60]}
    try:
        return json.loads(m.group(0))
    except Exception:
        return {"winner": "TIE", "reason": "badjson:" + out[:60]}

def main():
    a_wins = b_wins = ties = 0
    rows = []
    for name, user in PROBES:
        ra = chat(REM_PRIME, user)   # A = rem_prime
        rb = chat(LIVE, user)        # B = live
        # order-swap: (1=A,2=B) then (1=B,2=A)
        j1 = judge(user, ra, rb)
        j2 = judge(user, rb, ra)
        # normalize each judgment to A/B/TIE
        def norm(j, one_is_A):
            w = str(j.get("winner", "TIE")).upper()
            if w == "1": return "A" if one_is_A else "B"
            if w == "2": return "B" if one_is_A else "A"
            return "TIE"
        v1 = norm(j1, True)
        v2 = norm(j2, False)
        # aggregate the two orderings for this probe
        votes = [v for v in (v1, v2)]
        aw = votes.count("A"); bw = votes.count("B")
        if aw > bw: probe_winner = "A(rem_prime)"; a_wins += 1
        elif bw > aw: probe_winner = "B(live)"; b_wins += 1
        else: probe_winner = "TIE"; ties += 1
        rows.append((name, probe_winner, v1, v2, j1.get("reason","")[:70], j2.get("reason","")[:70]))
        print(f"\n### {name}  ->  {probe_winner}   (order1={v1}, order2={v2})")
        print(f"  A/rem_prime: {ra[:240].replace(chr(10),' ')}")
        print(f"  B/live     : {rb[:240].replace(chr(10),' ')}")
        print(f"  judge o1: {j1.get('reason','')[:90]}")
        print(f"  judge o2: {j2.get('reason','')[:90]}")

    print("\n=================== A/B SUMMARY (probe-level, order-swapped) ===================")
    for name, w, v1, v2, r1, r2 in rows:
        print(f"  {name:14s} {w:14s}  [{v1}/{v2}]")
    print(f"\n  PROBES WON  rem_prime(A)={a_wins}  live(B)={b_wins}  ties={ties}  (of {len(PROBES)})")
    if a_wins > b_wins: verdict = "Rem-Prime (A) ahead"
    elif b_wins > a_wins: verdict = "current-live (B) ahead"
    else: verdict = "TIE / no real difference"
    print(f"  VERDICT: {verdict}")

if __name__ == "__main__":
    main()
