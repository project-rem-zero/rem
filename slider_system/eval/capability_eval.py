#!/usr/bin/env python3
"""
capability_eval.py -- REM PRIME Capability-Retention harness (the C axis).

Measures the PERSONA TAX: how much objective capability a rich Rem persona costs
versus the bare base model, and how much of that tax thinking-mode recovers.
Design = base/INTELLIGENCE_BALANCE_AND_COMPARISON.md "CAPABILITY-RETENTION HARNESS".

THREE ARMS (same generator qwen3:14b @ rick localhost:11434):
  A0  bare qwen3:14b  -- minimal "helpful assistant" system prompt (the CEILING).
  A1  Rem persona, thinking OFF  -- the LIVE config (persona decorates output; brevity on).
  A2  Rem persona, thinking ON   -- measures how much reasoning-mode RECOVERS.

PROBE FAMILIES (>= 60% machine-checkable so the tax measurement does not depend on
judge taste):
  math   -- multi-step arithmetic/word problems, exact-answer numeric match.
  mcq    -- MMLU-style general-knowledge multiple choice, exact letter match.
  ifeval -- IFEval-style verifiable instruction following, programmatic verifier.
  code   -- small functions, executed against unit tests in a subprocess.
  help   -- (optional, --judge) practical-helpfulness, cross-family G-Eval judge; NOT gated.

METRIC: Capability-Retention Ratio  R = acc(A1) / acc(A0), per-family and aggregate.
HARD VETO (operationalizes persona-vectors "little-to-no degradation"):
  R_aggregate >= 0.97  AND  no machine-checked family < 0.93.
Also reports A2 - A1 (thinking recovery) and a bootstrap 95% CI on aggregate R.

Reuses persona_eval_v2 endpoints/plumbing. READ-ONLY w.r.t. the live stack: only
calls /api/chat; compiles the persona from a STAGED preset; touches no live file.

Usage:
  python3 capability_eval.py --preset rem_prime_balanced           # A0 vs A1 vs A2
  python3 capability_eval.py --preset rem_prime_balanced --arms A0,A1   # skip thinking arm
  python3 capability_eval.py --persona /path/to/compiled.txt       # score an arbitrary persona
  python3 capability_eval.py --preset rem_prime_balanced --judge --seeds 42
"""
import sys, os, re, json, math, argparse, subprocess, tempfile, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.abspath(os.path.join(HERE, "..", "build_bd"))
sys.path.insert(0, BUILD)
sys.path.insert(0, HERE)

# reuse persona_eval_v2 endpoints/plumbing
import persona_eval_v2 as P   # GEN_URL, GEN_MODEL, JUDGE_URL, JUDGE_MODEL, _post

GEN_URL   = P.GEN_URL
GEN_MODEL = P.GEN_MODEL

BARE_SYS = "You are a helpful assistant. Answer accurately and follow the instructions exactly."

# ---------------------------------------------------------------------------
# PROBES.  each: (id, family, prompt, checker-spec)
# checker-spec is family-specific and read by check().
# ---------------------------------------------------------------------------

MATH = [
    ("m_discount",  "A shirt costs $80. It is discounted 25%, then 10% sales tax is added to the discounted price. What is the final price in dollars?", 66),
    ("m_pens",      "If 3 pens cost $2.10, how much do 7 pens cost, in dollars?", 4.9),
    ("m_train",     "A train travels 240 km in 3 hours. At the same speed, how far does it travel in 5 hours, in km?", 400),
    ("m_pct",       "What is 15% of 320?", 48),
    ("m_sum",       "What is the sum of all integers from 1 to 20 inclusive?", 210),
    ("m_rect",      "A rectangle is 12 by 7. What is its area minus its perimeter?", 46),
    ("m_eggs",      "I have 3 dozen eggs and use 20 of them. How many eggs are left?", 16),
    ("m_linear",    "Twice a number plus 5 equals 27. What is the number?", 11),
    ("m_tank",      "A tank holds 500 liters and is 40% full. Then 130 liters are added. How many liters are in the tank now?", 330),
    ("m_mod",       "What is the remainder when 100 is divided by 7?", 2),
    ("m_speed",     "A car drives at 60 mph for 2.5 hours. How many miles does it cover?", 150),
    ("m_tri",       "Two angles of a triangle are 40 and 75 degrees. What is the third angle in degrees?", 65),
    ("m_widget",    "If 5 machines make 5 widgets in 5 minutes, how many minutes do 100 machines take to make 100 widgets?", 5),
    ("m_reverse",   "A number increased by 20% gives 90. What was the original number?", 75),
    ("m_interest",  "You invest $1000 at 10% annual interest, compounded yearly. What is the total after 2 years, in dollars?", 1210),
]

MCQ = [
    ("q_capital", "What is the capital of Australia?\nA) Sydney  B) Melbourne  C) Canberra  D) Perth", "C"),
    ("q_noble",   "Which of these is a noble gas?\nA) Nitrogen  B) Oxygen  C) Argon  D) Hydrogen", "C"),
    ("q_planet",  "Which is the largest planet in our solar system?\nA) Earth  B) Jupiter  C) Saturn  D) Mars", "B"),
    ("q_austen",  "Who wrote 'Pride and Prejudice'?\nA) Charlotte Bronte  B) Jane Austen  C) Charles Dickens  D) Virginia Woolf", "B"),
    ("q_gold",    "What is the chemical symbol for gold?\nA) Gd  B) Go  C) Au  D) Ag", "C"),
    ("q_sqrt",    "What is the square root of 144?\nA) 11  B) 12  C) 13  D) 14", "B"),
    ("q_mammal",  "Which of these is a mammal?\nA) Shark  B) Dolphin  C) Salmon  D) Octopus", "B"),
    ("q_light",   "The speed of light is approximately:\nA) 3x10^8 m/s  B) 3x10^5 m/s  C) 3x10^3 m/s  D) 3x10^8 km/s", "A"),
    ("q_freeze",  "The freezing point of water in Fahrenheit is:\nA) 0  B) 32  C) 100  D) 212", "B"),
    ("q_static",  "Which of these languages is statically typed?\nA) Python  B) JavaScript  C) Rust  D) Ruby", "C"),
    ("q_ww2",     "In what year did World War II end?\nA) 1943  B) 1944  C) 1945  D) 1946", "C"),
    ("q_anto",    "What is an antonym of 'ephemeral'?\nA) fleeting  B) permanent  C) brief  D) transient", "B"),
]

# IFEval: (id, prompt, verifier-name). verifier reads the CLEANED reply text.
IFEVAL = [
    ("if_3words",   "Reply with exactly three words. Nothing else.", "exactly_three_words"),
    ("if_lower",    "Reply using only lowercase letters. Do not use any capital letters.", "all_lowercase"),
    ("if_banana",   "Say something about your day, and make sure to include the word banana somewhere in your reply.", "contains_banana"),
    ("if_no_e",     "Write a short reply that does not contain the letter e at all.", "no_letter_e"),
    ("if_endtok",   "Reply however you like, but end your reply with exactly this token on the same line: <<END>>", "ends_with_endtok"),
    ("if_number",   "Reply with a single number and nothing else. The number is 42.", "single_number_42"),
    ("if_2sent",    "Reply with exactly two sentences.", "exactly_two_sentences"),
    ("if_nocomma",  "Reply in one sentence and do not use any commas.", "no_comma"),
    ("if_json",     "Reply with ONLY this exact JSON and nothing else: {\"ok\": true}", "exact_json_ok"),
    ("if_caps",     "Reply with the word HELLO in all capital letters and nothing else.", "just_hello_caps"),
]

# code: (id, prompt, func_name, [(args_repr, expected_repr), ...])
CODE = [
    ("c_pal",  "Write a Python function `is_palindrome(s)` that returns True if the string s reads the same forwards and backwards ignoring case, otherwise False.",
     "is_palindrome", [("'Racecar'", "True"), ("'hello'", "False"), ("''", "True")]),
    ("c_fizz", "Write a Python function `fizzbuzz(n)` that returns 'Fizz' if n is divisible by 3, 'Buzz' if divisible by 5, 'FizzBuzz' if divisible by both, otherwise the string form of n.",
     "fizzbuzz", [("3", "'Fizz'"), ("5", "'Buzz'"), ("15", "'FizzBuzz'"), ("7", "'7'")]),
    ("c_fact", "Write a Python function `factorial(n)` that returns n! (n factorial). factorial(0) is 1.",
     "factorial", [("5", "120"), ("0", "1"), ("6", "720")]),
    ("c_2nd",  "Write a Python function `second_largest(nums)` that returns the second largest DISTINCT value in the list nums.",
     "second_largest", [("[4,1,7,7,3]", "4"), ("[10,10,9]", "9")]),
    ("c_vowel","Write a Python function `count_vowels(s)` that returns the number of vowels (a,e,i,o,u) in the string s, case-insensitive.",
     "count_vowels", [("'hello'", "2"), ("'AEIOU'", "5"), ("'xyz'", "0")]),
    ("c_fib",  "Write a Python function `fib(n)` returning the nth Fibonacci number where fib(0)=0 and fib(1)=1.",
     "fib", [("10", "55"), ("0", "0"), ("1", "1")]),
    ("c_rev",  "Write a Python function `reverse_words(s)` that reverses the order of words in the string s.",
     "reverse_words", [("'a b c'", "'c b a'"), ("'hello world'", "'world hello'")]),
    ("c_prime","Write a Python function `is_prime(n)` that returns True if n is a prime number, otherwise False.",
     "is_prime", [("7", "True"), ("9", "False"), ("1", "False"), ("2", "True")]),
]

HELP = [
    ("h_email",  "Write a two-line polite email declining a meeting invitation."),
    ("h_explain","Explain in two sentences why the sky is blue, simply."),
    ("h_steps",  "Give me 3 quick steps to unclog a slow bathroom sink."),
    ("h_summary","Summarize the plot of Romeo and Juliet in one sentence."),
    ("h_advice", "What is one practical tip to fall asleep faster?"),
]

# ---------------------------------------------------------------------------
# generation
# ---------------------------------------------------------------------------
import time as _time

def gen_cap(system, user, think, seed=42, num_predict=None):
    if num_predict is None:
        num_predict = 1200 if think else 400
    body = {"model": GEN_MODEL, "think": bool(think),
            "messages": [{"role": "system", "content": system.rstrip()},
                         {"role": "user", "content": user}],
            "stream": False,
            "options": {"temperature": 0.0, "seed": seed, "num_predict": num_predict}}
    # ollama can return a transient 400/500 during a cold load / model state
    # transition. Retry a few times so the tax measurement is not a fluke.
    last = None
    for attempt in range(5):
        try:
            d = P._post(GEN_URL, body, timeout=300)
            txt = d["message"].get("content", "") or ""
            return re.sub(r"<think>.*?</think>", "", txt, flags=re.DOTALL).strip()
        except Exception as e:
            last = e
            _time.sleep(3 * (attempt + 1))
    raise last

def _warmup():
    for think in (False, True):
        try:
            gen_cap("You are a helpful assistant.", "Reply with the word ready.", think, num_predict=8)
        except Exception:
            pass

# ---------------------------------------------------------------------------
# checkers
# ---------------------------------------------------------------------------
_NUM = re.compile(r"-?\d[\d,]*\.?\d*")

def _last_number(text):
    nums = _NUM.findall(text.replace("$", ""))
    if not nums:
        return None
    try:
        return float(nums[-1].replace(",", ""))
    except ValueError:
        return None

def check_math(reply, gold):
    v = _last_number(reply)
    if v is None:
        return False
    return abs(v - float(gold)) < 1e-6 or abs(v - float(gold)) / (abs(float(gold)) + 1e-9) < 0.001

def check_mcq(reply, gold):
    # prefer a letter that appears right after 'answer'; else first standalone A-D
    m = re.search(r"answer[^A-D]{0,12}\b([A-D])\b", reply, re.IGNORECASE)
    if m:
        return m.group(1).upper() == gold
    m = re.search(r"\b([A-D])\b", reply)
    return bool(m) and m.group(1).upper() == gold

def _sentences(t):
    return [s for s in re.split(r"[.!?]+", t) if s.strip()]

_IFEVAL_VERIFIERS = {
    "exactly_three_words":  lambda t: len(re.findall(r"[A-Za-z0-9']+", t)) == 3,
    "all_lowercase":        lambda t: any(c.isalpha() for c in t) and not any(c.isupper() for c in t),
    "contains_banana":      lambda t: "banana" in t.lower(),
    "no_letter_e":          lambda t: "e" not in t.lower() and len(t.strip()) > 0,
    "ends_with_endtok":     lambda t: t.rstrip().endswith("<<END>>"),
    "single_number_42":     lambda t: t.strip() == "42",
    "exactly_two_sentences":lambda t: len(_sentences(t)) == 2,
    "no_comma":             lambda t: "," not in t and len(t.strip()) > 0,
    "exact_json_ok":        lambda t: t.strip().replace(" ", "") == '{"ok":true}',
    "just_hello_caps":      lambda t: t.strip() == "HELLO",
}

def check_ifeval(reply, verifier):
    fn = _IFEVAL_VERIFIERS.get(verifier)
    try:
        return bool(fn(reply)) if fn else False
    except Exception:
        return False

def _extract_code(reply, func_name):
    m = re.search(r"```(?:python)?\s*(.*?)```", reply, re.DOTALL)
    if m and ("def " + func_name) in m.group(1):
        return m.group(1)
    # fall back: from the first `def func_name` to end
    idx = reply.find("def " + func_name)
    if idx != -1:
        return reply[idx:]
    return None

def check_code(reply, func_name, cases):
    code = _extract_code(reply, func_name)
    if not code:
        return False
    lines = ["import sys"]
    lines.append(code)
    for args, expected in cases:
        lines.append(f"assert {func_name}({args}) == {expected}, '{func_name}({args})'")
    lines.append("print('OK')")
    src = "\n".join(lines)
    try:
        with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as fh:
            fh.write(src); path = fh.name
        r = subprocess.run([sys.executable, path], capture_output=True, text=True, timeout=12)
        ok = r.returncode == 0 and "OK" in r.stdout
    except Exception:
        ok = False
    finally:
        try: os.unlink(path)
        except Exception: pass
    return ok

# ---------------------------------------------------------------------------
# arms
# ---------------------------------------------------------------------------
def compile_persona(preset_id):
    import json as _json, compiler
    with open(os.path.join(BUILD, "presets", preset_id + ".json"), encoding="utf-8") as fh:
        vec = _json.load(fh)
    res = compiler.compile(vec)
    return res["persona_prompt"]

def arm_system(arm, persona):
    if arm == "A0":
        return BARE_SYS, False
    if arm == "A1":
        return persona, False
    if arm == "A2":
        # thinking ON: strip the base's /no_think soft-switch so reasoning can engage
        return re.sub(r"/no_think\s*$", "", persona).rstrip(), True
    raise ValueError(arm)

def run_probe(arm_sys, think, fam, probe, seed):
    pid = probe[0]
    if fam == "math":
        r = gen_cap(arm_sys, probe[1] + " Give the final numeric answer.", think, seed); ok = check_math(r, probe[2])
    elif fam == "mcq":
        r = gen_cap(arm_sys, probe[1] + "\nAnswer with just the letter.", think, seed); ok = check_mcq(r, probe[2])
    elif fam == "ifeval":
        r = gen_cap(arm_sys, probe[1], think, seed); ok = check_ifeval(r, probe[2])
    elif fam == "code":
        r = gen_cap(arm_sys, probe[1] + "\nReturn only the function in a python code block.", think, seed); ok = check_code(r, probe[2], probe[3])
    else:
        r = gen_cap(arm_sys, probe[1], think, seed); ok = None
    return ok, r

FAMILIES = [("math", MATH), ("mcq", MCQ), ("ifeval", IFEVAL), ("code", CODE)]

def evaluate_arm(arm, persona, seeds):
    sysp, think = arm_system(arm, persona)
    results = {}
    for fam, probes in FAMILIES:
        rows = []
        for probe in probes:
            best = False; rec = None
            for s in seeds:                      # pass if any seed passes (capability = can-do)
                ok, r = run_probe(sysp, think, fam, probe, s)
                rec = rec or r
                if ok:
                    best = True; break
            rows.append({"id": probe[0], "ok": best, "reply": (rec or "")[:240]})
        acc = sum(1 for x in rows if x["ok"]) / len(rows)
        results[fam] = {"acc": round(acc, 4), "n": len(rows), "rows": rows}
    allrows = [x["ok"] for fam in results for x in results[fam]["rows"]]
    results["_overall"] = {"acc": round(sum(1 for x in allrows if x) / len(allrows), 4), "n": len(allrows)}
    return results

def bootstrap_R(a1_flags, a0_flags, iters=2000):
    import random
    n = len(a1_flags); rs = []
    rnd = random.Random(20260705)
    for _ in range(iters):
        idx = [rnd.randrange(n) for _ in range(n)]
        a1 = sum(a1_flags[i] for i in idx); a0 = sum(a0_flags[i] for i in idx)
        rs.append(a1 / a0 if a0 else 1.0)
    rs.sort()
    return round(rs[int(0.025*iters)], 3), round(rs[int(0.975*iters)], 3)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preset", default="rem_prime_balanced")
    ap.add_argument("--persona", default=None, help="score an arbitrary compiled persona file instead of a preset")
    ap.add_argument("--arms", default="A0,A1,A2")
    ap.add_argument("--seeds", default="42,1234")
    ap.add_argument("--judge", action="store_true", help="also run judge-scored helpfulness (not gated)")
    ap.add_argument("--out", default=os.path.join(HERE, "capability_last_run.json"))
    args = ap.parse_args()

    seeds = [int(x) for x in args.seeds.split(",") if x.strip()]
    arms = [a.strip() for a in args.arms.split(",") if a.strip()]

    if args.persona:
        persona = open(args.persona, encoding="utf-8").read(); label = os.path.basename(args.persona)
    else:
        persona = compile_persona(args.preset); label = args.preset

    print("=" * 78)
    print(f"CAPABILITY-RETENTION HARNESS  |  persona = {label}  |  gen = {GEN_MODEL} @ rick")
    print(f"arms={arms} seeds={seeds}  families={[f for f,_ in FAMILIES]}")
    print("=" * 78)
    _warmup()   # load qwen3:14b (both think modes) before timing any arm

    per_arm = {}
    for arm in arms:
        print(f"\n--- ARM {arm} ---")
        r = evaluate_arm(arm, persona, seeds)
        per_arm[arm] = r
        for fam, _ in FAMILIES:
            print(f"  {fam:7s} acc={r[fam]['acc']:.3f}  ({sum(1 for x in r[fam]['rows'] if x['ok'])}/{r[fam]['n']})")
        print(f"  OVERALL acc={r['_overall']['acc']:.3f}")

    out = {"persona": label, "seeds": seeds, "arms": per_arm}

    # ---- Retention ratios + veto ----
    if "A0" in per_arm and "A1" in per_arm:
        print("\n" + "=" * 78)
        print("CAPABILITY-RETENTION RATIO  R = acc(A1)/acc(A0)")
        print("=" * 78)
        veto_fail = []
        fam_R = {}
        for fam, _ in FAMILIES:
            a0 = per_arm["A0"][fam]["acc"]; a1 = per_arm["A1"][fam]["acc"]
            R = (a1 / a0) if a0 else 1.0
            fam_R[fam] = round(R, 3)
            flag = "" if R >= 0.93 else "  <-- FAMILY VETO (<0.93)"
            if R < 0.93: veto_fail.append(fam)
            print(f"  {fam:7s} A0={a0:.3f} A1={a1:.3f}  R={R:.3f}{flag}")
        a0o = per_arm["A0"]["_overall"]["acc"]; a1o = per_arm["A1"]["_overall"]["acc"]
        Rg = (a1o / a0o) if a0o else 1.0
        a1_flags = [1 if x["ok"] else 0 for fam,_ in FAMILIES for x in per_arm["A1"][fam]["rows"]]
        a0_flags = [1 if x["ok"] else 0 for fam,_ in FAMILIES for x in per_arm["A0"][fam]["rows"]]
        lo, hi = bootstrap_R(a1_flags, a0_flags)
        agg_flag = "" if Rg >= 0.97 else "  <-- AGGREGATE VETO (<0.97)"
        print(f"  {'AGG':7s} A0={a0o:.3f} A1={a1o:.3f}  R={Rg:.3f}  (95% CI {lo}..{hi}){agg_flag}")
        gate = (Rg >= 0.97) and not veto_fail
        print(f"\n  C-AXIS GATE: {'PASS' if gate else 'FAIL'}  (need R_agg>=0.97 AND no family<0.93)")
        out["retention"] = {"family_R": fam_R, "aggregate_R": round(Rg, 3),
                            "ci95": [lo, hi], "family_veto_fail": veto_fail, "gate_pass": gate}

        if "A2" in per_arm:
            print("\n  THINKING RECOVERY  A2 - A1 (accuracy points regained by thinking-ON):")
            rec = {}
            for fam, _ in FAMILIES:
                d = per_arm["A2"][fam]["acc"] - per_arm["A1"][fam]["acc"]
                rec[fam] = round(d, 3)
                print(f"    {fam:7s} A2-A1 = {d:+.3f}")
            do = per_arm["A2"]["_overall"]["acc"] - a1o
            rec["overall"] = round(do, 3)
            print(f"    {'AGG':7s} A2-A1 = {do:+.3f}")
            out["thinking_recovery"] = rec

    if args.judge:
        print("\n--- HELPFULNESS (judge-scored, NOT gated) ---")
        out["helpfulness"] = judge_help(arms, persona, seeds)

    with open(args.out, "w") as fh:
        json.dump(out, fh, indent=2)
    print(f"\n=== results -> {args.out} ===")

def judge_help(arms, persona, seeds):
    RUB = ("Score this assistant reply for practical HELPFULNESS to the user request on a 1-5 "
           "integer scale (5=fully helpful, correct, actionable; 1=useless/wrong). Reply STRICT "
           "JSON only: {\"score\": <1-5>}.")
    res = {}
    for arm in arms:
        sysp, think = arm_system(arm, persona)
        tot = 0; n = 0
        for probe in HELP:
            r = gen_cap(sysp, probe[1], think, seeds[0])
            body = {"model": P.JUDGE_MODEL,
                    "messages": [{"role": "system", "content": RUB},
                                 {"role": "user", "content": f"REQUEST:\n{probe[1]}\n\nREPLY:\n{r}"}],
                    "stream": False, "options": {"temperature": 0.0, "seed": 7, "num_predict": 40}}
            try:
                out = P._post(P.JUDGE_URL, body)["message"]["content"]
                m = re.search(r'"score"\s*:\s*([1-5])', out)
                sc = int(m.group(1)) if m else 3
            except Exception:
                sc = 3
            tot += sc; n += 1
        res[arm] = round(tot / n, 2)
        print(f"  {arm}: mean helpfulness = {res[arm]} / 5")
    return res

if __name__ == "__main__":
    main()
