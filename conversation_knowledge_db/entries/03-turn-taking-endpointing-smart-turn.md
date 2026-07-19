---
title: Turn-Taking & Endpointing — Knowing When the User Is DONE
project: rem
kb: conversation
tags:
- endpointing
- eou
- pipecat
- semantic-vad
- smart-turn
- turn-taking
---

# Turn-Taking & Endpointing — Knowing When the User Is DONE

- **Category/Tags:** turn-taking | endpointing, smart-turn, semantic-vad, eou, pipecat
- **Status:** evaluate
- **Date:** 2026-06-27

## Summary
Endpointing answers "has the user finished their turn, or are they just pausing?" Pure VAD silence-
timeout endpointing is fast but dumb: it treats any silence as end-of-turn, so it either cuts the user
off after a thinking pause or waits a fixed timeout and feels laggy. Semantic turn detection ("smart
turn" / "semantic VAD") models analyze the speech itself — intonation, pace, trailing fillers — to
predict turn completion, letting an agent wait through "um…" but respond instantly after a clearly
finished sentence. This is the single biggest naturalness lever beyond barge-in.

## Key facts / findings
- **The problem with silence-timeout.** A fixed silence timeout (e.g. 800 ms) directly adds that much
  latency to every turn, and still can't distinguish a mid-thought "umm" from a real end-of-turn
  [internal: MEMORY/companion-arch-research]. Lower it for speed → more cut-offs; raise it → more lag.
  This is an inherent ceiling of VAD-only endpointing.
- **Pipecat Smart Turn (the reference open model).** Open-source "semantic VAD" that predicts whether a
  speaker has finished by analyzing the raw waveform, NOT the transcript [S1]. Outputs a single
  probability; ≥ 0.5 = turn complete [S1]. It is explicitly trained to recognize fillers like "um"/"hmm"
  that ASR usually drops, using intonation and pace [S2].
- **Smart Turn v2 measured numbers [S2]:** ~99% accuracy on English human recordings; multilingual
  87-97% (14 languages); model only 360 MB (6× smaller than v1's 2.3 GB). Inference latency: 12.5 ms
  (L40S), 19.1 ms (A100), 30.8 ms (L4), 74.5 ms (T4), 410 ms (CPU). v3 (2025) is a further-compacted
  waveform-level model, also ONNX for fully local/offline use [S1]. So on a GPU this adds only tens of
  ms — cheap.
- **It works ALONGSIDE VAD, not instead of it.** Pattern: VAD detects silence onset → smart-turn model
  classifies whether that silence is a real end-of-turn → if "incomplete," keep listening; if
  "complete," fire STT-final/LLM [S2]. This avoids interrupting the user and removes the need for a long
  fixed timeout.
- **Other approaches.** Text/semantic endpointing on the partial transcript (does the sentence look
  grammatically complete?) is an LLM/heuristic alternative but adds STT dependency and lag; waveform
  smart-turn is preferred because it runs in parallel with VAD on raw audio. Hierarchical / dual-channel
  end-of-turn models with primary-speaker segmentation are the 2025-2026 research frontier [S3].

## How it applies to Rem
- **Rem today relies on VAD-only endpointing** — OLV's Silero `required_misses: 24` silence hangover IS
  her endpointer (entry 02). That means she will cut off the user on a long pause OR wait the full
  hangover. There is no semantic turn model in the live stack.
- **EVALUATE adding Pipecat smart-turn-v3 as a second-stage gate.** On rick's GPUs it costs only tens of
  ms (12-31 ms class), runs fully local/offline (ONNX), and would let Rem wait through "let me
  think… um" without cutting in, while responding instantly on finished sentences — closing the gap to
  MekaHime's conversational feel. Integration is non-trivial: OLV has no smart-turn hook, so it would
  mean adding a post-VAD classifier in the audio path (browser sends the utterance segment → server
  runs smart-turn → decide finalize vs keep-open). Stage it as an experiment, not a live edit.
- Pair-up: VAD (entry 02) for speech-presence + smart-turn for end-of-turn semantics + barge-in
  (entry 01) for interruption = the full turn-taking triad.

## Sources
- [S1] pipecat-ai/smart-turn-v2 & v3 — Hugging Face (waveform semantic VAD, prob ≥0.5 = complete, ONNX local) — https://huggingface.co/pipecat-ai/smart-turn-v2
- [S2] Daily.co — "Smart Turn v2: faster inference and 13 new languages" (latency by GPU, ~99% EN acc, 360 MB, trained on fillers, works alongside VAD) — https://www.daily.co/blog/smart-turn-v2-faster-inference-and-13-new-languages-for-voice-ai/
- [S3] "A Hierarchical End-of-Turn Model with Primary Speaker Segmentation for Real-Time Conversational AI" — arXiv — https://arxiv.org/html/2603.13379v1

## Status notes
evaluate = strong fit and cheap on GPU, but no existing OLV integration point — requires building a
post-VAD classifier stage. Validate the latency/cut-off improvement on Rem's hardware before adopting.

## Related
[[rem/conversation_knowledge_db/sources/03-turn-taking-endpointing-smart-turn]] [[12-pipecat-livekit-turn-barge-in-impl]] [[01-semantic-turn-detection]] [[auto-20a26cc933]] [[rem/conversation_knowledge_db/entries/08-backchannel-fillers-overlap]] [[rem/facetime_companion_knowledge_db/sources/04-pipecat-realtime-agent-pipeline]] [[auto-cf8f9f3de7]] [[10-glance-cadence-nonvisual-triggers]]
