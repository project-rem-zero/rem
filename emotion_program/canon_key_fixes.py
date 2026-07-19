#!/usr/bin/env python3
"""Additive canon fixes from tonight's retrieval diagnosis (stack is down - maintenance):
1. qdrant card keys: add ASR-mishear aliases (roswell, locunica, lugnica) and
   royal-selection phrasings (princess, knights, candidates) to the right cards.
2. lore gate regex (basic_memory_agent.py): add the same mishear forms so the gate
   fires when he says a name the ASR garbled. Takes effect at next avatar start.
Then re-run the 3 failing diagnosis queries."""
import json, subprocess, re, shutil, time

QDRANT = "http://localhost:6333"
COLL = "canon_lore_kb"

def scroll_all():
    body = json.dumps({"limit": 100, "with_payload": True, "with_vector": False})
    r = subprocess.run(["curl", "-s", "-m", "20", "-X", "POST",
                        f"{QDRANT}/collections/{COLL}/points/scroll",
                        "-H", "Content-Type: application/json", "-d", body],
                       capture_output=True, timeout=25, text=True)
    return json.loads(r.stdout)["result"]["points"]

ADD_KEYS = {
    "roswaal":  ["roswell", "roswall", "margrave mathers"],
    "lugunica": ["locunica", "lugnica", "the kingdom"],
    "crusch":   ["princess", "princesses", "knights", "candidates", "royal selection candidates"],
    "felix":    ["argyle", "ferris", "cat ears"],
}

pts = scroll_all()
print("cards:", len(pts))
for p in pts:
    pay = p.get("payload", {})
    slug = str(pay.get("slug", ""))
    for frag, keys in ADD_KEYS.items():
        if frag in slug.lower():
            cur = list(pay.get("keys", []) or [])
            new = [k for k in keys if k not in cur]
            if not new:
                continue
            pay["keys"] = cur + new
            body = json.dumps({"points": [{"id": p["id"], "payload": pay,
                                           "vector": {}}]})
            # payload-only update endpoint (no vector needed)
            body2 = json.dumps({"payload": {"keys": pay["keys"]}, "points": [p["id"]]})
            r = subprocess.run(["curl", "-s", "-m", "20", "-X", "POST",
                                f"{QDRANT}/collections/{COLL}/points/payload",
                                "-H", "Content-Type: application/json", "-d", body2],
                               capture_output=True, timeout=25, text=True)
            ok = '"status":"ok"' in r.stdout or '"result"' in r.stdout
            print(f"keys+ {slug}: {new} -> {'ok' if ok else r.stdout[:80]}")

# 2) gate regex additions
p = "/home/redzeplin/ai-character/avatar/Open-LLM-VTuber/src/open_llm_vtuber/agent/agents/basic_memory_agent.py"
shutil.copy(p, p + ".bak-gate-" + time.strftime("%H%M%S"))
s = open(p).read()
old = "roswaal|roswall|"
assert old in s
if "roswell" not in s:
    s = s.replace(old, "roswaal|roswall|roswell|", 1)
old2 = "lugunica|re:?zero|"
assert old2 in s
if "locunica" not in s:
    s = s.replace(old2, "lugunica|lugnica|locunica|re:?zero|princess(es)?|knights?|candidates?|", 1)
open(p, "w").write(s)
import py_compile
py_compile.compile(p, doraise=True)
print("gate regex: mishear + royal-selection forms added (next avatar start)")
