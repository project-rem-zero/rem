---
title: VAD Models — Silero vs WebRTC vs TEN, and Rem's Live Tuning
project: rem
kb: conversation
tags:
- frame-size
- hangover
- silero
- ten-vad
- thresholds
- vad
- webrtc
---

# VAD Models — Silero vs WebRTC vs TEN, and Rem's Live Tuning

- **Category/Tags:** vad | silero, ten-vad, webrtc, thresholds, hangover, frame-size
- **Status:** verified
- **Date:** 2026-06-27

## Summary
Voice Activity Detection decides, frame by frame, whether the incoming audio is speech. It is the
trigger for both endpointing (when to transcribe) and barge-in (when to interrupt). Three open VADs
matter: WebRTC VAD (old, fast, energy/GMM, noisy), Silero VAD (the de-facto standard neural VAD), and
TEN VAD (2024-2025, lower-latency neural VAD aimed at conversational agents). Rem runs Silero VAD live
with a specific tuned threshold/hangover block; TEN VAD is the credible upgrade if Silero's end-of-
speech lag is felt.

## Key facts / findings
- **Silero VAD (standard).** Lightweight enterprise-grade neural VAD; runs on a single CPU core,
  processes ~30 ms chunks at 16 kHz, emits a per-chunk speech probability, typical decision threshold
  ~0.5 [S1]. Pros: robust across noise/languages, trivial to host. Con: it has a known several-hundred-
  ms lag detecting speech→non-speech transitions and can miss short silences between adjacent speech
  segments [S2].
- **TEN VAD (the challenger).** Open-sourced neural VAD optimized for conversational AI: configurable
  hop sizes of 160/256 samples = 10/16 ms at 16 kHz, RTF ≈ 0.015 on an AMD Ryzen, library only ~306 KB
  [S2]. Claims higher precision and lower false-positive rate than both WebRTC and Silero, and crucially
  faster speech-to-non-speech transition detection — directly cutting end-to-end latency where Silero
  lags [S2].
- **WebRTC VAD.** The classic baseline (energy/GMM, 10/20/30 ms frames, aggressiveness 0-3). Extremely
  cheap but high false-positive rate in noise; generally superseded by neural VADs for agents [S2].
- **The latency vs false-cutoff tradeoff (the core tuning).** A VAD that ends the turn too eagerly
  cuts the user off mid-thought; one with a long silence "hangover" feels laggy. A fixed 800 ms silence
  timeout adds ~1 s of latency, and pure VAD endpointing is "fast but naive" — it cannot tell "umm…"
  (thinking pause) from a finished turn [internal: MEMORY/companion-arch-research]. That semantic gap is
  why smart-turn models exist (entry 03).
- **Rem's LIVE Silero tuning (ground truth from conf.yaml) [internal: live conf.yaml]:**
  `vad_model: silero_vad`, `orig_sr/target_sr: 16000`, `prob_threshold: 0.4` (slightly trigger-happy,
  good for fast barge-in), `db_threshold: 60`, `required_hits: 3` (≈3 consecutive speech frames before
  "speech started" — debounces clicks), `required_misses: 24` (≈24 non-speech frames of hangover before
  "speech ended" — this is the endpoint silence window), `smoothing_window: 5`. These are OLV defaults
  and were already present when VAD was switched on.

## How it applies to Rem
- **Keep Silero (live, working).** It is the right default and is wired through OLV. The `required_misses:
  24` hangover is the knob that controls how long Rem waits before deciding the user is done — lower it
  for snappier turns (risk: cutting off pauses), raise it for fewer cut-offs (risk: lag). Tune against
  the latency budget (entry 04).
- **TEN VAD = the EVALUATE upgrade.** If testing shows Silero's end-of-speech lag is a felt part of
  Rem's response delay (it sits inside the `required_misses` window), TEN VAD's faster transition
  detection and 10-16 ms hop could shave noticeable latency. It would need an OLV VAD-interface adapter
  (OLV's `SileroVAD` class is the integration point). Drop-in risk is low (similar API, ONNX).
- VAD alone should NOT be Rem's only endpointer — pair the chosen VAD with semantic turn detection
  (entry 03) so "let me think… um…" doesn't end her listening.
- Components: OLV `conf.yaml` `vad_config`, server-side `SileroVAD` class, browser `vad-web`.

## Sources
- [S1] snakers4/silero-vad — GitHub (CPU, 30 ms chunks @16 kHz, per-chunk prob, ~0.5 threshold) — https://github.com/snakers4/silero-vad
- [S2] TEN-framework/ten-vad — GitHub + HF README (10/16 ms hops, RTF 0.015, 306 KB, faster transitions vs Silero, Silero's several-hundred-ms lag) — https://github.com/TEN-framework/ten-vad
- [S3] LiveKit Docs — Silero VAD plugin (turn detection role) — https://docs.livekit.io/agents/logic/turns/vad/

## Status notes
verified = Silero VAD config is ground-truth from Rem's live conf.yaml. TEN VAD claims are vendor
benchmarks — independent third-party ms comparisons across all three were not found; treat the "faster
than Silero" claim as evaluate-grade until measured on Rem's hardware.

## Related
[[rem/conversation_knowledge_db/sources/02-vad-models-silero-ten-webrtc]] [[01-semantic-turn-detection]] [[rem/conversation_knowledge_db/entries/10-rem-live-conversation-stack]] [[auto-53383893fe]] [[auto-25453f83e2]] [[rem/conversation_knowledge_db/entries/01-barge-in-interruption-aec]] [[rem/conversation_knowledge_db/sources/01-barge-in-interruption-aec]] [[rem/conversation_knowledge_db/sources/10-rem-live-conversation-stack]]
