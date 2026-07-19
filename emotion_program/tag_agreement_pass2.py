#!/usr/bin/env python3
"""Pass 2: bias-controlled validation. For each sentence with a tag, ask a NEUTRAL
yes/no question: 'is delivering this line with <register> a reasonable choice?' -
no character framing, so the judge can't collapse to one register. Also ask the same
question for a RANDOM other register as a control: if yes-rate(control) is similar
to yes-rate(actual), the judge isn't discriminating and pass-1's number was noise."""
import json, random, re, subprocess

IN = "/home/redzeplin/work/emotion_program/tag_agreement.json"
OUT = "/home/redzeplin/work/emotion_program/tag_agreement_pass2.json"
REGS = ["neutral", "happy", "sad", "angry", "fearful", "surprised", "shy", "soft",
        "smug", "serious", "worried", "teary", "annoyed", "pained", "relaxed"]

def ask(text, reg):
    prompt = ("A voice actress must deliver the following line. Question: is delivering it in a "
              f"clearly {reg.upper()} register a reasonable, natural-sounding choice for this "
              "specific line? Consider only the line's content and phrasing. "
              "Answer with exactly one word: yes or no.\nLine: \"" + text.replace('"', "'") + "\"")
    body = json.dumps({"model": "qwen3.6:35b-ctx8k", "stream": False, "think": False,
                       "messages": [{"role": "user", "content": prompt}],
                       "options": {"num_predict": 4, "temperature": 0.0},
                       "keep_alive": "2h"})
    r = subprocess.run(["curl", "-s", "-m", "120", "http://localhost:11434/api/chat", "-d", body],
                       capture_output=True, timeout=130, text=True)
    try:
        w = json.loads(r.stdout)["message"]["content"].strip().lower()
        return w.startswith("y")
    except Exception:
        return None

d = json.load(open(IN))
items = [m for m in d["mismatches"]] + []
# also validate a sample of AGREED items as sanity anchor
rnd = random.Random(12)
res = {"actual_yes": 0, "actual_n": 0, "control_yes": 0, "control_n": 0, "per_tag": {}, "confirmed_bad": []}
sentences = [m for m in d["mismatches"] if m.get("tag_norm") in REGS]
print(f"validating {len(sentences)} pass-1 mismatches...", flush=True)
for i, m in enumerate(sentences):
    tag = m["tag_norm"]
    a = ask(m["text"], tag)
    ctrl_reg = rnd.choice([r for r in REGS if r != tag and r != m.get("judge")])
    c = ask(m["text"], ctrl_reg)
    if a is not None:
        res["actual_n"] += 1; res["actual_yes"] += int(a)
        pt = res["per_tag"].setdefault(tag, [0, 0]); pt[1] += 1; pt[0] += int(a)
        if a is False:
            res["confirmed_bad"].append({"tag": tag, "judge_p1": m.get("judge"),
                                         "text": m["text"][:200]})
    if c is not None:
        res["control_n"] += 1; res["control_yes"] += int(c)
    if (i + 1) % 20 == 0:
        print(f"  {i+1}/{len(sentences)} actual-ok {res['actual_yes']}/{res['actual_n']} "
              f"control-ok {res['control_yes']}/{res['control_n']}", flush=True)

res["actual_rate"] = round(res["actual_yes"] / max(1, res["actual_n"]), 3)
res["control_rate"] = round(res["control_yes"] / max(1, res["control_n"]), 3)
json.dump(res, open(OUT, "w"), indent=1)
print(f"PASS2 actual={res['actual_rate']} control={res['control_rate']} "
      f"confirmed_bad={len(res['confirmed_bad'])} -> {OUT}", flush=True)
