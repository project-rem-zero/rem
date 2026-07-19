---
title: Emotion Baseline — Harness Built + Current-State Scores (Phase 1)
project: rem
kb: emotion
tags:
- baseline
- coherence
- harness
- internal
- measured
- motion-register
- prosody
- ser
---

# Emotion Baseline — Harness Built + Current-State Scores (Phase 1)

- **Category/Tags:** internal | harness, measured, baseline, prosody, ser, motion-register, coherence, calibration
- **Status:** verified
- **Date:** 2026-06-27

## Summary
Phase 1 of the emotion roadmap is done: the **emotion-test harness is built and re-runnable**
(`~/ai-character/training/emotion_eval/`, `bash run_baseline.sh`) and a **baseline was measured on the
CURRENT live Rem** — no live config changed. It scores all four expression channels per intended emotion
(`neutral/joy/anger/sadness/fear/surprise/disgust/smirk`) plus brain emotion-tag IQ and a cross-channel
coherence number, against the MekaHime references. This is the measuring stick every later lever (E1
graded voice, motion-state coherence, mood spine, perception) is A/B'd against, with the owner's blind
ear as ground truth. Full report: `EMOTION_BASELINE.md` (also in `Rem_Review/docs/`).

## Key facts / findings
- **VOICE is the #1 gap (objective).** Median pitch range **8.8 ST** (per-emotion 7.9–10.2), and the
  **cross-emotion spread is only 2.25 ST** with f0_CV 0.12–0.18 and flat ~40 dB intensity dynamics — the
  voice barely changes with the intended emotion because the only live lever is one Chatterbox
  `exaggeration` knob (0.6 / 0.8). vs MekaHime median **28.95 ST** (full-clip window) = ratio **0.30**;
  vs the per-utterance ~15–18 ST reference ≈ **0.5–0.6×** ("about half"), confirming the plan's estimate.
- **SER recognizability = 0.125** (`ehcalabres/wav2vec2-lg-xlsr`, 8-class RAVDESS, CPU): only
  sadness/disgust hit 0.5, all else 0.0; confusion collapses to neutral/disgust/sadness
  (joy→neutral, fear→disgust). Lower bound (no smirk class; acted-human-trained), but consistent with
  the flat prosody. Owner blind sheet calibrates this.
- **MOTION is good but unvalidated.** Cross-emotion **register swing 4.08×** — inside the MekaHime 3–6×
  band; motion is genuinely emotion-differentiated (anger biggest, idle smallest). **But 5/8 `rem_emote_*`
  gestures exceed the snap-fail jerk line 10 684** (worst fear 17 194); that emote set (rebuilt 06-26,
  `.bak.busy`) was never snap-validated (the snappiness campaign validated `act_*`). **`rem_emote_smug`
  is byte-identical to `rem_emote_happy`** → smirk has no distinct body motion.
- **FACE is solid.** All 8 tags fire a real `.exp3.json`; min nearest-neighbour L2 = 4.09 (all distinct;
  worried/troubled L2 8.1, pained/teary 8.0). **Coverage gaps: no dedicated fear or disgust expression**
  (mapped → worried / pout) — the same two emotions that are weakest on voice.
- **BRAIN emotion-tag IQ = 0.667** (validity 0.917), read-only from existing brain_eval responses (E01–E12,
  not re-run). Failure pattern = **over-defaulting to `[smirk]`** (fear/surprise/vulnerable all tagged
  smirk) + one out-of-vocab `[excitement]` (should be joy). → P0(b) tag-prompt tightening.
- **CROSS-CHANNEL COHERENCE = 0.709 overall.** Per-emotion: sadness/disgust 1.0; joy/anger 0.75;
  neutral/fear/surprise 0.5; smirk 0.67. **Voice is False for 6/8 emotions** = the single biggest drag.
  (Motion coherence is a structural proxy — no motion-emotion classifier yet; text only where a gold
  scenario exists. Honest baseline limits.)
- **Owner blind sheet READY:** 16 shuffled clips in `out/owner_blind/` + `owner_sheet.csv` + hidden key,
  mirroring the brain-eval human-calibration step (his ear = ground truth).

## How it applies to Rem
- This is the **P0 measuring stick built before any change** (EMOTION_PLAN §6). Re-run after each lever:
  `bash run_baseline.sh [--no-gen] [--owner-sheet]`; outputs JSON scorecards in `out/` + `EMOTION_BASELINE.md`.
- **Ranked gaps → next work:** (1) E1 intensity-graded voice + per-emotion reference bank (voice is
  ~half MekaHime and SER-illegible — top lever); (2) tighten brain emotion-tag vocab / curb the smirk
  default; (3) re-run the snap gate on `rem_emote_*` and author a distinct smug gesture; (4) optional
  fear/disgust expressions. The 0.709 coherence is the headline number to beat.
- Harness files (all READ-ONLY on live): `config.json`, `gen_voice.py` (POSTs live :9890),
  `voice_prosody.py` (parselmouth, ~/pw venv), `voice_ser.py` (transformers, chatterbox venv, CPU),
  `motion_eval.py` (reuses motion_metrics), `face_eval.py`, `brain_read.py`, `coherence.py`,
  `owner_sheet.py`, driver `run_baseline.sh`.

## Sources
- [S1] Internal harness + results: `~/ai-character/training/emotion_eval/` (`out/*.json`, `EMOTION_BASELINE.md`)
- [S2] MekaHime prosody baseline: `~/mekahime/prosody_results.json` (median 28.95 ST) + memory `mekahime-audio-prosody`
- [S3] Motion tooling + snap gate: `~/work/motion_metrics/`, `~/work/snappiness/` (snap-fail line 10 684)
- [S4] Brain emotional scenarios: `~/ai-character/training/brain_eval/` (E01–E12, responses read-only)
- [S5] SER model: ehcalabres/wav2vec2-lg-xlsr-en-speech-emotion-recognition — https://huggingface.co/ehcalabres/wav2vec2-lg-xlsr-en-speech-emotion-recognition
- [S6] Plan: `~/ai-character/staged/mem0/EMOTION_PLAN.md` §6 (testing/measurement); entry 10 (harness design)

## Status notes
`verified` (measured). Confidence HIGH on relative/internal numbers (prosody, motion register, coherence,
brain tags); MEDIUM on absolute SER accuracy (off-the-shelf model on TTS, no smirk class) — pending owner
blind-rating calibration. Chatterbox `temperature=0.8` makes TTS non-deterministic; stabilized via 2 takes
× 2 lines per emotion. Next: owner rates the blind set → calibrate SER/prosody → then build E1 and A/B it.

## Related
[[10-emotion-test-harness]] [[12-e1-graded-voice-results]] [[09-rem-live-emotion-stack]] [[14-more-emotion-e15-vs-indextts2]] [[01-perceiving-user-emotion]] [[15-e15-deployed-live-tuning]] [[04-emotion-controllable-local-tts]] [[17-e5-emotional-memory-across-sessions]]
