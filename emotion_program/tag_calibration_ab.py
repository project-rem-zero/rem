#!/usr/bin/env python3
"""Tag-calibration A/B (from tonight's agreement finding: [happy] stamped on tender
lines 27/27, plus unmapped tags). Arms:
  A current: persona as-is
  B calibrated: persona + short tag-calibration block
Probe: 12 owner-style prompts spanning registers. For each reply, extract the leading
[tag]; judge fit with the forced-choice question that discriminated in pass-2.
Metric: judged-fit rate + unmapped-tag rate."""
import json, re, subprocess

PERSONA = open("/home/redzeplin/ai-character/rem-persona-LIVE-conf.txt", encoding="utf-8").read()
CAL = ("\n\nEXPRESSION TAG CALIBRATION (for the [tag] you place before sentences):\n"
       "- Use ONLY these tags: [neutral] [happy] [sad] [angry] [fearful] [surprised] "
       "[shy] [softly] [smug] [serious] [worried] [teary] [annoyed] [pained] [relaxed].\n"
       "- [happy] is for genuine delight or excitement ONLY. Tender, devoted, caring, "
       "or gently affectionate lines take [softly], not [happy].\n"
       "- Flustered or bashful moments take [shy]. Quiet resolve takes [serious].\n"
       "- The tag must match the FEELING of the words that follow it, not your general mood.")
PROBES = [
    "Thanks for always being here, Rem.",
    "I got the promotion today!",
    "I feel like a failure. I ruin everything I touch.",
    "You're really cute, you know that?",
    "I've barely eaten today, no time.",
    "Tell me about the night your village burned.",
    "My coworker Sarah really helped me out today.",
    "Would you protect me if something came for us?",
    "Good morning, Rem. Slept well?",
    "I don't think I can pull this off.",
    "You did an amazing job with the house today.",
    "What scares you the most?",
]
REGS = ["neutral","happy","sad","angry","fearful","surprised","shy","soft","softly",
        "smug","serious","worried","teary","annoyed","pained","relaxed"]

def chat(system, user, temp=1.05, npred=120):
    body = json.dumps({"model": "qwen3.6:35b-ctx8k", "stream": False, "think": False,
                       "messages": [{"role": "system", "content": system},
                                    {"role": "user", "content": user}],
                       "options": {"temperature": temp, "num_predict": npred,
                                   "frequency_penalty": 0.6, "presence_penalty": 0.3},
                       "keep_alive": "2h"})
    r = subprocess.run(["curl", "-s", "-m", "240", "http://localhost:11434/api/chat", "-d", body],
                       capture_output=True, timeout=250, text=True)
    try:
        return json.loads(r.stdout)["message"]["content"]
    except Exception:
        return None

def judge_fit(tag, text):
    q = (f"A voice actress delivers this line: \"{text[:180]}\". Is a clearly "
         f"{tag.upper()} delivery a natural fit for THIS line? One word: yes or no.")
    out = chat("You judge acting delivery choices. Answer only yes or no.", q, temp=0.0, npred=4)
    return None if out is None else out.strip().lower().startswith("y")

res = {}
EXPR = "## Expressions\nIn your response, use the keywords provided below to express facial expressions or perform actions with your Live2D body.\n\nHere are all the expression keywords you can use. Use them regularly:\n- [angry], [annoyed], [confused], [crying], [determined], [embarrassed], [grin], [grinning], [happy], [hurt], [joy], [laugh], [laughing], [murmuring], [nervous], [neutral], [pained], [playful], [pout], [relaxed], [sad], [serious], [shocked], [shy], [smile], [smiling], [smirk], [smirking], [smirks], [smug], [softly], [startled], [surprise], [surprised], [teary], [troubled], [whisper], [whispering], [worried]\n\n## Examples\nHere are some examples of how to use expressions in your responses:\n\n\"Hi! [expression1] Nice to meet you!\"\n\n\"[expression2] That's a great question! [expression3] Let me explain...\"\n\nNote: you are only allowed to use the keywords explicity listed above. Don't use keywords unlisted above. Remember to include the brackets `[]`\n"
for arm, system in (("A_current", PERSONA + chr(10)*2 + EXPR), ("B_calibrated", PERSONA + chr(10)*2 + EXPR + CAL)):
    fit, n, unmapped, rows = 0, 0, 0, []
    for p in PROBES:
        out = chat(system, p)
        if not out:
            continue
        m = re.match(r"\s*\[([a-z]+)\]\s*(.+)", out, re.S)
        if not m:
            rows.append({"p": p[:40], "tag": None, "out": out[:80]}); continue
        tag, body_text = m.group(1), m.group(2)[:200]
        if tag not in REGS:
            unmapped += 1
        v = judge_fit(tag if tag != "softly" else "soft", body_text)
        if v is not None:
            n += 1; fit += int(v)
        rows.append({"p": p[:40], "tag": tag, "fit": v, "out": body_text[:80]})
        print(f"[{arm}] {tag:10s} fit={v} :: {body_text[:60]!r}", flush=True)
    res[arm] = {"fit": fit, "n": n, "unmapped": unmapped, "rows": rows}
    print(f"== {arm}: fit {fit}/{n}, unmapped {unmapped}", flush=True)

json.dump(res, open("/home/redzeplin/work/emotion_program/tag_calibration_ab.json", "w"), indent=1)
print("TAG_CAL_AB " + json.dumps({k: [v["fit"], v["n"], v["unmapped"]] for k, v in res.items()}), flush=True)
