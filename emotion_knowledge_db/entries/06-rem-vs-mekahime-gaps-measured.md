---
title: Measured Rem-vs-MekaHime Prosody & Motion Gaps
project: rem
kb: emotion
tags:
- gap-analysis
- internal
- measured
- motion-register
- optical-flow
- prosody
---

# Measured Rem-vs-MekaHime Prosody & Motion Gaps

- **Category/Tags:** internal | measured, prosody, motion-register, optical-flow, gap-analysis
- **Status:** verified (measured, internal)
- **Date:** 2026-06-27

## Summary
The objective, measured baseline that grounds this whole DB. On 2026-06-26 Amika/MekaHime's marketing
clips were analysed two ways — audio prosody (Praat/parselmouth) and avatar motion (Farneback optical
flow) — against Rem's then-current TTS and avatar. These numbers are *why* the emotion work targets
voice expressiveness and register-driven motion rather than the face or the renderer.

## Key facts / findings
- **PROSODY (50 Amika clips, median).** Articulation ~159 WPM; f0 median ~251 Hz; **f0 range ~15-18 ST**
  (real, after correcting tracker octave jumps); **f0 CV 0.5** (very animated); ~10 pauses/clip,
  pause ratio 0.10. Emotion carried by big fast pitch swoops + dynamic loudness + deliberate pausing.
- **REM'S TTS at the time (GPT-SoVITS):** f0 range **~6-7 ST**, **CV 0.13**, ~199 WPM, ~315 Hz —
  measurably **flat/monotone and rushed**. This was the #1 measured voice gap.
- **Root cause (decisive):** flatness is a SYNTHESIS artifact, not Rem's voice. Her natural reference
  clip measures 16.5 ST / CV 0.31 — synthesis collapses it to ~6 ST because GPT-SoVITS clones the
  prosody of whatever reference clip it's given, and a flat ref → flat output. Sampling temperature
  does NOT fix it (1.0→1.5 left range at 5-7 ST). **The reference is the lever, not sampling.**
- **BD source data ceiling:** the BD English-dub Rem clips themselves average only **7.51 ST** pitch
  range (median 6.0, only 15% ≥12 ST). So a finetune is STRUCTURALLY CAPPED — more calm data makes it
  flatter (averaging). Expressiveness must come from an explicit-emotion model or an expressive
  per-emotion reference bank (entry 04).
- **MOTION (25 Amika clips, optical flow vs audio RMS).** THE KEY FINDING: Amika's body motion does
  NOT track voice loudness (corr(motion,RMS) median +0.03; speaking-vs-silent motion ratio 0.99).
  Gross-body motion energy is set by **emotional REGISTER per utterance** (calm ≈0.3-1.3 vs roast/
  hype ≈2.6-5.8 = a 3-6× swing). **The voice drives only her MOUTH.** Rem's old 3D rig did the
  OPPOSITE (scaled body by instantaneous TTS RMS) = backwards.
- **Amika's motion signature:** always-on slow head sway + big head TILT; bust/hair follow with lag
  (spring physics); eyes are the biggest emotion channel; fast Live2D transitions ~130-200ms; the
  signature fully-closed-eye cute smile + blush.

## How it applies to Rem
- These numbers set every target in this DB: voice expressiveness goal ≈ 12-17 ST @ 205-290 Hz (English-
  dub Rem's own distribution ∩ MekaHime's ~15-18 ST), NOT maximal swing; motion driven by emotion
  register (constant-within-utterance gain) with the voice envelope demoted to mouth + tiny syllable nod.
- Both findings are now implemented: Chatterbox/IndexTTS2 raise prosody range via explicit emotion
  control (entry 04); the Live2D motion campaign drives body gesture from the emotion tag (entry 05).
- Tooling is re-runnable: prosody `~/mekahime/prosody.py` → `prosody_results.json`; motion metrics
  `~/work/motion_metrics/`. Re-measure any new voice/avatar against these baselines.

## Sources
- [S1] Internal: memory `mekahime-audio-prosody` (Praat/parselmouth study, 2026-06-26)
- [S2] Internal: memory `avatar-motion-emotion-study` (Farneback optical-flow study, 2026-06-26)
- [S3] Internal artifacts: `~/mekahime/prosody_results.json`, `~/work/motion_metrics/`, `~/ai-character/staged/avatar/MOTION_STUDY_FINDINGS.md`

## Status notes
`verified` = these are our own measurements, reproducible via the cited tools. The two takeaways
("reference is the prosody lever" and "motion = emotion register, not loudness") are the load-bearing
facts of the entire emotion program.

## Related
[[18-mekahime-voice-content-coupling]] [[07-mekahime-amika-emotion-model]] [[rem/persona_knowledge_db/sources/08-multichannel-persona-coherence]] [[11-emotion-baseline-results]] [[SUMMARY_recommendations]] [[04-emotion-controllable-local-tts]] [[05-emotion-driven-avatar-motion]] [[auto-d8bf2b10a5]]
