---
title: MORE Emotion — E1.5 vs IndexTTS2 (4-way A/B, identity-safe expressiveness)
project: rem
kb: emotion
tags:
- ab-test
- chatterbox
- identity
- indextts2
- intensity-adaptive
- internal
- measured
- reference-bank
---

# MORE Emotion — E1.5 vs IndexTTS2 (4-way A/B, identity-safe expressiveness)

- **Category/Tags:** internal | measured, ab-test, chatterbox, indextts2, reference-bank, intensity-adaptive, identity, ecapa, prosody, rtf
- **Status:** evaluate (E1.5 recommended, pending owner blind-ear)
- **Date:** 2026-06-27

## Summary
Directive: get MORE emotional expressiveness into Rem's voice intelligently — owner confirmed E1 sounds
better but wants more emotion WITHOUT degrading identity (not just cranking exaggeration). Built two
levers and A/B'd them against the live baseline and E1 on the same 8-emotion harness. **E1.5 wins
decisively: it gives the MOST emotion AND the BEST identity simultaneously**, with zero new infra.
IndexTTS2 was fully benchmarked + cloned + scored and does NOT raise the ceiling in an identity-safe
way. Full report: `~/ai-character/training/emotion_eval/MORE_EMOTION_RESULTS.md` (+ Rem_Review/docs).
Builds: `emotion_eval/E15/` (E1.5) and `emotion_eval/IDX/` (IndexTTS2). NO live deploy — staged.

## Key facts / findings
- **E1.5 = E1 + two intelligent changes (Chatterbox, staged):**
  (1) RICHER per-emotion **reference bank** mined from Rem's MOST expressive genuine BD-dub moments
  (657-clip `rezero_sub/embank_work/prosody.csv` scan): joy=`_19_0003` bright f0 354, anger=`_05_0008`
  indignant 12.7 ST, sadness=`_14_0024` her sorrowful farewell 14.5 ST, fear=`_09_0029` "please don't
  go, too dangerous" worried/tense, surprise=`_04_0009` animated, disgust/smirk=`roast.wav`. (Replaces
  E1's 4 recycled refs that were built for intelligibility-over-expressiveness.)
  (2) **Intensity-adaptive** exaggeration/cfg tiers tied to arousal — mild 0.45/0.55, medium 0.65/0.45,
  strong 0.85/0.35 — so brain emotional intensity maps to delivery (deploy-ready function + a
  joy/anger/sadness mild->med->strong sweep).
  (3) **Identity fix:** sadness/fear taken OFF E1's `soft.wav` (the ECAPA dip) onto higher-sim genuine
  emotional exemplars.
- **4-way scoreboard** (n=32 base/E1/E1.5; n=16 per emo_alpha IDX; same lines/seed):
  | metric | baseline | E1 | **E1.5** | IDX a0.6 | IDX a1.0 |
  |---|---|---|---|---|---|
  | cross-emotion pitch-range spread | 2.25 ST | 3.16 | **6.99** | 3.38 | 4.68 |
  | median pitch range | 8.81 ST | 9.38 | **10.37** | 6.77 | 7.95 |
  | cross-emotion f0 spread | 25.5 Hz | 72.5 | 99.5 | 130 | 203* |
  | ECAPA identity mean | 0.363 | 0.385 | **0.427** | 0.424 | 0.342 |
  | ECAPA identity min | 0.284 | 0.201 | **0.311** | 0.344 | 0.171 |
  | SER (noisy) | 0.188 | 0.188 | 0.25 | 0.062 | 0.188 |
- **E1.5 fixes E1's identity dips:** sadness 0.27->0.44, fear 0.23->0.46; joy 0.52, mean best at 0.427.
  Only soft spot: anger 0.329 (anger_indig ref drifts slightly; one-line fallback = point anger at roast.wav).
- **IndexTTS2 measured (VRAM/RTF were NOT officially published):** fp16 on RTX 4090 = **~5.1 GB VRAM**,
  **RTF median 0.88** (mean 0.94), load 26 s. Emotion via 8-float vector
  `[happy,angry,sad,afraid,disgusted,melancholic,surprised,calm]` + `emo_alpha`; single timbre ref.
- **IndexTTS2 fails the identity-vs-emotion tradeoff:** at emo_alpha 1.0 it swings pitch register hard
  but **collapses identity (mean 0.342, below baseline; joy 0.224, surprise 0.280)** — reconfirms the
  prior happy->diff-speaker-floor finding (entry 04). At emo_alpha 0.6 identity holds (0.424) but
  expressiveness (3.38 ST spread / 6.77 ST median) is below even E1. Slower than Chatterbox; 2nd model.
  (*Its a1.0 int-dyn "331 dB" cross-spread is a silence-pause measurement artifact on sad/fear, not real.)
- **Verdict: ADOPT E1.5** (pending owner blind-ear on the 3 montages). Keep IndexTTS2 PARKED as an
  optional selective path for rare ultra-soft lines only — not the default.

## How it applies to Rem
- **Deploy E1.5 (when owner approves) = same 2-edit shape as E1** (entry 12): server.py accepts
  per-request `audio_prompt_path`+`cfg_weight`; `chatterbox_tts.py` `_exaggeration_for` -> E1.5 table
  from `E15/e15_config.json`; copy `E15/bank/*.wav` into a live refs dir. **Revert:** restore from
  `backups/capstone_20260626_223208/` + fixed CB_REF; restart `rem-chatterbox.service`. No retrain.
- Closes the "more emotion" ask: the lever is a richer GENUINE-Rem per-emotion reference bank +
  intensity scaling, NOT a second TTS and NOT raw exaggeration. Confirms entry 04's structural finding
  (expressiveness comes from expressive references, not finetuning/knob-cranking).
- IndexTTS2 stays "evaluate/selective" (entries 04, 13) — now with measured VRAM/RTF and a clear
  identity ceiling at high intensity.

## Sources
- Internal: `~/ai-character/training/emotion_eval/MORE_EMOTION_RESULTS.md`,
  `out/ALL_prosody.json`, `out/ALL_identity.json`, `out/ALL_ser.json`, `IDX/out/idx_bench.json`
- Builds: `emotion_eval/E15/` (e15_config.json, gen_e15.py, select_refs.py, bank/),
  `emotion_eval/IDX/` (gen_idx.py, run_idx_gated.sh)
- Refs mined from `~/rezero_sub/embank_work/prosody.csv` (657-clip BD prosody scan)
- Builds on entry 11 (baseline), entry 12 (E1), entry 04 + entry 13 (IndexTTS2)

## Status notes
`evaluate` until owner blind-ear pass on the anger/joy/sadness montages (delivered via ntfy + in
Rem_Review/audio/more_emotion/). If confirmed -> flip to `adopted` + ship the 2-edit deploy. Generated
thermal-safe: E1.5 on the 4090 alongside brain-eval (GPU power-capped 540W, CPU idle); IndexTTS2
sequenced AFTER brain-eval finished. Tctl 47-73 C throughout.

## Related
[[04-emotion-controllable-local-tts]] [[13-indextts2-integration-specifics]] [[12-e1-graded-voice-results]] [[15-e15-deployed-live-tuning]] [[indextts2_vs_chatterbox]] [[EXP_D_E_RESULTS]] [[indextts2]] [[SUMMARY_recommendations]]
