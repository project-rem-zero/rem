#!/usr/bin/env python3
"""Canon retrieval diagnosis v2 - correct API (POST /lore -> {"text": grounding_block}).
Grade: does the grounding text contain the content keywords the answer needs?"""
import json, subprocess

QUERIES = [
    ("Can you tell me about Felix Argyle?", ["crusch", "knight", "healer"], "felix"),
    ("Why do you think that Felix dresses like a woman?", ["crusch", "knight", "healer"], "felix"),
    ("Okay, can you tell me about Beatrice?", ["library", "spirit", "archive"], "beatrice"),
    ("Tell me everything you know about Roswell", ["roswaal", "margrave", "mansion"], "roswaal-via-mishear"),
    ("Tell me everything you know about Roswaal", ["roswaal", "margrave", "mansion"], "roswaal"),
    ("Can you tell me about the other princesses and their knights?", ["crusch", "karsten"], "crusch"),
    ("Can you tell me more about Locunica and what you know about it?", ["lugunica", "dragon", "kingdom"], "lugunica-via-mishear"),
    ("Can you tell me more about Lugunica?", ["lugunica", "dragon", "kingdom"], "lugunica"),
    ("Do you know what he did to your village?", ["roswaal", "village", "cult"], "village-context"),
    ("Can you tell me about Wilhelm?", ["wilhelm", "sword"], "wilhelm"),
    ("Tell me about your sister", ["ram", "sister", "horn"], "ram"),
    ("What weapon do you use?", ["flail", "morning star", "morningstar"], "rem-weapon"),
]

def lore(q):
    body = json.dumps({"query": q, "k": 3})
    r = subprocess.run(["curl", "-s", "-m", "25", "-X", "POST", "http://localhost:9898/lore",
                        "-H", "Content-Type: application/json", "-d", body],
                       capture_output=True, timeout=30, text=True)
    try:
        return json.loads(r.stdout).get("text", "")
    except Exception:
        return None

hits, rows = 0, []
for q, kws, label in QUERIES:
    t = lore(q)
    if t is None:
        print(f"ERR  {label}", flush=True); rows.append({"label": label, "err": True}); continue
    low = t.lower()
    ok = any(k in low for k in kws)
    hits += ok
    got = ", ".join(k for k in kws if k in low) or "(none)"
    print(("HIT " if ok else "MISS") + f" {label:22s} matched: {got:24s} len={len(t)}", flush=True)
    rows.append({"label": label, "hit": ok, "matched": got, "text_head": t[:150]})

print(f"CANON_RETRIEVAL {hits}/{len(QUERIES)}", flush=True)
json.dump(rows, open("/home/redzeplin/work/emotion_program/canon_retrieval_diag.json", "w"), indent=1)
