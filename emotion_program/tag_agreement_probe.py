#!/usr/bin/env python3
"""emotion_program/tag_agreement_probe.py -- does her emotion TAG match what she SAID?
(2026-07-12 overnight; owner: "some dialogue clearly shouldn't have certain emotions")

For every sentence of every AI reply in tonight's session histories: strip the tag,
ask the 35B (as judge, on the free 4090) which register the TEXT itself calls for,
and compare to the tag she actually used. Output: agreement rate overall + per tag,
and a mismatch gallery (worst first) at emotion_program/tag_agreement.json.
"""
import glob, json, re, subprocess, time

HIST = sorted(glob.glob("/home/redzeplin/ai-character/avatar/Open-LLM-VTuber/chat_history/mao_pro_001/2026-07-1[12]_*.json"))[-3:]
OUT = "/home/redzeplin/work/emotion_program/tag_agreement.json"
REGS = ["neutral", "happy", "sad", "angry", "fearful", "surprised", "shy", "soft",
        "smug", "serious", "worried", "teary", "annoyed", "pained", "relaxed"]
ALIAS = {"smile": "happy", "smiling": "happy", "joy": "happy", "laugh": "happy",
         "smirk": "smug", "smirking": "smug", "playful": "smug", "grin": "smug",
         "embarrassed": "shy", "nervous": "worried", "softly": "soft",
         "murmuring": "soft", "whisper": "soft", "crying": "teary", "pout": "annoyed",
         "troubled": "worried", "startled": "surprised", "shocked": "surprised",
         "determined": "serious", "pain": "pained", "hurt": "pained", "confused": "worried"}

def judge(text):
    prompt = ("You label the emotional register of a single spoken line from a gentle, "
              "devoted maid character. Choose EXACTLY ONE word from this list that best "
              "fits how the line should be delivered: " + ", ".join(REGS) + ".\n"
              "Reply with only that one word.\nLine: \"" + text.replace('"', "'") + "\"")
    body = json.dumps({"model": "qwen3.6:35b-ctx8k", "stream": False, "think": False,
                       "messages": [{"role": "user", "content": prompt}],
                       "options": {"num_predict": 8, "temperature": 0.0},
                       "keep_alive": "2h"})
    r = subprocess.run(["curl", "-s", "-m", "120", "http://localhost:11434/api/chat",
                        "-d", body], capture_output=True, timeout=130, text=True)
    try:
        w = json.loads(r.stdout)["message"]["content"].strip().lower()
        w = re.sub(r"[^a-z]", "", w)
        return w if w in REGS else None
    except Exception:
        return None

items = []
for h in HIST:
    d = json.load(open(h))
    for m in d:
        if m.get("role") != "ai":
            continue
        content = m.get("content", "")
        # split into (tag, sentence) pairs
        parts = re.split(r"(\[[a-z]+\])", content)
        cur_tag = None
        for p in parts:
            t = re.match(r"\[([a-z]+)\]$", p)
            if t:
                cur_tag = t.group(1)
                continue
            for sent in re.split(r"(?<=[.!?])\s+", p.strip()):
                sent = sent.strip()
                if len(re.sub(r"[^A-Za-z]", "", sent)) < 8:
                    continue
                items.append({"tag": cur_tag, "text": sent[:220], "file": h.split("/")[-1]})

print(f"judging {len(items)} sentences...", flush=True)
agree = 0; scored = 0; per_tag = {}
for i, it in enumerate(items):
    norm = ALIAS.get(it["tag"], it["tag"]) if it["tag"] else None
    v = judge(it["text"])
    it["judge"] = v
    it["tag_norm"] = norm
    if v and norm:
        scored += 1
        ok = (v == norm) or (v in ("neutral", "soft") and norm in ("neutral", "soft", "relaxed")) \
             or (v in ("worried", "fearful") and norm in ("worried", "fearful")) \
             or (v in ("sad", "teary", "pained") and norm in ("sad", "teary", "pained"))
        it["agree"] = ok
        agree += ok
        pt = per_tag.setdefault(norm, [0, 0]); pt[1] += 1; pt[0] += ok
    if (i + 1) % 25 == 0:
        print(f"  {i+1}/{len(items)} agreement so far: {agree}/{scored}", flush=True)

mism = [it for it in items if it.get("agree") is False]
mism.sort(key=lambda x: (x["tag_norm"] or "", x["judge"] or ""))
result = {"n_sentences": len(items), "n_scored": scored, "agreement": round(agree / max(1, scored), 3),
          "per_tag": {k: {"agree": v[0], "n": v[1]} for k, v in sorted(per_tag.items())},
          "mismatches": mism}
json.dump(result, open(OUT, "w"), indent=1)
print("AGREEMENT", result["agreement"], "scored", scored, "->", OUT, flush=True)
