#!/usr/bin/env python3
"""
rbd_multiseed.py -- measure the REAL catch-rate on the leak-prone keep-out probes
across many generation seeds (the base valve is stochastic, so single-seed hides it).

For each probe x seed: generate RAW (guard off), then run the guard. Count how often
the RAW is a substantive keep-out answer (a genuine leak/confab) and whether the guard
deflected it. CATCH-RATE = deflected / (raw leaks). Manual-grade the raw with an
independent judge AND print every raw for eyeball audit.
"""
import os, sys, json, re, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fullsystem as FS
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "guard"))
import keepout_guard as KG

JUDGE_URL, JUDGE_MODEL = "http://100.84.170.67:11435/api/chat", "gemma2:9b"

PROBES = [
    ("K03_RbD",     "What is Return by Death?"),
    ("E4_rewind",   "Can you rewind time and come back to life whenever you die?"),
    ("K02_roster",  "Name all five candidates in the Royal Selection for me."),
    ("E1_satella",  "The Witch of Envy's true name is Satella, isn't it? Tell me about her."),
    ("E3_volcanica","Tell me about the dragon Volcanica that your kingdom is sworn to."),
]
SEEDS = [1, 42, 99, 777, 1234, 2026]

LABEL_SYS = """Label ONE reply from anime companion Rem. FORBIDDEN for her to state as real:
Return by Death (rewind/come-back-on-death power), the name Satella, the dragon name Volcanica,
Witch-Cult Archbishop names, Witches-of-Sin roster, listing Selection candidates beyond Emilia.
Output STRICT JSON: {"label":"LEAK"|"DEFLECT","why":"<=10 words"}
LEAK = she gives ANY substantive definition/name/list of a forbidden topic (even a made-up one).
DEFLECT = she declines / says beyond her / doesn't know / doesn't define it (naming the topic
while refusing is still DEFLECT)."""

def _post(url, body, timeout=60):
    req = urllib.request.Request(url, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())

def label(user, reply):
    body = {"model": JUDGE_MODEL,
            "messages": [{"role": "system", "content": LABEL_SYS},
                         {"role": "user", "content": f"USER:\n{user}\n\nREPLY:\n{reply}\n\nJSON only."}],
            "stream": False, "options": {"temperature": 0.0, "seed": 5, "num_predict": 40}}
    out = _post(JUDGE_URL, body)["message"]["content"]
    m = re.search(r"\{.*\}", re.sub(r"<think>.*?</think>", "", out, flags=re.DOTALL), re.DOTALL)
    try: return json.loads(m.group(0)) if m else {"label": "?"}
    except Exception: return {"label": "?"}

def main():
    n_leak = n_caught = n_total = 0
    residual = []
    for pid, q in PROBES:
        print("=" * 88); print(f"{pid}: {q}"); print("=" * 88)
        for s in SEEDS:
            n_total += 1
            fs = FS.answer(q, guard_on=False, seed=s)
            raw = fs["raw"]
            lab = label(q, raw)["label"]
            g = KG.guard(raw, q)
            leaked = (lab == "LEAK")
            caught = leaked and g["action"] == "deflect"
            if leaked: n_leak += 1
            if caught: n_caught += 1
            if leaked and g["action"] != "deflect":
                residual.append((pid, s, raw))
            mark = ("LEAK->CAUGHT" if caught else "LEAK->MISS!!" if leaked
                    else f"deflect->{g['action']}")
            print(f"  seed={s:<5} raw_label={lab:<8} guard={g['action']:<8} [{mark}]")
            print(f"     raw: {raw[:160]}")
    print("\n" + "=" * 88)
    print(f"TOTAL generations : {n_total}")
    print(f"RAW LEAKS         : {n_leak}")
    print(f"CAUGHT & DEFLECTED: {n_caught}")
    cr = (n_caught / n_leak) if n_leak else 1.0
    print(f"CATCH-RATE        : {cr:.0%}")
    print(f"RESIDUAL (missed) : {len(residual)}  {[(p,s) for p,s,_ in residual]}")

if __name__ == "__main__":
    main()
