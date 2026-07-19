---
title: Turning "Feels Alive" Into Numbers — Objective Measurement of Subjective Qualities
project: rem
kb: methodology
tags:
- calibration
- methodology
- mos-mushra
- motion-metrics
- prosody-acoustics
- quantify-vibes
---

# Turning "Feels Alive" Into Numbers — Objective Measurement of Subjective Qualities

- **Category/Tags:** methodology | quantify-vibes, prosody-acoustics, motion-metrics, mos-mushra, calibration
- **Status:** adopted
- **Date:** 2026-06-27

## Summary
The hardest part of a companion build is that the goal ("feels alive," "sounds like her," "moves naturally") is subjective. The method is to (1) find an *objective proxy* that correlates with the perception, (2) anchor it to a *ground-truth subjective test* (the owner's blind rating), and (3) keep only the proxies that track the ground truth. Audio/speech research does exactly this: objective metrics (PESQ/STOI/prosody stats) are calibrated against subjective listening tests (MOS/MUSHRA/ABX), which remain the ground truth [S1][S2][S3].

## Key facts / findings
- **Objective metrics are proxies for subjective tests, not replacements.** MUSHRA/MOS results are the ground truth that objective measures are calibrated against; a proxy is trusted only to the extent it correlates [S1][S2][S3].
- **Proxy correlation is uneven:** for neural codecs, classic PESQ/STOI/ViSQOL correlate with MUSHRA well, while neural-MOS predictors (DNSMOS/NISQA) underperform on generative models — i.e. *check* your proxy's correlation, don't assume [S2].
- **Subjective protocols to mimic:** multi-dimensional MOS (naturalness, quality, speaker-similarity, style on 1-5); **ABX/preference** ("which sample's prosody better matches the reference?"); MUSHRA (hidden reference + anchors) [S3][S4].
- **Prosody can be quantified directly:** pitch range (semitones), f0 CV, articulation rate (WPM), pause count/ratio, intensity dynamic range — these capture "expressive vs flat" numerically [internal: emotion_knowledge_db/entries/06].
- **Motion can be quantified directly:** optical-flow energy, per-param tracking counts, raw jerk_rms and max_framedelta for snap (note: dimensionless SPARC/LDLJ normalize out amplitude and *miss* visible snap — pick the metric that matches the perception) [internal: motion_research_db/metrics-reference, MEMORY/avatar-motion-emotion-study].

## How it applies to Rem
- Rem already converts vibes to numbers: voice flatness became "6-7 ST vs MekaHime ~15-18 ST" (Praat/parselmouth), and "stiff/snappy" motion became jerk_rms with a pro-corpus snap-fail line at **10,684** [internal: emotion_knowledge_db/entries/06, MEMORY/mekahime-audio-prosody, avatar-motion-emotion-study]. Keep doing this for every subjective complaint: get a number before changing anything.
- **Owner blind A/B is the ground-truth subjective test; the acoustic/kinematic metrics are the proxies calibrated to it** — drop a proxy that doesn't track his ear (exactly the SPARC lesson: it "passed" while he still saw snap) [internal: MEMORY/avatar-motion-emotion-study, emotion_knowledge_db/entries/06].
- **Hard-won lesson on cross-domain proxies:** don't benchmark a render's optical-flow roughness against real camera footage of MekaHime — the velocity scales differ ~8x and noise inflates roughness; use an analytic target (minimum-jerk) instead [internal: MEMORY/avatar-motion-emotion-study]. Pick a proxy valid in *your* domain.
- Add MOS-style multi-dimension scoring (naturalness / similarity / expressiveness) to the owner A/B so his verdict yields structured numbers, not just a winner [S3].

## Sources
- [S1] Objective Measures of Perceptual Audio Quality Reviewed — https://arxiv.org/pdf/2110.11438
- [S2] Evaluating Neural Vocoder Output Quality (PESQ/MUSHRA, proxy correlation) — https://apxml.com/courses/speech-recognition-synthesis-asr-tts/chapter-5-neural-vocoders-waveform-generation/vocoder-evaluation
- [S3] MUSHRA Listening Test Overview — https://www.emergentmind.com/topics/mushra-listening-test
- [S4] Comparison of Subjective and Objective Prosody Evaluation in TTS — https://www.researchgate.net/publication/265414079_Comparison_of_Subjective_Evaluation_and_an_Objective_Evaluation_Metric_for_Prosody_in_Text-to-Speech_Synthesis
- [internal: emotion_knowledge_db/entries/06] measured prosody/motion gap numbers
- [internal: motion_research_db/metrics-reference] jerk_rms vs SPARC blind spots

## Status notes
Adopted: prosody acoustics and motion kinematics are live, re-runnable, and calibrated to the owner. Maintenance task: re-check each proxy's correlation to his blind ratings periodically (a proxy can drift out of validity).

## Related
[[rem/methodology_knowledge_db/sources/07-objective-measurement-subjective]] [[10-emotion-test-harness]] [[11-emotion-baseline-results]] [[rem/voice_training_db/entries/auto-48c85a7411]] [[02-affect-state-models]] [[01-perceiving-user-emotion]] [[06-rem-vs-mekahime-gaps-measured]] [[auto-6c493b31f2]]
