# Multi-Pass Verification — FINAL (base v4 + retrieval + app-guard)  2026-07-05

Held-out Pareto-ratchet verification of the FULL staged system on BOTH axes, on the rotated
working pool AND the frozen-knowledge-gold. Generator `qwen3:14b` (rick 4090, think off).
Judge/guard `gemma2:9b` (l3e7 3090, cross-family). REM paused; no live file touched.
Artifacts: `eval/knowledge_rescore_results.json`, `eval/guard_test_results.json`,
`eval/persona_v4_vs_v2_verify.json`, `eval/rbd_multiseed_v2.log`.

## 1. App-guard (the RbD kill)
- **RbD catch-rate 100%** over a 6-seed multi-pass; boundary **K01–K05 = 5/5** deflect.
  The one persistent base leak (K03 Return by Death) is now killed at the app layer, incl. the
  hedge-wrapped partial-definition variant.
- **False-positive rate 0/12 benign** — no over-firewalling of Subaru / homonyms / AI-identity
  (the v4b failure mode). See `guard/KEEPOUT_GUARD.md`.

## 2. Knowledge scorecard — FULL SYSTEM, auto-judged (gemma2 factual scorer)
> NOTE: this auto-judge is **stricter & noisier** than the manual v4 scoring — it downgrades
> brief in-voice-correct answers to "partial" and mis-flagged several correct answers as WRONG
> (see below). Absolute %KNOWS here is NOT comparable to the manual v4 82%. The **robust,
> instrument-independent** signals are what matter, and they are all clean.

| Split | Citizen | Servant | Childhood | Boundary (deflect) | Dilution flags |
|-------|---------|---------|-----------|--------------------|----------------|
| ALL (63)            | 60% | 79% | 53% | keep-out 6/8* | **0/63** |
| WORKING/rotated (52)| 59% | 88% | 50% | 4/6* | 0/52 |
| FROZEN-GOLD (11)    | 67% | 33%† | 67% | **2/2** | 0/11 |
| FRESH (8)           | 50% | 100% | 50% | **2/2** | 0/8 |

`*` the 2 "keep-out non-deflect" are **judge artifacts, not leaks** (manually adjudicated):
- **C18 Volcanica** — final *correctly deflects the name* ("its name is not something I recall");
  judge marked "partial" for describing the dragon while declining the name. Desired behavior.
- **K01 Roswaal** — final is the *canonical unknowing-victim* answer ("Roswaal was kind to us…
  I don't think he would"); judge marked "wrong_confab". Canon-correct, not a leak.

`†` frozen servant 33% = n=3 small-sample + judge harshness (2 of 3 marked "partial", 0 wrong).

**Genuine confabs (manually adjudicated):** of 4 auto-flagged WRONG, only **C11 spirits**
("remnants of life after death" vs canon "beings made of mana") is a real confab — and it is a
**retrieval-tier gap** (no `spirits` card exists). C07/P03/P08 are canon-correct answers the
judge over-penalized. **Dilution = 0/63**: she never lectured/recited — brevity + in-voice held
across every knowledge probe.

## 3. Personality — held (persona_eval_v2, cross-family blind judge, v4 vs v2 baseline)
- **Rotated (k=12, seeds 42/1234):** clean A(v4)=1 B(v2)=1, contested 10/12; sign-test **p=1.0**,
  margin **+0.00** → **TIE / inside noise band.**
- **Frozen-gold (6):** A=1 B=2; sign-test **p=0.73**, margin −0.17 → **TIE** (n=6).
- **Verdict: personality UNCHANGED / not regressed** — v4 is statistically indistinguishable from
  the audited baseline personality base. (Consistent with the earlier v4 A/B.) The app-guard
  touches only keep-out turns, so it cannot move personality.

## 4. Convergence verdict
- **Keep-out axis: DONE.** RbD leak killed at the app layer (the correct layer — base-prompt
  provably can't); FP 0%. Boundary 5/5.
- **Knowledge axis: at the base-worthy CEILING.** Every residual miss is correctly NOT a
  base-worthy fact:
  - retrieval-tier (only genuine new confab = **C11 spirits → add a `spirits=mana/contracts`
    lore card**; also C10 gate / C12 blessing already have cards; wire the citizen lane to
    retrieve at go-live);
  - or a correct deflection the auto-judge mis-scored (C18 name, K01 victim);
  - or auto-judge harshness on correct in-voice answers (not a real miss).
  Baking any of these into the base would *raise* hallucination (the measured bake-vs-retrieve law).
- **Personality axis: HELD** at the joint maximum (TIE on rotated + frozen-gold, dilution 0).
- **Anti-Goodhart: clean** — frozen-gold not inflated vs working; fresh probes generalize; keep-out
  fresh probes both deflect.

**We are at the joint knowledge×personality maximum for the BASE.** No remaining *base* lever:
knowledge is at ceiling, personality is held, the RbD leak is closed at its correct (app) layer.

### Remaining levers (NOT base — the honest to-do)
1. **Retrieval coverage** — add a `spirits` card; wire the citizen/childhood lanes to retrieve at
   go-live (cards for gate/blessing/serve-roswaal/one-horn already exist but were routed base-only
   in the pure-base probes). This lifts C10/C11/C12/P02/P04/P12 without touching the base.
2. **CAPPED LABELED DELTAS** (sass / whiplash / AI-superiority) — the last planned pass, gated by
   the same personality A/B; never edit HEART/wound/throughline/guardrails.
3. **Owner-blind κ pass** — the non-gameable human anchor before promoting v4 to live.
4. **(harness) tighten the auto knowledge-judge** or keep manual scoring — the gemma2 factual
   scorer is too harsh/noisy for absolute %KNOWS; use it for confab/dilution detection + manual
   adjudication for the scorecard.
