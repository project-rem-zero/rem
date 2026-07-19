#!/usr/bin/env python3
"""Canon retrieval diagnosis (2026-07-12 overnight): tonight Rem said Felix is "the
mansion's alchemist" - wrong, and suspicious of a retrieval miss. Loop the session's
actual canon questions against the live lore sidecar (:9898) and grade whether the
RIGHT card comes back. Output: hit/miss table + which query forms miss."""
import json, subprocess, sys

QUERIES = [
    # (query as he asked it live, expected card slug fragment)
    ("Can you tell me about Felix Argyle?", "felix"),
    ("Why do you think that Felix dresses like a woman?", "felix"),
    ("Okay, can you tell me about Beatrice?", "beatrice"),
    ("Tell me everything you know about Roswell", "roswaal"),          # ASR mishear form
    ("Tell me everything you know about Roswaal", "roswaal"),
    ("Can you tell me about the other princesses and their knights?", "crusch"),
    ("Can you tell me more about Locunica and what you know about it?", "lugunica"),  # mishear form
    ("Can you tell me more about Lugunica?", "lugunica"),
    ("What do you mean Subaru gave you your name?", "subaru"),
    ("Do you know what he did to your village?", "roswaal"),
    ("Can you tell me about Wilhelm?", "wilhelm"),
    ("Tell me about your sister", "ram"),
    ("What weapon do you use?", "rem"),
]

def retrieve(q):
    body = json.dumps({"query": q, "k": 3})
    r = subprocess.run(["curl", "-s", "-m", "20", "http://localhost:9898/retrieve",
                        "-H", "Content-Type: application/json", "-d", body],
                       capture_output=True, timeout=25, text=True)
    try:
        d = json.loads(r.stdout)
        return d if isinstance(d, list) else d.get("cards", d.get("results", []))
    except Exception:
        return None

hits, rows = 0, []
for q, want in QUERIES:
    cards = retrieve(q)
    if cards is None:
        rows.append({"q": q, "want": want, "got": "SIDECAR_ERROR"})
        continue
    names = []
    for c in cards:
        if isinstance(c, dict):
            names.append(str(c.get("slug") or c.get("title") or c.get("id") or "")[:40])
        else:
            names.append(str(c)[:40])
    ok = any(want in n.lower() for n in names)
    hits += ok
    rows.append({"q": q[:60], "want": want, "hit": ok, "got": names})
    print(("HIT " if ok else "MISS") + f" want={want:10s} got={names} q={q[:55]!r}", flush=True)

print(f"\nCANON_RETRIEVAL {hits}/{len(QUERIES)}", flush=True)
json.dump(rows, open("/home/redzeplin/work/emotion_program/canon_retrieval_diag.json", "w"), indent=1)
