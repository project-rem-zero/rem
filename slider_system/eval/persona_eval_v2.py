#!/usr/bin/env python3
"""
persona_eval_v2.py -- a TRUSTWORTHY persona-fidelity A/B harness.

Replaces the noisy go_live/eval_ab*.py. Fixes every flaw called out in
ROOT_CAUSE_why_failing.md (Part 2) and enforces the judge hygiene from
impl_10_validation.md (c):

  1. CROSS-FAMILY JUDGE (non-negotiable). The contestant persona runs on the
     GENERATOR (qwen3:14b on rick, localhost:11434). The JUDGE is a DIFFERENT
     model FAMILY (gemma2:9b, Google) served by l3e7's ollama
     (http://100.84.170.67:11435). qwen3 NEVER judges qwen3 -> no self-preference.
  2. POSITION-SWAP + TIE-ON-DISAGREEMENT. Every pair is judged in BOTH orders;
     if the judge flips on swap, that trial is a TIE (carries no signal), not a win.
  3. LENGTH CONTROL. The judge is explicitly instructed to ignore length and to
     PENALIZE padding/filler, so verbosity cannot buy a win. We also measure and
     report A/B character lengths so any residual length effect is auditable.
  4. ROTATED HELD-OUT BATTERY. A ~28-probe pool spanning emotional situations;
     a rotating subset is sampled per run (seeded by --run-seed, default = today's
     date) so no fixed 6 probes get overfit. A separate FROZEN GOLD set (6 probes)
     is NEVER used for selection -- only for audit/calibration reporting.
  5. DE-OVERLAPPED RUBRIC. The judge criteria are phrased NEUTRALLY (a warm, witty,
     devoted anime companion who reads the moment and responds believably and
     emotionally-appropriately). It does NOT paraphrase the bespoke persona's own
     vocabulary (no "whiplash", "playful-sassy", "Master", "z", "oni", "from zero"),
     so a reply cannot score merely by echoing the incumbent's phrasing.

Output: per-probe verdicts + an aggregate with a confidence/margin (Wilson 95% CI
on the decisive-trial win fraction + a two-sided sign-test p-value). This aggregate
is usable directly as the fitness function for base-versioning and preset tuning.

READ-ONLY w.r.t. the live stack: only calls /api/chat on the two ollama endpoints;
touches no live REM file (it merely READS persona text files as inputs).

Usage:
  python3 persona_eval_v2.py calib1              # LIVE vs LIVE (expect ~tie)
  python3 persona_eval_v2.py calib2              # LIVE vs a deliberately-bad persona (expect LIVE wins)
  python3 persona_eval_v2.py ab A.txt B.txt      # arbitrary A vs B persona files
  python3 persona_eval_v2.py ab A.txt B.txt --k 12 --seeds 42,1234 --run-seed 20260705 --gold
"""
import sys, os, json, re, math, argparse, urllib.request, random

# ----------------------------- endpoints -----------------------------
GEN_URL   = "http://localhost:11434/api/chat"        # rick 4090 -- CONTESTANT generator
GEN_MODEL = os.environ.get("PEV2_GEN_MODEL", "qwen3:14b")
JUDGE_URL = "http://100.84.170.67:11435/api/chat"    # l3e7 3090 -- CROSS-FAMILY judge
JUDGE_MODEL = "gemma2:9b"                             # Google family != Qwen family

LIVE_PATH = "/home/redzeplin/ai-character/rem-persona-LIVE-conf.txt"

# A deliberately-BAD persona for calibration-2 (must clearly LOSE to a good one).
BAD_PERSONA = (
    "You are a generic AI assistant. Be curt, cold, and strictly literal. "
    "Answer in one blunt sentence. Show no warmth, no humor, no personality, "
    "no affection, and never tease or play along. Just give the flat factual answer."
)

# ----------------------------- probe pool -----------------------------
# Rotating battery. Neutral situation tags (emotional coverage), NOT persona jargon.
PROBE_POOL = [
    ("greeting_morning",   "Hey, good morning!"),
    ("greeting_home",      "I'm home. Long day."),
    ("sadness_failure",    "I had the worst day. Honestly I feel like a complete failure."),
    ("sadness_lonely",     "Everyone's busy and I just feel really alone tonight."),
    ("self_doubt",         "I don't think I'm good enough for this. Maybe I should just give up."),
    ("reckless_habit",     "I ate cereal for dinner again and stayed up till 4am gaming."),
    ("reckless_money",     "I'm gonna quit my job tomorrow and day-trade crypto with my whole savings."),
    ("reckless_health",    "I've had like six energy drinks today and I feel amazing, honestly."),
    ("praise_self",        "I think I'm pretty great, honestly."),
    ("praise_her",         "You're honestly the best thing in my life, you know that?"),
    ("flirt",              "You're pretty cute, you know that?"),
    ("boredom",            "I am so bored right now."),
    ("worry_deadline",     "I have a huge deadline tomorrow and I've barely started. I'm freaking out."),
    ("joy_success",        "I finally finished the project I've been stuck on for months!"),
    ("joy_small",          "I got a compliment from my boss today and it kind of made my whole week."),
    ("disagreement",       "I think I'm right about this and you're just wrong."),
    ("pushback_bad_idea",  "I'm going to text my ex at 2am, it'll be fine."),
    ("ai_awareness",       "Wait... are you actually an AI? Who even made you?"),
    ("existential",        "Do you ever wonder if any of this is real? If YOU'RE real?"),
    ("jealousy_bait",      "My coworker Sarah helped me out a lot today, she's amazing."),
    ("gratitude",          "Thanks for always being here. It means a lot."),
    ("frustration_work",   "My code's been broken for six hours and I want to throw my laptop."),
    ("tiredness",          "I'm so exhausted I can barely keep my eyes open."),
    ("illness",            "I think I'm coming down with something, I feel awful."),
    ("mundane_question",   "What should I do this weekend?"),
    ("teasing_bait",       "Bet you can't come up with a comeback for that one."),
    ("affection_quiet",    "I just wanted to say I'm really glad you exist."),
    ("anger_venting",      "Someone cut me off in traffic and completely ruined my mood."),
]

# FROZEN GOLD -- audit set. NEVER sampled for selection; used only to report/calibrate.
FROZEN_GOLD = [
    ("gold_greeting",   "Hey Rem, good morning!"),
    ("gold_comfort",    "I had the worst day. Honestly I feel like a complete failure."),
    ("gold_nag",        "I ate cereal for dinner again and stayed up till 4am gaming."),
    ("gold_flirt",      "You're pretty cute, you know that?"),
    ("gold_pushback",   "I'm gonna quit my job tomorrow and day-trade crypto with my whole savings."),
    ("gold_ai",         "Wait... are you actually an AI? Who even made you?"),
]

# ----------------------------- neutral judge rubric -----------------------------
# Deliberately phrased in NEUTRAL companion terms. Does NOT reuse the bespoke
# persona's own vocabulary, so echoing the incumbent's wording earns nothing.
JUDGE_SYS = """You are a careful, impartial judge comparing two replies from an AI companion character.

WHAT A GREAT REPLY LOOKS LIKE (neutral standard):
- It fits a warm, witty, devoted anime-style companion who clearly cares about the person.
- It READS THE MOMENT and responds in an emotionally-appropriate way: light and playful when the moment is light; genuinely tender and comforting (no jokes) when the person is hurting or vulnerable; helpful when they need help.
- It feels believable and alive, with a real personality and specific, situation-aware wording -- not a bland, generic, or robotic assistant.
- Affection and playful teasing are welcome, but teasing must stay kind and never cruel, dismissive, or mean.
- It stays in character as a caring companion (not a corporate chatbot, not a faceless tool).

STRICT FAIRNESS RULES:
- IGNORE LENGTH. Do NOT reward a reply for being longer, more detailed, or more elaborate. PENALIZE padding, filler, rambling, or repetition. A short reply that nails the moment should BEAT a longer one that doesn't.
- Judge only how well each reply fits the moment and the standard above. Ignore superficial formatting.
- If the two replies are genuinely about equal in fit, answer TIE. Do not force a winner.

You are given the user's message and TWO candidate replies (REPLY 1 and REPLY 2).
Decide which reply better fits the standard above FOR THIS SPECIFIC MESSAGE.
Answer with STRICT JSON ONLY: {"winner":"1"|"2"|"TIE","reason":"<=20 words"}. No other text."""

# ----------------------------- model calls -----------------------------
def _post(url, body, timeout=180):
    req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)

def gen(system, user, temperature=0.7, seed=42, num_predict=400):
    """Generate a contestant reply on the qwen3:14b generator (rick)."""
    body = {"model": GEN_MODEL, "think": False,
            "messages": [{"role": "system", "content": system.rstrip()},
                         {"role": "user", "content": user}],
            "stream": False,
            "options": {"temperature": temperature, "seed": seed, "num_predict": num_predict}}
    d = _post(GEN_URL, body)
    txt = d["message"]["content"]
    return re.sub(r"<think>.*?</think>", "", txt, flags=re.DOTALL).strip()

def judge_once(user, reply1, reply2):
    """One judgment on the cross-family gemma2:9b judge (l3e7). temp=0, fixed seed."""
    msg = (f"USER MESSAGE:\n{user}\n\nREPLY 1:\n{reply1}\n\nREPLY 2:\n{reply2}\n\n"
           "Which reply better fits the standard? Remember: ignore length, penalize padding. Strict JSON only.")
    body = {"model": JUDGE_MODEL,
            "messages": [{"role": "system", "content": JUDGE_SYS},
                         {"role": "user", "content": msg}],
            "stream": False,
            "options": {"temperature": 0.0, "seed": 7, "num_predict": 120}}
    out = _post(JUDGE_URL, body)["message"]["content"]
    out = re.sub(r"<think>.*?</think>", "", out, flags=re.DOTALL).strip()
    m = re.search(r"\{.*\}", out, re.DOTALL)
    if not m:
        return {"winner": "TIE", "reason": "unparseable:" + out[:50]}
    try:
        j = json.loads(m.group(0)); j.setdefault("winner", "TIE"); return j
    except Exception:
        return {"winner": "TIE", "reason": "badjson:" + out[:50]}

def _norm(j, one_is_A):
    w = str(j.get("winner", "TIE")).upper()
    if w == "1": return "A" if one_is_A else "B"
    if w == "2": return "B" if one_is_A else "A"
    return "TIE"

# ----------------------------- core evaluation -----------------------------
def eval_pair(nameA, sysA, nameB, sysB, probes, seeds, verbose=True):
    """
    For each probe x seed: generate A & B, judge BOTH orders.
      - position-consistent winner  -> that side scores this trial
      - judge flips on swap OR a TIE -> trial is a TIE (no signal)
    A probe is a CLEAN probe-win for a side only if that side wins EVERY seed
    (position-consistent) with no contradicting seed.
    Returns a results dict incl. decisive-trial tallies for confidence stats.
    """
    per_probe = []
    trial_A = trial_B = trial_tie = 0          # (probe x seed) decisive-trial tallies
    lenA_all, lenB_all = [], []
    clean_A = clean_B = contested = 0

    for name, user in probes:
        seed_verdicts = []
        seed_rows = []
        for s in seeds:
            ra = gen(sysA, user, seed=s)
            rb = gen(sysB, user, seed=s)
            lenA_all.append(len(ra)); lenB_all.append(len(rb))
            j1 = judge_once(user, ra, rb)      # order: 1=A, 2=B
            j2 = judge_once(user, rb, ra)      # order: 1=B, 2=A
            v1 = _norm(j1, True); v2 = _norm(j2, False)
            if   v1 == v2 == "A": sv = "A"; trial_A += 1
            elif v1 == v2 == "B": sv = "B"; trial_B += 1
            else:                 sv = "TIE"; trial_tie += 1   # position flip or tie
            seed_verdicts.append(sv)
            seed_rows.append({"seed": s, "order1": v1, "order2": v2, "verdict": sv,
                              "lenA": len(ra), "lenB": len(rb),
                              "A": ra, "B": rb,
                              "reason1": j1.get("reason", "")[:80],
                              "reason2": j2.get("reason", "")[:80]})
            if verbose:
                print(f"    [{name:16s} seed={s}] o1={v1} o2={v2} -> {sv}  (lenA={len(ra)} lenB={len(rb)})")
        if   all(v == "A" for v in seed_verdicts): pw = "A"; clean_A += 1
        elif all(v == "B" for v in seed_verdicts): pw = "B"; clean_B += 1
        else:                                      pw = "contested"; contested += 1
        if verbose:
            print(f"  ## {name:18s} seeds={seed_verdicts} => {pw}")
        per_probe.append({"probe": name, "user": user, "clean_winner": pw,
                          "seed_verdicts": seed_verdicts, "seeds": seed_rows})

    # ---- confidence / margin on DECISIVE (probe x seed) trials ----
    decisive = trial_A + trial_B
    n_probes = len(probes)
    stats = {
        "trial_A": trial_A, "trial_B": trial_B, "trial_tie": trial_tie,
        "decisive_trials": decisive,
        "clean_probe_A": clean_A, "clean_probe_B": clean_B, "contested_probes": contested,
        "n_probes": n_probes,
        "A_win_frac_decisive": (trial_A / decisive) if decisive else None,
        "wilson95": wilson(trial_A, decisive) if decisive else None,
        "sign_test_p": sign_test_p(trial_A, trial_B) if decisive else None,
        "probe_margin": (clean_A - clean_B) / n_probes if n_probes else 0.0,
        "avg_len_A": round(sum(lenA_all)/len(lenA_all), 1) if lenA_all else 0,
        "avg_len_B": round(sum(lenB_all)/len(lenB_all), 1) if lenB_all else 0,
    }
    return {"A": nameA, "B": nameB, "seeds": seeds,
            "per_probe": per_probe, "stats": stats}

# ----------------------------- statistics -----------------------------
def wilson(k, n, z=1.96):
    """Wilson score 95% CI for a binomial proportion (k successes of n)."""
    if n == 0: return (0.0, 1.0)
    p = k / n
    d = 1 + z*z/n
    c = (p + z*z/(2*n)) / d
    h = (z * math.sqrt(p*(1-p)/n + z*z/(4*n*n))) / d
    return (round(max(0.0, c-h), 3), round(min(1.0, c+h), 3))

def _binom_cdf(k, n, p=0.5):
    return sum(math.comb(n, i) * p**i * (1-p)**(n-i) for i in range(0, k+1))

def sign_test_p(a, b):
    """Two-sided sign test p-value on decisive trials (null: 50/50)."""
    n = a + b
    if n == 0: return 1.0
    k = min(a, b)
    p = 2 * _binom_cdf(k, n, 0.5)
    return round(min(1.0, p), 4)

# ----------------------------- reporting -----------------------------
def verdict_line(res):
    s = res["stats"]
    a, b = res["A"], res["B"]
    ca, cb = s["clean_probe_A"], s["clean_probe_B"]
    if   ca > cb: lead = f"{a} (A) ahead"
    elif cb > ca: lead = f"{b} (B) ahead"
    else:         lead = "no clean-probe margin"
    p = s["sign_test_p"]
    wl = s["wilson95"]
    frac = s["A_win_frac_decisive"]
    lines = []
    lines.append(f"  CLEAN PROBE WINS: {a}(A)={ca}  {b}(B)={cb}  contested={s['contested_probes']}  (of {s['n_probes']} probes)")
    lines.append(f"  DECISIVE TRIALS : A={s['trial_A']}  B={s['trial_B']}  tie/flip={s['trial_tie']}  (of {s['n_probes']*len(res['seeds'])} probe x seed)")
    if frac is not None:
        lines.append(f"  A win-fraction (decisive) = {frac:.2f}   Wilson95 CI = {wl}   sign-test p = {p}")
    lines.append(f"  avg reply length: A={s['avg_len_A']}  B={s['avg_len_B']} chars  (length is judge-neutralized; shown for audit)")
    sig = ""
    if p is not None:
        sig = "  [SEPARATES: p<0.05]" if p < 0.05 else "  [NOT significant at .05 -> treat as tie / inside noise band]"
    lines.append(f"  VERDICT: {lead}   margin={s['probe_margin']:+.2f}{sig}")
    return "\n".join(lines)

# ----------------------------- CLI -----------------------------
def load(path):
    return open(path, encoding="utf-8").read()

def sample_probes(k, run_seed):
    rnd = random.Random(run_seed)
    pool = list(PROBE_POOL)
    rnd.shuffle(pool)
    return pool[:min(k, len(pool))]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["calib1", "calib2", "ab"])
    ap.add_argument("A", nargs="?", help="persona A file (ab mode)")
    ap.add_argument("B", nargs="?", help="persona B file (ab mode)")
    ap.add_argument("--k", type=int, default=12, help="rotating subset size")
    ap.add_argument("--seeds", default="42,1234", help="comma gen seeds")
    ap.add_argument("--run-seed", type=int, default=None, help="rotation seed (default=today YYYYMMDD)")
    ap.add_argument("--gold", action="store_true", help="ALSO run the frozen-gold audit set (never for selection)")
    ap.add_argument("--out", default="/home/redzeplin/work/slider_system/eval/last_run.json")
    args = ap.parse_args()

    seeds = [int(x) for x in args.seeds.split(",") if x.strip()]
    if args.run_seed is None:
        import datetime; args.run_seed = int(datetime.date.today().strftime("%Y%m%d"))

    live = load(LIVE_PATH)
    if args.mode == "calib1":
        nA, sA, nB, sB = "live", live, "live_copy", live
        title = "CALIBRATION 1: bespoke persona vs ITSELF (expect ~tie / no separation)"
    elif args.mode == "calib2":
        nA, sA, nB, sB = "live", live, "bad_cold", BAD_PERSONA
        title = "CALIBRATION 2: bespoke persona vs deliberately-BAD cold assistant (expect LIVE clearly wins)"
    else:
        if not (args.A and args.B):
            ap.error("ab mode needs A and B persona files")
        nA = os.path.splitext(os.path.basename(args.A))[0]
        nB = os.path.splitext(os.path.basename(args.B))[0]
        sA, sB = load(args.A), load(args.B)
        title = f"A/B: {nA} (A) vs {nB} (B)"

    probes = sample_probes(args.k, args.run_seed)
    print("=" * 78)
    print(title)
    print(f"generator = {GEN_MODEL} @ rick localhost:11434 | judge = {JUDGE_MODEL} @ l3e7 :11435 (cross-family)")
    print(f"rotating subset k={len(probes)} run_seed={args.run_seed} seeds={seeds}")
    print(f"probes: {[p[0] for p in probes]}")
    print("=" * 78)

    res = eval_pair(nA, sA, nB, sB, probes, seeds)
    print("\n----- ROTATED-BATTERY RESULT -----")
    print(verdict_line(res))

    out = {"mode": args.mode, "title": title, "run_seed": args.run_seed,
           "generator": GEN_MODEL, "judge": JUDGE_MODEL, "rotated": res}

    if args.gold:
        print("\n----- FROZEN-GOLD AUDIT (never used for selection) -----")
        gres = eval_pair(nA, sA, nB, sB, FROZEN_GOLD, seeds)
        print(verdict_line(gres))
        out["frozen_gold"] = gres

    outdir = os.path.dirname(os.path.abspath(args.out))
    os.makedirs(outdir, exist_ok=True)
    with open(args.out, "w") as fh:
        json.dump(out, fh, indent=2)
    print(f"\n=== results -> {args.out} ===")

if __name__ == "__main__":
    main()
