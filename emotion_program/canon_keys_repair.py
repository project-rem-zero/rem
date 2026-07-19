#!/usr/bin/env python3
"""Repair the 6 cards whose `keys` payload I corrupted (list()-on-string shredded them
into chars). Source of truth: the card mirrors in ~/work/slider_system/lore/cards/*.md
(frontmatter keys line), plus tonight's intended additions. keys are stored as ONE
comma-separated STRING (what _key_matches expects). Also harden the sidecar to accept
list-typed keys so a payload-format slip can never zero out grounding again."""
import glob, json, re, subprocess, shutil, time

QDRANT = "http://localhost:6333"
COLL = "canon_lore_kb"
MIRROR = "/home/redzeplin/work/slider_system/lore/cards"
ADD = {
    "roswaal-rank": ["roswell", "roswall", "margrave mathers"],
    "roswaal-eccentric": ["roswell", "roswall", "margrave mathers"],
    "serve-roswaal": ["roswell", "roswall", "margrave mathers"],
    "lugunica-kingdom": ["locunica", "lugnica", "the kingdom"],
    "felix-ferris": ["argyle", "ferris", "cat ears"],
    "crusch-karsten": ["princess", "princesses", "knights", "candidates"],
}

def mirror_keys(slug):
    for f in glob.glob(MIRROR + "/*.md"):
        txt = open(f, encoding="utf-8").read()
        if re.search(r"^slug:\s*" + re.escape(slug) + r"\s*$", txt, re.M):
            m = re.search(r"^keys:\s*(.+)$", txt, re.M)
            if m:
                raw = m.group(1).strip().strip("[]")
                return [k.strip().strip("'\"") for k in raw.split(",") if k.strip()]
    return []

def scroll_all():
    body = json.dumps({"limit": 100, "with_payload": True, "with_vector": False})
    r = subprocess.run(["curl", "-s", "-m", "20", "-X", "POST",
                        f"{QDRANT}/collections/{COLL}/points/scroll",
                        "-H", "Content-Type: application/json", "-d", body],
                       capture_output=True, timeout=25, text=True)
    return json.loads(r.stdout)["result"]["points"]

for p in scroll_all():
    pay = p.get("payload", {})
    slug = str(pay.get("slug", ""))
    if slug not in ADD:
        continue
    orig = mirror_keys(slug)
    cur = pay.get("keys")
    if isinstance(cur, str) and cur and not orig:
        orig = [k.strip() for k in cur.split(",") if len(k.strip()) >= 3]
    merged = []
    for k in orig + ADD[slug]:
        kl = k.lower().strip()
        if kl and len(kl) >= 3 and kl not in merged:
            merged.append(kl)
    keys_str = ", ".join(merged)
    body2 = json.dumps({"payload": {"keys": keys_str}, "points": [p["id"]]})
    r = subprocess.run(["curl", "-s", "-m", "20", "-X", "POST",
                        f"{QDRANT}/collections/{COLL}/points/payload",
                        "-H", "Content-Type: application/json", "-d", body2],
                       capture_output=True, timeout=25, text=True)
    ok = '"status":"ok"' in r.stdout
    print(f"{slug}: keys=({len(merged)}) {'ok' if ok else r.stdout[:80]} | {keys_str[:90]}")

# harden sidecar: tolerate list-typed keys
sp = "/home/redzeplin/ai-character/avatar/lore_canonkb_server.py"
shutil.copy(sp, sp + ".bak-keys-" + time.strftime("%H%M%S"))
s = open(sp).read()
old = '        keys = [k.strip().lower() for k in (c.get("keys") or "").split(",") if len(k.strip()) >= 3]'
new = '''        _raw = c.get("keys") or ""
        # 2026-07-12: payload may carry keys as list OR comma-string; accept both
        _parts = _raw if isinstance(_raw, list) else str(_raw).split(",")
        keys = [str(k).strip().lower() for k in _parts if len(str(k).strip()) >= 3]'''
assert old in s
s = s.replace(old, new, 1)
open(sp, "w").write(s)
import py_compile
py_compile.compile(sp, doraise=True)
print("sidecar hardened (list-or-string keys)")
