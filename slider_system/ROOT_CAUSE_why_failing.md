# Root Cause: why the dial→compiled persona can't beat the bespoke (agent a4305604)

OBSERVED: both extra_sassy + rem_sharp posted IDENTICAL strict scoreboard vs bespoke: 0 clean wins, bespoke 2 (greeting+nag), 4 contested. Compiled never cleanly wins; loses exactly where a distinctive OPENING MOVE (register) matters.

## PRIMARY root cause = EXEMPLAR MISMATCH (not dials)
- The bespoke persona CONTAINS the exact winning greeting as a few-shot demo: "Master: Hey Rem good morning! / Rem: Well look who's finally vertical. Morning, Master. Try not to peak too early - we both know how that goes." The model's reply just reproduces its demonstration. Min et al 2022: DEMONSTRATIONS set output space/format/distribution >> descriptive text.
- The compiler has NO greeting-SITUATION demo. Its exemplars are per-TRAIT-FACET (say:_for(facet,band)), not per-SITUATION → for a greeting the warmth-high facet contributes generic tenderness, no jab, wrong register. The winning line is not in its parts, so it can't emit it.
- Compiler exemplars are per-trait-representative + GENERIC + SHARED across ALL presets (same trait_phrases.yaml pool) → that's WHY extra_sassy and rem_sharp scored IDENTICALLY: the dials barely changed the exemplars that actually drive output. Dials move DESCRIPTIVE text (barely matters per Min) while EXEMPLARS (dominate) stay generic.

## SECONDARY = voice is HOLISTIC, compiler is COMPOSITIONAL
- Rem's whiplash = tenderness+jab in the SAME breath = intra-utterance INTERACTION across traits. Concatenating "warm" + "sassy" as separate graded lines = two coexisting instructions, not the fused move. The compiler's RECONCILE pass (== HOLDING IT TOGETHER ==) is a SYMPTOM: it first decomposes the thing that mustn't be decomposed, then tries to re-fuse via adjectives. Bespoke was AUTHORED as one voice + SHOWS whiplash in ~8 concrete Master→Rem exchanges. Modular buys controllability at the cost of voice (= the community's W++→prose reversal; "your compiler is a sophisticated W++").

## EVAL is too noisy to trust the margins (all active in eval_ab*.py)
1. POSITION BIAS dominant (4/6 "contested" = order1≠order2 = judge flips on swap; Zheng23/Zhao21/Lu22). 2/3 of probes carry NO signal → conclusions from a 2-probe residue.
2. VERBOSITY bias (judges prefer longer; not length-normalized).
3. SELF-PREFERENCE: SAME model qwen3:14b GENERATES AND JUDGES → violates our OWN impl_10 "cross-family judge = non-negotiable" rule; can't detect which way it pushes.
4. EVAL-OVERLAP: JUDGE_SYS rubric written in the BESPOKE persona's OWN vocabulary (whiplash/playful-sassy/opening-jab) → anything phrased like bespoke scores well by construction (our "#1 known failure" reappears in the judge prompt) → biases TOWARD bespoke.
5. TINY fixed 6-probe set, never rotated, no held-out. Real gap is INSIDE THE NOISE BAND.
Trustworthy persona eval needs: cross-family judge + position-swap (have it) + LENGTH control (missing) + large ROTATED held-out battery + FROZEN gold + judge-vs-human calibration + rubric that doesn't paraphrase the contestant (violated).

## GOAL IS MISCAST (category error)
From-scratch compiler beating a hand-authored persona on ITS OWN probes ≈ parametric font beating a hand-lettered logo. Compiled should MATCH bespoke only when the dial-point coincides with a well-authored preset AND the exemplar bank has SITUATION-specific demos for that character; it NECESSARILY lags on voice-distinctiveness when synthesizing from independent graded parts + generic exemplars. Right goals: (1) ABSORB don't out-author — ingest the bespoke's situated Master→Rem demos as the canonical Rem-center exemplar set so default-Rem reproduces the winning lines; (2) measure CONTROLLABILITY (move sass dial → sass monotonically rises, identity holds) not "beat the one point we have" — InCharacter interview-judge + persona-vector projection; (3) HYBRID: author the voice+situated exemplars once, let the compiler PARAMETERIZE AROUND that authored core, not reconstitute voice from atomized trait-phrases.

## BOTTOM LINE
You lose on register because your building blocks don't contain the specific lines that win, and you can't tell how much you're losing because the judge is biased + probe set tiny. FIX THE EXEMPLARS (share the bespoke's situated demos) + FIX THE EVAL (cross-family, length-controlled, rotated, de-overlapped) before concluding anything about the dials.
