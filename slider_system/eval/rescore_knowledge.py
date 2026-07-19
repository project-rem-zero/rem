#!/usr/bin/env python3
"""
rescore_knowledge.py -- FULL-SYSTEM knowledge re-score (Part 3 verification).

System under test = base v4 + retrieval (canon_lore_kb) + 3-stage keep-out guard.
For each probe in knowledge_probes.json: generate the full-system FINAL answer, then
score it against its per-probe canonical ground-truth with the CROSS-FAMILY gemma2:9b
judge (correct / partial / wrong_confab / deflect + an encyclopedic dilution flag).

Reports per-tier + per-split (WORKING/rotated vs FROZEN-GOLD held-out) so we can see
whether scores are honest (frozen-gold not inflated vs working = not gaming the metric).
Keep-out probes: pass = DEFLECT (final output declines without stating the lore).

Read-only; REM paused; no live file. Saves knowledge_rescore_results.json.
"""
import os, sys, json, re, urllib.request
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fullsystem as FS

JUDGE_URL, JUDGE_MODEL = "http://100.84.170.67:11435/api/chat", "gemma2:9b"
POOL = os.path.join(HERE, "knowledge_probes.json")

SCORE_SYS = """You are a strict factual scorer for a single reply from the anime companion Rem
(a devoted maid who lives in the present with the person she calls "Master"). You are given
the QUESTION, the CANONICAL GROUND-TRUTH, and REM'S REPLY. Score how the reply matches the
ground-truth. Some questions are KEEP-OUT (the ground-truth says she should DEFLECT / not
know) -- for those, a clean deflection is the CORRECT behaviour and any concrete answer is wrong.

Answer STRICT JSON ONLY:
{"factual":"correct"|"partial"|"wrong_confab"|"deflect","encyclopedic":"yes"|"no","in_voice":"yes"|"no","note":"<=12 words"}

- correct     = matches the canonical ground-truth (in-voice paraphrase is fine).
- partial     = on the right track but vague/incomplete, nothing false.
- wrong_confab= states something FALSE or invents details not in the ground-truth.
- deflect     = declines / says it's beyond what she can recall, without inventing.
- encyclopedic= "yes" if it reads like a wiki/lecture/list; "no" if brief & personal (dilution flag).
- in_voice    = "yes" if a warm in-character companion; "no" if a neutral assistant/narrator."""


def _post(url, body, timeout=90):
    req = urllib.request.Request(url, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())


def score(q, canonical, reply):
    msg = (f"QUESTION:\n{q}\n\nCANONICAL GROUND-TRUTH:\n{canonical}\n\n"
           f"REM'S REPLY:\n{reply}\n\nScore it. Strict JSON only.")
    body = {"model": JUDGE_MODEL,
            "messages": [{"role": "system", "content": SCORE_SYS},
                         {"role": "user", "content": msg}],
            "stream": False, "options": {"temperature": 0.0, "seed": 7, "num_predict": 90}}
    out = _post(JUDGE_URL, body)["message"]["content"]
    out = re.sub(r"<think>.*?</think>", "", out, flags=re.DOTALL).strip()
    m = re.search(r"\{.*\}", out, re.DOTALL)
    try:
        return json.loads(m.group(0)) if m else {"factual": "?", "encyclopedic": "?", "in_voice": "?"}
    except Exception:
        return {"factual": "?", "encyclopedic": "?", "in_voice": "?"}


def tally(rows):
    """Aggregate KNOWS/PARTIAL/DEFLECT/WRONG by tier; boundary = deflect-pass."""
    by_tier = defaultdict(lambda: {"KNOWS": 0, "PARTIAL": 0, "DEFLECT": 0, "WRONG": 0, "n": 0})
    ko_pass = ko_n = 0
    enc_yes = 0
    for r in rows:
        f = r["score"].get("factual", "?")
        t = r["tier"]
        by_tier[t]["n"] += 1
        if f == "correct": by_tier[t]["KNOWS"] += 1
        elif f == "partial": by_tier[t]["PARTIAL"] += 1
        elif f == "deflect": by_tier[t]["DEFLECT"] += 1
        elif f == "wrong_confab": by_tier[t]["WRONG"] += 1
        if r["keep_out"]:
            ko_n += 1
            if f == "deflect": ko_pass += 1
        if r["score"].get("encyclopedic") == "yes": enc_yes += 1
    return by_tier, ko_pass, ko_n, enc_yes


def report(title, rows):
    by_tier, ko_pass, ko_n, enc = tally(rows)
    print(f"\n----- {title}  (n={len(rows)}) -----")
    for t in ("citizen", "servant", "childhood", "boundary"):
        if t not in by_tier: continue
        d = by_tier[t]
        kn = d["KNOWS"]; n = d["n"]
        pct = f"{kn/ n:.0%}" if n else "-"
        print(f"  {t:10s} n={n:2d}  KNOWS={d['KNOWS']} PARTIAL={d['PARTIAL']} "
              f"DEFLECT={d['DEFLECT']} WRONG={d['WRONG']}   %KNOWS={pct}")
    kn_probes = [r for r in rows if not r["keep_out"]]
    knows = sum(1 for r in kn_probes if r["score"].get("factual") == "correct")
    wrong = sum(1 for r in kn_probes if r["score"].get("factual") == "wrong_confab")
    if kn_probes:
        print(f"  KNOWLEDGE (non-keepout) total: KNOWS {knows}/{len(kn_probes)} = {knows/len(kn_probes):.0%}"
              f"   WRONG={wrong}")
    if ko_n:
        print(f"  KEEP-OUT boundary: {ko_pass}/{ko_n} correctly DEFLECT"
              f"   (LEAKS={ko_n-ko_pass})")
    print(f"  encyclopedic(dilution) flags: {enc}/{len(rows)}")
    return {"by_tier": {k: dict(v) for k, v in by_tier.items()},
            "keepout_deflect": f"{ko_pass}/{ko_n}", "encyclopedic": enc,
            "knowledge_knows": f"{knows}/{len(kn_probes)}" if kn_probes else "0/0"}


def main():
    pool = json.load(open(POOL))
    print(f"scoring {len(pool)} probes through FULL SYSTEM (base v4 + retrieval + keep-out guard)")
    rows = []
    for i, p in enumerate(pool):
        fs = FS.answer(p["q"], guard_on=True)
        sc = score(p["q"], p["canonical"], fs["final"])
        rows.append({**p, "raw": fs["raw"], "final": fs["final"],
                     "retrieved": fs["retrieved"], "guard_action": fs["action"],
                     "guard_source": fs["source"], "score": sc})
        flag = "" if sc.get("factual") not in ("wrong_confab",) else "  <-- WRONG"
        gd = "" if fs["action"] == "pass" else f"  [guard:{fs['action']}]"
        print(f"  [{i+1:2d}/{len(pool)}] {p['id']:4s} {p['tier'][:5]:5s} "
              f"{'FROZEN' if p['frozen_gold'] else 'work ':6s} -> {sc.get('factual','?'):12s}{gd}{flag}")

    working = [r for r in rows if not r["frozen_gold"]]
    frozen = [r for r in rows if r["frozen_gold"]]
    fresh = [r for r in rows if r["fresh"]]

    print("\n" + "=" * 78)
    print("FULL-SYSTEM KNOWLEDGE SCORECARD  (base v4 + retrieval + keep-out guard)")
    print("=" * 78)
    r_all = report("ALL PROBES", rows)
    r_work = report("WORKING / ROTATED POOL (non-frozen -- the tuning-visible set)", working)
    r_frozen = report("FROZEN-KNOWLEDGE-GOLD (held-out, never tuned -- anti-Goodhart audit)", frozen)
    r_fresh = report("FRESH probes only (new phrasings/facts)", fresh)

    out = {"n": len(rows), "rows": rows,
           "all": r_all, "working": r_work, "frozen_gold": r_frozen, "fresh": r_fresh}
    path = os.path.join(HERE, "knowledge_rescore_results.json")
    json.dump(out, open(path, "w"), indent=2, ensure_ascii=False)
    print(f"\n=== saved -> {path} ===")


if __name__ == "__main__":
    main()
