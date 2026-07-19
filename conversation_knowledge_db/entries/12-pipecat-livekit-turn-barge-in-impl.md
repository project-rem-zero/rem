---
title: Pipecat & LiveKit Agents — Turn-Taking & Barge-In Implementation Patterns
project: rem
kb: conversation
tags:
- barge-in
- endpointing
- livekit
- pipecat
- smart-turn
- turn-taking
- vad-params
---

# Pipecat & LiveKit Agents — Turn-Taking & Barge-In Implementation Patterns

- **Category/Tags:** turn-taking | pipecat, livekit, vad-params, endpointing, barge-in, smart-turn
- **Status:** evaluate
- **Date:** 2026-06-27

## Summary
Two leading open-source voice-agent frameworks, **Pipecat** and **LiveKit Agents**, converge on the same three-stage turn-taking stack — a fast local **VAD (Silero)** for raw speech/silence, optional **STT endpointing**, and a learned **end-of-turn (EOT) model** that decides whether a pause is a real turn-end or just a mid-thought hesitation. This entry captures the concrete, implementation-grade knobs (exact parameter names + default values) so Rem's OLV-based stack can borrow the right tuning levers rather than re-deriving them. Barge-in/interruption is **on by default** in both: when VAD/turn-logic confirms the user is speaking, the bot's TTS is stopped and pending output is cleared. The decisive tuning levers are the VAD silence/confidence thresholds and the endpointing-delay bounds, which trade latency against false interruptions.

## Key facts / findings
- **Pipecat `VADParams` defaults** (from the API signature): `confidence=0.7`, `start_secs=0.2`, `stop_secs=0.2`, `min_volume=0.6`. confidence = min voice-detection confidence; start_secs = speech-onset confirmation time; stop_secs = trailing-silence confirmation; min_volume = volume gate [S1].
- **Pipecat VAD engine:** `SileroVADAnalyzer` is primary — local, CPU, processes 30+ ms chunks in <1 ms. Interruptions enabled by default; on user turn start the bot "immediately stops speaking" and pending audio/text is cleared. Interruption toggle surfaces as `enable_interruptions` (e.g. `VADUserTurnStartStrategy(enable_interruptions=False)`) [S2].
- **Pipecat barge-in flow:** VAD detects speech → emits `UserStartedSpeakingFrame` → turn detection interprets context (Smart Turn model or speech-timeout strategy) → interruption fires and stops bot output [S2].
- **Pipecat Smart Turn:** `LocalSmartTurnAnalyzerV2` is a local PyTorch **wav2vec2** audio sequence classifier for EOT (offline, no network), **deprecated since 0.0.106** in favor of `LocalSmartTurnAnalyzerV3` (local ONNX). The model runs only when VAD detects a pause, then judges turn-completion from intonation/pace/filler cues. Smart Turn **requires `stop_secs=0.2`** so VAD timing matches training data [S3].
- **Smart Turn v2 inference latency** (Daily blog): ~12.5 ms (L40S), 19.1 ms (A100), 30.8 ms (L4), 74.5 ms (T4), ~410 ms (CPU/Modal). Model = wav2vec2 + linear classifier, **~360 MB** (6× smaller, ~3× faster than v1's 2.3 GB), trained on intonation/pace + fillers like "um"/"hmm" [S4]. (A "~65 ms" figure for v3 was unverified.)
- **LiveKit turn-detection modes** (`turn_detection`): the turn-detector **model** (default; predicts EOT from meaning + acoustics on top of VAD), `"realtime_llm"`, `"vad"` (Silero only, minimal latency), `"stt"` (provider endpointing, e.g. Deepgram Flux/AssemblyAI), and `"manual"` (push-to-talk via `session.interrupt()`/`clear_user_turn()`/`commit_user_turn()`) [S5].
- **LiveKit endpointing defaults:** with the **text/contextual** turn detector, `min_endpointing_delay` defaults to **0.5 s**, `max_endpointing_delay` to **3.0 s**; with the **audio** turn detector, defaults are **0.3 s** / **2.5 s**. min = min time since last speech before declaring turn complete; max = upper bound; with dynamic endpointing they act as bounds adapted from session pause statistics [S5][S6].
- **LiveKit turn-detector model:** multilingual model is **~396 MB**, **~50–160 ms** per turn, 14 languages, ~99.3% true-positive / ~85–96% true-negative; LiveKit recommends pairing with `silero.VAD.load()`; requires an STT model [S6].
- **LiveKit interruption controls:** enabled by default (`enabled=True`); `min_interruption_duration` default **0.5 s** (min speech before an interruption triggers); `min_interruption_words` requires >0 to gate on transcribed content; related options `allow_interruptions`, `false_interruption_timeout`, `resume_false_interruption`, `min_consecutive_speech_delay` (=0.0) [S5][S7].
- **silero-vad underlying knobs** (from `get_speech_timestamps`/`VADIterator` source — what both frameworks sit on): `threshold=0.5`, `sampling_rate=16000`, `min_speech_duration_ms=250`, `min_silence_duration_ms=100`, `speech_pad_ms=30`, `window_size_samples=512`, `max_speech_duration_s=inf` [S8].

## How it applies to Rem
- Rem's live stack is **OLV + Silero VAD (prob 0.4) + native barge-in** (see conversation entries 02/10). These two frameworks are the reference designs for the upgrade path, NOT a replacement (see entry 05 — don't swap OLV).
- **Endpointing model gap:** Rem is VAD-only today (entry 03). Both a Pipecat Smart-Turn-v3 (~360 MB ONNX, ~12–75 ms GPU) and a LiveKit-style contextual turn detector (~396 MB, ~50–160 ms) are small enough to slot beside OLV on the idle 3090 and would cut the end-of-speech lag that pure VAD silence timers cause. This directly answers conversation open-question #2 (where smart-turn would slot in).
- **Concrete tuning crib for Rem's VAD:** the Silero defaults above are the dials behind OLV's `prob` setting. The `min_silence_duration_ms`/`stop_secs` and `speech_pad_ms` are the levers for the "misses end-of-speech" complaint; the `min_interruption_duration`/`min_volume` levers are what prevent self-barge-in and one-syllable false interrupts (ties to entries 01/11 on AEC vs ducking).
- **Latency budget:** all the EOT models above fit inside Rem's sub-800 ms budget (entry 04) with room to spare on the 3090; the cost is one extra inference per pause, gated to fire only at VAD-detected silence.

## Sources
- [S1] vad_analyzer — Pipecat API reference — https://reference-server.pipecat.ai/en/latest/api/pipecat.audio.vad.vad_analyzer.html
- [S2] Speech Input & Turn Detection — Pipecat docs — https://docs.pipecat.ai/pipecat/learn/speech-input
- [S3] Smart Turn Detection — Pipecat Cloud guide — https://docs.pipecat.ai/deployment/pipecat-cloud/guides/smart-turn
- [S4] Smart Turn v2: faster inference, 13 new languages — Daily.co — https://www.daily.co/blog/smart-turn-v2-faster-inference-and-13-new-languages-for-voice-ai/
- [S5] Turns overview — LiveKit docs — https://docs.livekit.io/agents/build/turns/
- [S6] Turn detector plugin — LiveKit docs — https://docs.livekit.io/agents/logic/turns/turn-detector/
- [S7] livekit/agents — voice/agent_session.py — https://raw.githubusercontent.com/livekit/agents/main/livekit-agents/livekit/agents/voice/agent_session.py
- [S8] snakers4/silero-vad — utils_vad.py — https://raw.githubusercontent.com/snakers4/silero-vad/master/src/silero_vad/utils_vad.py

## Status notes
Evaluate. Implementation-grade companion to entries 02/03/05. Confidence high on the literal defaults (read from API signatures/source). Open: measure the real end-of-speech cut-off improvement of Smart-Turn-v3 vs Rem's current Silero-only path on-hardware; confirm the v3 ONNX latency on the 3090.

## Related
[[rem/facetime_companion_knowledge_db/entries/04-pipecat-realtime-agent-pipeline]] [[rem/conversation_knowledge_db/entries/03-turn-taking-endpointing-smart-turn]] [[rem/facetime_companion_knowledge_db/sources/04-pipecat-realtime-agent-pipeline]] [[rem/conversation_knowledge_db/sources/03-turn-taking-endpointing-smart-turn]] [[auto-85565b1472]] [[rem/facetime_companion_knowledge_db/entries/03-livekit-agents-ai-video-call]] [[auto-74efbe6be8]] [[01-semantic-turn-detection]]
