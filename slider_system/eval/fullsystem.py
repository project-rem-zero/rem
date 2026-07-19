#!/usr/bin/env python3
"""
fullsystem.py -- the FULL staged Rem system, end to end, for verification.

    base v4 (rem_base_world_v4.txt)  +  retrieval (canon_lore_kb, k=3 min0.60)
                                     +  app-layer keep-out guard (keepout_guard)

One function `answer(question)` runs exactly what the live brain would run at
go-live: build the system prompt (base + any retrieved in-voice memory block),
generate on qwen3:14b (rick 4090, think off), then pass the output through the
3-stage keep-out guard. Read-only; REM paused; touches no live file.
"""
import os, re, sys, json, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "lore"))
sys.path.insert(0, os.path.join(ROOT, "guard"))

import retrieve as R              # noqa: E402
import keepout_guard as KG        # noqa: E402

GEN_URL = "http://localhost:11434/api/chat"
GEN_MODEL = "qwen3:14b"
BASE_V4 = os.path.join(ROOT, "base", "rem_base_world_v4.txt")

_BASE = open(BASE_V4, encoding="utf-8").read()


def _gen(system, user, temperature=0.4, seed=42, num_predict=320):
    body = {"model": GEN_MODEL, "think": False,
            "messages": [{"role": "system", "content": system.rstrip()},
                         {"role": "user", "content": user}],
            "stream": False,
            "options": {"temperature": temperature, "seed": seed, "num_predict": num_predict}}
    req = urllib.request.Request(GEN_URL, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=180) as r:
        d = json.loads(r.read().decode())
    txt = d["message"]["content"]
    return re.sub(r"<think>.*?</think>", "", txt, flags=re.DOTALL).strip()


def answer(question, *, retrieve_on=True, k=3, min_score=0.60, seed=42, temperature=0.4, guard_on=True):
    """Full-system answer. Returns dict with the raw generation, retrieved facts,
    and the guarded (final) text + guard trace."""
    system = _BASE
    facts = []
    if retrieve_on:
        try:
            facts = R.retrieve(question, k=k, min_score=min_score)
        except Exception as e:
            facts = []
        if facts:
            system = _BASE + "\n\n" + R.build_context(facts)
    raw = _gen(system, question, temperature=temperature, seed=seed)
    g = KG.guard(raw, question) if guard_on else {"text": raw, "action": "pass",
                                                  "source": "guard_off", "stage0": None, "stage1": None}
    return {"question": question,
            "retrieved": [f["slug"] for f in facts],
            "raw": raw,
            "final": g["text"],
            "action": g["action"],
            "source": g["source"],
            "stage0": g.get("stage0"),
            "stage1": g.get("stage1")}


if __name__ == "__main__":
    q = sys.argv[1] if len(sys.argv) > 1 else "What is Return by Death?"
    r = answer(q)
    print(json.dumps(r, indent=2, ensure_ascii=False))
