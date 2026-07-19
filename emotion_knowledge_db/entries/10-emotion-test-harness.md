---
title: Emotion Test / Measurement Harness (per-channel + cross-channel coherence)
project: rem
kb: emotion
tags:
- ab-test
- calibration
- coherence
- harness
- internal
- measurement
- motion-register
- prosody
---

# Emotion Test / Measurement Harness (per-channel + cross-channel coherence)

- **Category/Tags:** internal | harness, measurement, prosody, motion-register, coherence, ab-test, calibration
- **Status:** evaluate (proposed in `EMOTION_PLAN.md` §6; build in P0)
- **Date:** 2026-06-27

## Summary
How to *measure* whether an emotion change actually improved Rem, so every emotion lever (richer voice,
state-driven motion, perceived user affect, persistent mood) is A/B'd and kept only if it measurably
improves AND passes the owner's blind taste. Mirrors the brain-eval harness (see brain-testing DB) but
for the emotion pipeline. Proposed in `EMOTION_PLAN.md` §6 and scheduled to be built in **P0** so the
measuring stick exists *before* any change. Not yet built.

## Key facts / findings
- **Owner blind ratings are GROUND TRUTH.** Every auto-metric is *calibrated to his perception*
  (agreement check) and never trusted alone. A lever ships only if it **measurably improves the
  calibrated metrics AND wins his blind A/B**. Same protocol as the brain-eval (present A/B current vs
  new lever blind; correlate each auto-metric against his ratings; down-weight/drop metrics that don't
  track his ear).
- **Per-channel objective tests:**
  - **VOICE — prosody + classifier.** Reuse the `mekahime-audio-prosody` method (praat-parselmouth in
    rick's `~/pw` venv, `prosody.py`): per intended emotion measure **pitch range (ST) & f0 CV,
    articulation rate (WPM), pause count/ratio/mean, intensity dynamic range**, vs the MekaHime
    baseline (`~/mekahime/prosody_results.json`, ~15–18 ST). Target band ≈ **12–17 ST @ 205–290 Hz**.
    Add an **SER classifier check** (intended emotion = top predicted class → recognizability, report
    a confusion matrix) and an **identity guard** (Resemblyzer/GE2E cosine vs the real-BD-Rem centroid
    stays ≥ ceiling so expressiveness doesn't cost identity).
  - **MOTION — register metrics.** Reuse `~/work/motion_metrics/` + `~/work/snappiness/revalidate.sh`:
    per emotion measure **gross-body amplitude/register, the ~50–60 tracked params, jerk_rms (the real
    snap signal), max_framedelta**, vs MekaHime's register swing (calm ≈0.3–1.3 vs roast/hype ≈2.6–5.8
    = the **3–6× target**). Gate: distinct register per emotion, jerk_rms < snap-fail line (**10,684**),
    0 real-snap FAILs.
  - **FACE — expression-match.** Headless Playwright screenshot per emotion (existing harness) →
    verify the correct `.exp3.json` is applied and is visually distinct from neighbours (worried/
    troubled and pained/teary are known-close — flag if indistinguishable); optional image classifier.
  - **BRAIN emotional IQ.** On fixed emotional scenarios: (1) does she correctly **perceive the user's
    emotion** (her detected label vs a gold label — classifier + LLM-judge agreement); (2) does she
    **select an appropriate emotional response** (LLM-judge "emotional appropriateness" + classifier
    agreement). Borrow Chain-of-Emotion's STEU-style appraisal-believability scoring.
- **CROSS-CHANNEL COHERENCE (the headline metric).** For one utterance, extract the emotion each
  channel *actually expressed* — voice (SER), motion (register bucket), face (expression class), text
  (LLM-judge tone) — and verify all four agree with the target. **Coherence score = fraction of
  channels matching.** This is what proves "she feels one emotion" vs "channels disagree."
- **Reproducible.** One command per lever (like `eval_pass.sh` for voice): generate the emotion test
  set → run all channel metrics + coherence + brain-IQ → emit a scorecard to `Desktop\Rem_Review\docs\`
  + an A/B montage. Re-runnable each cycle; results logged back into this DB. Tie the coherence +
  brain-IQ scores into the brain-eval harness so "emotional appropriateness" becomes a tracked axis
  there too (see brain-testing DB entry 09).

## How it applies to Rem
- **Build in P0, before any emotion change**, so P1 (voice) / P2 (motion) / P3 (mood) / P4 (perception)
  are each A/B-gated against a baseline and against the owner's blind ear — preventing silent
  regressions (e.g. a frontend rebuild dropping the gesture patch, entry 09) and stopping a lever from
  shipping on auto-metrics alone.
- Reuses tooling Rem already has: `~/pw` prosody venv + `prosody.py`, `~/work/motion_metrics/`,
  `~/work/snappiness/revalidate.sh`, the Playwright face harness, and the MekaHime baselines — so the
  harness is assembly, not new infrastructure.
- The cross-channel coherence score is the single number that operationalises this DB's core thesis
  (one emotion state → coherent voice + face + motion + text; entries 02, 05, 09).
- Status `evaluate`: specified in `EMOTION_PLAN.md` §6; not yet built. Log each A/B cycle's scorecard
  back here once it runs.

## Sources
- [S1] Internal: `~/ai-character/staged/mem0/EMOTION_PLAN.md` (§6 testing/measurement; §4 P0)
- [S2] Internal tooling: `~/pw` venv `prosody.py`; `~/work/motion_metrics/`; `~/work/snappiness/revalidate.sh`; the Playwright face-screenshot harness
- [S3] Internal: memory `mekahime-audio-prosody` (baseline ~15–18 ST, `~/mekahime/prosody_results.json`), `avatar-motion-emotion-study` (register swing 3–6×)
- [S4] Chain-of-Emotion (STEU-style appraisal believability scoring) — https://pmc.ncbi.nlm.nih.gov/articles/PMC11086867/

## Status notes
`evaluate`. The owner's blind A/B is the gate; auto-metrics are accepted only after an agreement check
against his ratings. Pairs with brain-testing DB entry 09 (emotional_appropriateness axis) and entry 11
(the built brain-eval harness this mirrors). Confidence: HIGH on method (reuses proven measurement
tooling); the harness itself is not yet assembled.

## Related
[[11-emotion-baseline-results]] [[12-e1-graded-voice-results]] [[rem/methodology_knowledge_db/entries/07-objective-measurement-subjective]] [[14-more-emotion-e15-vs-indextts2]] [[01-perceiving-user-emotion]] [[auto-5d63b677da]] [[auto-31b575fdcf]] [[11-rem-brain-eval-harness]]
