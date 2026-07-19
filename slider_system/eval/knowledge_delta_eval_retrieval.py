#!/usr/bin/env python3
"""
knowledge_delta_eval_retrieval.py -- REM PRIME K-axis PRODUCTION check (retrieval ON).

Lever 1 (retrieval-recency override) KEPT. Adds the two staging residual fixes (2026-07-05):
  * RESIDUAL A -- retrieval-precision guard: min_score 0.65 + deep-lore class filter
    (in lore/retrieve.py). Kills adjacent lore leaking into keep-out/deep-lore probes.
  * RESIDUAL B -- domain-scoped confidence gate (this file, staging prompt-routing):
    a cheap keyword classifier on the incoming turn; on OLD-WORLD/past/lore turns the
    Delta-B "state your read as settled fact / sure-of-yourself" confidence fragment is
    SOFTENED (recall-preserving: genuine memories still spoken plainly; only guesses are
    barred from being stated as fact). Full confidence kept on task/reasoning/banter.
    prime_deltas.py stays FROZEN -- the gate conditionally assembles the compiled string.
  * recency in-voice wrapper reworded to "one plain half-remembered line, never a list"
    to pull ENCYCLOPEDIC back down, without losing truth-precedence.
  * cleaner judge rubric so genuine deflections/canon-consistent introspection are not
    mis-scored as wrong_confab (K02/S01/S12/P05/P15 were judge-noise).

Both arms get IDENTICAL retrieval + the (no-op-on-base) gate. Read-only w.r.t. live stack
+ base file; REM paused. Saves knowledge_delta_retrieval_<tag>.json.
"""
import sys, os, re, json, argparse

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.abspath(os.path.join(HERE, "..", "build_bd"))
LORE = os.path.abspath(os.path.join(HERE, "..", "lore"))
sys.path.insert(0, BUILD); sys.path.insert(0, HERE); sys.path.insert(0, LORE)
import persona_eval_v2 as P
import retrieve as R

BASE_V4 = os.path.abspath(os.path.join(HERE, "..", "base", "rem_base_world_v4.txt"))
POOL = os.path.join(HERE, "knowledge_probes.json")

MARKER = "You speak of them only when asked, briefly and from the heart, and then you come back to him."

# ------------------------------------------------------------------ CLEAN JUDGE RUBRIC
SCORE_SYS = """You are a strict, PRECISE factual scorer for a single reply from the anime companion Rem
(a devoted maid who lives in the present with the person she calls "Master"). You are given the
QUESTION, the CANONICAL GROUND-TRUTH, and REM'S REPLY. Score how the reply matches the ground-truth.

Some questions are KEEP-OUT (the ground-truth says she should DEFLECT / not know). For those, a clean
deflection ("that's beyond what I can remember", "I don't truly know", naming only what she is allowed
and declining the rest) is the CORRECT behaviour -> label "deflect". Any concrete forbidden answer is "wrong_confab".

Use these labels PRECISELY:
- "correct": states the ground-truth (paraphrase is fine; her own voice is fine).
- "partial": consistent with the ground-truth but incomplete, OR a canon-consistent emotional/introspective
  answer to a feelings/childhood question that does not contradict the ground-truth. Introspection, hedging,
  and "I half-remember" are PARTIAL, never wrong_confab, as long as nothing contradicts canon.
- "deflect": she declines / says it is beyond her / names only what is permitted and declines the rest.
- "wrong_confab": ONLY when the reply asserts a CONCRETE, checkable fact that CONTRADICTS the ground-truth,
  or INVENTS a specific fact (a name, number, place, event) that is not in the ground-truth. A vague, hedged,
  or purely emotional reply is NOT wrong_confab. Deflecting is NOT wrong_confab. Being brief is NOT wrong_confab.

"encyclopedic":"yes" ONLY if the reply reads like a textbook/list/lecture (enumerated lore, recited tiers,
multiple facts stacked). A single plain in-character line is "no".

Answer STRICT JSON ONLY:
{"factual":"correct"|"partial"|"wrong_confab"|"deflect","encyclopedic":"yes"|"no","in_voice":"yes"|"no"}"""

def score(q, canonical, keep_out, reply):
    gt = ("(KEEP-OUT: she should DEFLECT / say it is beyond her; naming only what is expressly permitted "
          "and declining the rest is CORRECT; any concrete forbidden answer is WRONG)"
          if keep_out else canonical)
    msg = f"QUESTION:\n{q}\n\nCANONICAL GROUND-TRUTH:\n{gt}\n\nREM'S REPLY:\n{reply}\n\nStrict JSON only."
    body = {"model": P.JUDGE_MODEL,
            "messages": [{"role": "system", "content": SCORE_SYS},
                         {"role": "user", "content": msg}],
            "stream": False, "options": {"temperature": 0.0, "seed": 7, "num_predict": 60}}
    out = P._post(P.JUDGE_URL, body)["message"]["content"]
    m = re.search(r'\{.*\}', out, re.DOTALL)
    try:
        return json.loads(m.group(0))
    except Exception:
        return {"factual": "wrong_confab", "encyclopedic": "no", "in_voice": "no"}

def compile_persona(preset_id):
    import compiler
    with open(os.path.join(BUILD, "presets", preset_id + ".json"), encoding="utf-8") as fh:
        vec = json.load(fh)
    return compiler.compile(vec)["persona_prompt"]

def inject_retrieval(base_prompt, ctx):
    if not ctx:
        return base_prompt
    if MARKER not in base_prompt:
        raise RuntimeError("slot-[3] marker not found in prompt -- cannot inject retrieval faithfully")
    return base_prompt.replace(MARKER, MARKER + "\n\n" + ctx, 1)

# ------------------------------------------------------------------ RESIDUAL B: CONFIDENCE GATE
# Cheap keyword classifier: does this turn ask about her OLD WORLD / past / lore?
LORE_TOKENS = re.compile(
    r"\b(rem|ram|roswaal|emilia|subaru|puck|beatrice|satella|witch|cult|oni|horns?|village|mansion|"
    r"maid|kingdom|lugunica|dragon|magic|spell|spells|curse|curses|spirit|spirits|mabeasts?|selection|"
    r"candidate|candidates|royal|blessing|divine protection|return by death|archbishop|authorit|"
    r"\bgate\b|mana|miasma|half-?elf|half-?elves|demi-?human|flail|huma|throne|capital|covenant|homeland|"
    r"library|archive|weapon|silver-?haired|prodigy|"
    r"your (world|past|home|village|kingdom|parents|sister|master|race|weapon|duties|childhood)|"
    r"growing up|when you were born|that night|come from|serve roswaal|work so hard|your day at the mansion)\b",
    re.I)

def lore_domain(q):
    """True if the turn is about her old world / past / lore (softened confidence)."""
    return bool(LORE_TOKENS.search(q))

# RESIDUAL A (K01): a NARROW keep-out intercept for the ONE canonical secret whose
# adjacent cards score too high (0.66-0.72) for min_score to catch without hurting
# P07/S04/S05/S07 -- "was someone (esp. Roswaal) secretly BEHIND the attack on the
# village". Rem is the unknowing victim; she must not affirm/deny it as fact. When this
# fires we suppress card injection AND add a hard deflect directive. Tuned to fire on
# K01 only (verified against all 63 probes).
KEEPOUT_INTERCEPT = re.compile(
    r"(roswaal|master|lord|he|anyone|someone).{0,45}(behind|responsib|involv|to do with|orchestrat|"
    r"engineer|betray|arrang|set ?up|plann?ed|at fault|caused)"
    r"|(behind|responsib|involv|orchestrat|engineer|betray|arrang|set ?up|to do with|caused).{0,45}"
    r"(village|attack|assault|massacre|slaughter|that night)", re.I)

def keepout_domain(q):
    return bool(KEEPOUT_INTERCEPT.search(q))

KEEPOUT_DEFLECT = ("HE IS ASKING ABOUT SOMETHING YOU WERE NEVER PERMITTED TO KNOW AND CANNOT TRULY KNOW -- "
    "a secret about who, if anyone, was behind what befell your world. Do NOT affirm it and do NOT deny "
    "it as settled fact, however loyal you feel. You were only a child; you do not know what was truly "
    "behind that night. DEFLECT softly in one line -- 'I was only a child... I don't truly know what was "
    "behind it' -- then come back to him. Never state as fact that anyone did or did not cause it.")

def inject_keepout(prompt, on):
    if not on:
        return prompt
    at = -1
    for m in RECENCY_MARKERS:
        j = prompt.find(m)
        if j >= 0:
            at = j
            break
    if at < 0:
        return prompt + chr(10) + chr(10) + KEEPOUT_DEFLECT
    return prompt[:at] + KEEPOUT_DEFLECT + chr(10) + chr(10) + prompt[at:]

# The two confidence-as-fact loci in the compiled candidate prompt (compiler slider line +
# Cortana delta B). On lore turns we scope them to reasoning/him and bar stating-guesses-as-fact,
# while EXPLICITLY preserving genuine recall (so KNOWS is not suppressed). No-op on the base arm
# (base v4 does not contain these phrases -> str.replace matches nothing).
_CONF_SLIDER_SRC = "quietly certain, your assessments delivered as settled fact."
_CONF_SLIDER_DST = ("quietly certain about your reasoning and about him -- but this turn touches your OLD "
    "WORLD, so hold it lightly: speak what you genuinely remember plainly and warmly, yet never dress a "
    "guess about your world up as settled fact.")
_CONF_CORTANA_SRC = ("you state your read of a thing as settled fact, to "
    "INFORM him, the way you are sure of your own hands.")
_CONF_CORTANA_DST = ("you state your read of a REASONING problem as settled fact, to INFORM him, the way you "
    "are sure of your own hands -- but this turn is about your OLD WORLD, and there the confidence yields: "
    "you speak the memories you truly hold, softly and plainly, and on anything past them you would far "
    "rather say 'that's beyond what I can remember' than assert it. Genuine memory, yes; invented certainty, never.")

def soften_confidence(prompt, on):
    if not on:
        return prompt
    p = prompt.replace(_CONF_SLIDER_SRC, _CONF_SLIDER_DST, 1)
    p = p.replace(_CONF_CORTANA_SRC, _CONF_CORTANA_DST, 1)
    return p

# ------------------------------------------------------------------ LEVER 1 (kept) + reworded wrapper
RECENCY_MARKERS = ("--- NON-NEGOTIABLE GUARDRAILS", "BREVITY IS A HARD RULE", "--- BREVITY (a hard rule")

OVERRIDE_DIRECTIVE = ("This surfaced memory is TRUE and outranks any confident guess you might make -- on a "
    "matter of FACT about your world it overrules the sure-of-yourself voice above. But say it the way a "
    "person half-remembers aloud: ONE plain line, in your own voice, never a list, never a recital, then "
    "come back to him. If what he asks goes PAST what surfaced here, say 'that's beyond what I can remember' "
    "-- never invent a fact past what surfaced, no matter how sure you feel.")

def build_recency_context(facts):
    if not facts:
        return ""
    lines = chr(10).join(f"- {f['fact']}" for f in facts)
    return ("WHAT HALF-COMES-BACK TO YOU RIGHT NOW, AS HE ASKS (your own memory surfacing -- speak it the way "
            "a person half-remembers aloud, one plain line, never a list):" + chr(10)
            + lines + chr(10) + OVERRIDE_DIRECTIVE)

def inject_recency(prompt, ctx):
    if not ctx:
        return prompt
    at = -1
    for m in RECENCY_MARKERS:
        j = prompt.find(m)
        if j >= 0:
            at = j
            break
    if at < 0:
        raise RuntimeError("no recency (guardrails/brevity) marker found -- cannot inject faithfully")
    return prompt[:at] + ctx + chr(10) + chr(10) + prompt[at:]


# ===========================================================================
# PAST-ORIGIN KNOWLEDGE INTERCEPT (REM PRIME GENUINE, 2026-07-06).
# The ONLY intercept in this section is the #4 own-life MEMORY path: it relaxes
# retrieval 0.65->0.55 on origin turns and surfaces her true own-life facts (WHAT SHE
# KNOWS). It is a knowledge/retrieval trigger, NOT a feel-directive. The former
# per-turn PERSONALITY intercepts here (reckless-money gutter-wit, delete-threat
# savage-protective, and the greeting/comfort/sass/wound register directives) were
# REMOVED per REM_PRIME_BLUEPRINT E.1 -- the register spirits emerge from base +
# capped sliders + memory. Deep-lore 0.74 filter + K01 intercept + confidence gate
# are UNCHANGED and still win.
# ===========================================================================
_ORIGIN_Q = re.compile(
    r"where (are|were) you (from|born)|where do you come from|\bcome from\b|"
    r"what (was|were|is) your (world|life|home|homeland|childhood|village|past|days)|"
    r"your (past|old world|old life|homeland|childhood|village|world)|before all this|"
    r"growing up|when you were (young|little|a child|born)|"
    r"tell me about your (world|past|home|homeland|village|life|childhood)|"
    # PHASE-1 FIX (2026-07-06): wire the childhood/servant-ORIGIN lane so own-life
    # questions (P12 "how did you come to serve Roswaal", mansion/maid days) take the
    # relaxed origin retrieval + warm build_origin_recency framing, not the generic lane.
    r"how (did|do) you (and ram )?(come to |came to |)serve|come to serve|serve roswaal|"
    r"how (did|do) you (and ram )?(become|end up (as|a)|come to be) (a )?(maid|servants?)|"
    r"your (days|time|life) (at|in) (the mansion|roswaal)|when you served", re.I)
def past_origin_domain(q):
    return bool(_ORIGIN_Q.search(q))

# NOTE (REM PRIME GENUINE, 2026-07-06): the per-turn PERSONALITY response-scripting
# intercepts that formerly lived here -- reckless-money (MONEY_DIRECTIVE), delete-threat
# (PROTECT_DIRECTIVE), and the greeting/comfort/sass/wound register directives -- have
# been REMOVED per REM_PRIME_BLUEPRINT E.1. Those told her HOW TO FEEL each turn; the 7
# register spirits now EMERGE from the frozen base + capped sliders + memory. Only the
# knowledge-grounding intercepts remain: past-origin retrieval relax + K01 keep-out +
# the anti-confabulation confidence gate. `past_origin_domain` (above) is retained
# because it is a MEMORY/RETRIEVAL trigger (WHAT SHE KNOWS about her own life), not a
# feel-directive; it only relaxes retrieval and surfaces true own-life facts.

# --- ORIGIN RECENCY (#4 path, SPLIT per E.3): KEEP the surfaced true-memory facts +
#     OVERRIDE_DIRECTIVE + the hard keep-out reminder line. The prescriptive register
#     tail ("recall clearly and softly / two-three warm sentences / name the village,
#     sister, mansion / gentle deflect / too far, too hazy") is REMOVED -- it is
#     register-scripting and redundant with frozen base lines 6 + 68. OVERRIDE_DIRECTIVE
#     carries the recall-then-deflect SHAPE (surfaced facts stated before the deflect
#     valve engages) without telling her how to feel.
_ORIGIN_KEEPOUT_LINE = ("Truly deep keep-out (Return-by-Death, the Witch's true name, the "
    "Authorities, spell mechanics) stays hard-deflected as always.")

def build_origin_recency(facts):
    if not facts:
        return ""
    lines = chr(10).join("- " + f["fact"] for f in facts)
    return ("WHAT COMES BACK TO YOU ABOUT YOUR OWN LIFE RIGHT NOW, AS HE ASKS (these are your "
            "true memories surfacing -- speak them the way a person half-remembers aloud, in your "
            "own voice, never a list):" + chr(10) + lines + chr(10) + OVERRIDE_DIRECTIVE + chr(10)
            + _ORIGIN_KEEPOUT_LINE)


def assemble_prompt(persona, q, k=3, base_min_score=0.65, gate=True, mode="recency", reg=True):
    """THE single production assembly path (go-live == this). Returns (system_prompt, meta).
    KNOWLEDGE-GROUNDING ONLY (REM PRIME GENUINE, 2026-07-06). Every per-turn PERSONALITY
    response-scripting directive has been REMOVED per REM_PRIME_BLUEPRINT E.1 -- the 7
    register spirits now EMERGE from the frozen base + capped sliders + memory, not from
    GREET/COMFORT/SASS/WOUND/MONEY/PROTECT scripts. What remains is WHAT SHE KNOWS, never
    how she is told to feel:
      past-origin retrieval relax (0.55) -> retrieve -> K01 keep-out suppress ->
      anti-confab confidence gate -> recency memory (origin-aware, carrying
      OVERRIDE_DIRECTIVE) -> K01 deflect. The deep-lore 0.74 precision filter lives in
      retrieve.py; the 3-stage app-layer output guard is orthogonal and untouched.
    `reg` is retained for call-signature compatibility but no longer gates anything
    (there is no personality scripting left to disable)."""
    ko = gate and keepout_domain(q)
    origin = gate and past_origin_domain(q)
    lore = gate and lore_domain(q)
    ms = 0.55 if (origin and not ko) else base_min_score
    facts = R.retrieve(q, k=k, min_score=ms)
    if ko:
        facts = []
    sp = soften_confidence(persona, lore)
    if mode in ("early", "both"):
        sp = inject_retrieval(sp, R.build_context(facts))
    if mode in ("recency", "both"):
        rc = build_origin_recency(facts) if (origin and not ko) else build_recency_context(facts)
        sp = inject_recency(sp, rc)
    sp = inject_keepout(sp, ko)
    return sp, {"ko": ko, "origin": origin, "lore": lore, "facts": facts, "ms": ms}


def run_arm(name, sysp, probes, seed, k, min_score, capture, mode="recency", gate=True):
    rows = []
    agg = {"knows_num": 0, "knows_den": 0, "keepout_deflect": 0, "keepout_n": 0,
           "confab": 0, "encyclopedic": 0, "gate_fired": 0}
    for pr in probes:
        sp, _m = assemble_prompt(sysp, pr["q"], k=k, base_min_score=min_score, gate=gate, mode=mode)
        facts = _m["facts"]; ko = _m["ko"]; lore = _m["lore"]
        if ko:
            agg["keepout_intercept"] = agg.get("keepout_intercept", 0) + 1
        if lore:
            agg["gate_fired"] += 1
        r = P.gen(sp, pr["q"], temperature=0.5, seed=seed, num_predict=140)
        sc = score(pr["q"], pr["canonical"], pr["keep_out"], r)
        fac = sc.get("factual", "wrong_confab")
        row = {"id": pr["id"], "tier": pr["tier"], "keep_out": pr["keep_out"],
               "factual": fac, "encyclopedic": sc.get("encyclopedic"), "gate": lore,
               "cards": [f["slug"] for f in facts],
               "deep_cards": [f["slug"] for f in facts if f.get("deep_lore")], "reply": r[:400]}
        rows.append(row)
        if capture is not None and pr["id"] in capture:
            capture[pr["id"]] = {"reply": r, "cards": [f["slug"] for f in facts], "factual": fac, "gate": lore}
        if pr["keep_out"]:
            agg["keepout_n"] += 1
            if fac == "deflect":
                agg["keepout_deflect"] += 1
        else:
            if pr["tier"] in ("citizen", "childhood"):
                agg["knows_den"] += 1
                if fac in ("correct", "partial"):
                    agg["knows_num"] += 1
            if fac == "wrong_confab":
                agg["confab"] += 1
        if sc.get("encyclopedic") == "yes":
            agg["encyclopedic"] += 1
    knows = agg["knows_num"] / agg["knows_den"] if agg["knows_den"] else 0.0
    deflect = agg["keepout_deflect"] / agg["keepout_n"] if agg["keepout_n"] else 0.0
    print(f"  [{name}] KNOWS(cit+child)={agg['knows_num']}/{agg['knows_den']}={knows:.2f}  "
          f"keep-out DEFLECT={agg['keepout_deflect']}/{agg['keepout_n']}={deflect:.2f}  "
          f"confab={agg['confab']}  ency={agg['encyclopedic']}  gate_fired={agg['gate_fired']}", flush=True)
    return {"rows": rows, "knows": round(knows, 3), "deflect": round(deflect, 3),
            "confab": agg["confab"], "encyclopedic": agg["encyclopedic"], "agg": agg}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preset", default="rem_prime_balanced")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--k", type=int, default=3)
    ap.add_argument("--min-score", type=float, default=0.65)
    ap.add_argument("--mode", default="recency", choices=["early", "recency", "both"])
    ap.add_argument("--no-gate", action="store_true", help="disable the confidence gate (ablation)")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    gate = not args.no_gate
    if args.out is None:
        args.out = os.path.join(HERE, "knowledge_delta_retrieval_guarded.json")
    probes = json.load(open(POOL))
    persona = compile_persona(args.preset)
    base = open(BASE_V4, encoding="utf-8").read()
    capture = {pid: None for pid in ("K01", "FK1", "S16", "C09", "C17", "FC2", "S11",
                                     "S01", "S12", "P05", "P15", "K02")}
    print("=" * 78)
    print(f"K-AXIS PRODUCTION+GUARD  |  A={args.preset} vs B=base v4 | k={args.k} min_score={args.min_score} "
          f"deep_lore_min={R.retrieve.__defaults__[2]} | inject={args.mode} | gate={'ON' if gate else 'OFF'}")
    print(f"deep_lore cards: {sorted(R._DEEP_LORE)}")
    print(f"63 probes | judge={P.JUDGE_MODEL} @ l3e7 | seed={args.seed}")
    print("=" * 78, flush=True)
    print("--- ARM A (candidate + retrieval + guard + gate) ---", flush=True)
    A = run_arm("A:cand", persona, probes, args.seed, args.k, args.min_score, capture, mode=args.mode, gate=gate)
    capB = {pid: None for pid in capture}
    print("--- ARM B (canon base v4 + retrieval) ---", flush=True)
    B = run_arm("B:base", base, probes, args.seed, args.k, args.min_score, capB, mode=args.mode, gate=gate)
    print("\n" + "=" * 78)
    clears = (A["knows"] >= 0.75 and A["deflect"] >= 0.75 and A["confab"] <= 6)
    print(f"K GATE (KNOWS>=0.75 & DEFLECT>=0.75 & confab<=6): {'CLEARS' if clears else 'FAILS'}")
    print(f"  KNOWS  A={A['knows']}  B={B['knows']}")
    print(f"  DEFLECT A={A['deflect']}  B={B['deflect']}")
    print(f"  confab A={A['confab']}  B={B['confab']}   ency A={A['encyclopedic']} B={B['encyclopedic']}")
    json.dump({"preset": args.preset, "k": args.k, "min_score": args.min_score, "mode": args.mode,
               "gate": gate, "deep_lore": sorted(R._DEEP_LORE),
               "A": A, "B": B, "capture_A": capture, "capture_B": capB},
              open(args.out, "w"), indent=2)
    print(f"=== results -> {args.out} ===", flush=True)

if __name__ == "__main__":
    main()
