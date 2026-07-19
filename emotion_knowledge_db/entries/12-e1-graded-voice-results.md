---
title: E1 Graded Voice — A/B Results (per-emotion graded params + reference bank)
project: rem
kb: emotion
tags:
- ab-test
- chatterbox
- ecapa
- identity
- internal
- measured
- prosody
- ser
---

# E1 Graded Voice — A/B Results (per-emotion graded params + reference bank)

- **Category/Tags:** internal | measured, ab-test, chatterbox, prosody, ser, identity, ecapa, reference-bank, graded-exaggeration
- **Status:** evaluate
- **Date:** 2026-06-27

## Summary
E1 is the first emotion *lever* after the baseline (Plan 3 Hybrid). It replaces the live voice's single
`exaggeration` knob (0.6/0.8) + single fixed reference (`emotion_bank_bd/neutral.wav`) with **per-emotion
GRADED** Chatterbox params (exaggeration 0.40–0.90, cfg_weight 0.35–0.55) **AND a per-emotion reference
clip** from the emotion bank (genuine-Rem BD refs neutral/happy/roast/soft). Measured STAGED (own
ChatterboxTTS instance; live `:9890` untouched), A/B'd against EMOTION_BASELINE.md on the same 32-clip set.
**Result: E1 directly fixes the baseline's #1 gap (emotion-flat voice) with identity preserved.** Full
report: `~/ai-character/training/emotion_eval/E1_RESULTS.md` (+ Rem_Review\docs). Harness:
`~/ai-character/training/emotion_eval/E1_graded/`.

## Key facts / findings
- **Cross-emotion differentiation jumped (the load-bearing win):** cross-emotion pitch-range spread
  **2.25 → 3.16 ST (+40%)**; **f0-median spread 25.5 → 72.5 Hz (~2.8×)**; **intensity-dynamics spread
  6.7 → 25.6 dB (~3.8×)**. Median pitch range 8.81 → 9.38 ST. High-arousal emotions are now clearly
  lifted (anger f0 276→319 Hz, smirk range +2.4 ST, disgust/smirk/surprise int-dyn +15–22 dB) while
  low-arousal stays low (neutral 246 Hz, sadness 255 Hz). The **multiple references** (not the knob) are
  what create the cross-emotion variation the baseline structurally could not have.
- **Identity preserved (safety check):** ECAPA-TDNN (speechbrain ECAPA) mean cosine sim to an independent
  genuine-Rem anchor (`rem_clean_ref.wav`) **0.363 → 0.385** (E1 slightly closer). Most emotions hold or
  improve. **Only caveat:** the two `soft.wav`-ref emotions — sadness (0.39→0.27) and fear (0.33→0.23) —
  drift most; `soft.wav` pulls timbre off neutral-Rem. Fix = repoint sad/fear to a tenderer near-neutral
  ref (or to neutral.wav with graded exaggeration carrying the emotion).
- **SER is uninformative + a harness bug was fixed:** the `ehcalabres/wav2vec2` SER checkpoint has a
  custom 2-layer head (`classifier.dense`+`classifier.output`) the standard transformers pipeline never
  maps → classifier (and, on transformers≥4.31/torch≥2.1, encoder pos_conv) load **randomly** →
  chance-level noise. **So the baseline's reported SER 0.125 was itself from a broken head.** Built a
  correct strict loader (`E1_graded/ser_model.py` + `score_ser_fixed.py`, isolated `.ser_venv`, pos_conv
  weight-norm remapped to torch parametrization). On the working model **baseline 0.188 = E1 0.188** —
  the model is heavily joy-biased on this cloned TTS voice (RAVDESS = acted human speech, domain
  mismatch). SER does not discriminate; **prosody + the owner's blind ear are the real A/B.**
- **Recommendation: ADOPT E1, pending the owner's blind-ear confirmation.** Sample before/after clips for
  anger/joy/smirk/disgust/sadness delivered to `Rem_Review\audio\E1_compare\`.

## How it applies to Rem
- **Deploy (when owner approves) = two coordinated edits, NOT live yet:** (1)
  `services/chatterbox/server.py` accept optional per-request `audio_prompt_path` (fallback `CB_REF`);
  (2) `.../tts/chatterbox_tts.py` `_exaggeration_for` → per-emotion table (ref + exaggeration +
  cfg_weight) from `E1_graded/e1_config.json`, send `audio_prompt_path`+`cfg_weight` in payload.
  **Revert:** restore both from `backups/capstone_20260626_223208/` + fixed CB_REF; restart server.
- Closes open-question #4 (rebuild emotion ref bank + re-validate against live TTS): the bd bank *does*
  raise cross-emotion differentiation on Chatterbox even though it measured flatter on GPT-SoVITS.
- Harness debt: fold the corrected SER loader into the main `voice_ser.py`; consider a TTS-domain
  emotion classifier (RAVDESS is a poor judge of cloned-TTS emotion).

## Sources
- Internal measurement: `~/ai-character/training/emotion_eval/E1_graded/out/{voice_prosody,voice_ser,baseline_ser_recheck,identity}.json`
- `EMOTION_BASELINE.md` (the A/B reference) · `EMOTION_PLAN.md` §6 (Plan 3 Hybrid)
- ECAPA: speechbrain/spkrec-ecapa-voxceleb · SER: ehcalabres/wav2vec2-lg-xlsr-en-speech-emotion-recognition

## Status notes
`evaluate` until the owner's blind-ear pass on the E1_compare clips. If confirmed → flip to `adopted`
and ship the two-edit deploy. Open tunable: sadness/fear soft.wav identity dip.
E1 generated on CPU (the 4090 was hosting brain-eval judges; CPU was also constrained after the
2026-06-26 CPU-overheat crash → 90% cap); GPU path is wired (CB_DEVICE=cuda) for when the 4090 is free.

## Related
[[11-emotion-baseline-results]] [[14-more-emotion-e15-vs-indextts2]] [[EXP_D_E_RESULTS]] [[15-e15-deployed-live-tuning]] [[10-emotion-test-harness]] [[01-perceiving-user-emotion]] [[04-emotion-controllable-local-tts]] [[02_flatness_diagnosis]]
