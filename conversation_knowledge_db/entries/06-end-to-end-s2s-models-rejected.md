---
title: End-to-End Speech-to-Speech Models (Moshi / Ultravox) as a Rem Replacement
  — REJECTED
project: rem
kb: conversation
tags:
- full-duplex
- moshi
- rejected
- s2s
- ultravox
- voice-cloning
---

# End-to-End Speech-to-Speech Models (Moshi / Ultravox) as a Rem Replacement — REJECTED

- **Category/Tags:** full-duplex | moshi, ultravox, s2s, voice-cloning, rejected
- **Status:** rejected
- **Date:** 2026-06-27

## Summary
End-to-end speech-to-speech (S2S) models — Moshi, and speech-in/text-out models like Ultravox — collapse
the STT→LLM→TTS cascade into one neural model that listens and speaks (or listens and reasons) directly,
achieving very low latency and true full-duplex behavior. They are technically impressive and locally
runnable, but adopting one as Rem's core would force giving up her cloned voice identity, her tuned
persona/memory brain, and her avatar emotion wiring. For Rem specifically, this is REJECTED as a core
replacement.

## Key facts / findings
- **Moshi (Kyutai, open-source).** First real-time full-duplex spoken LLM: theoretical latency 160 ms
  (80 ms Mimi codec frame + 80 ms acoustic delay), ~200 ms in practice on an L4 GPU [S1]. Uses the Mimi
  streaming neural audio codec at 12.5 Hz / 1.1 kbps and an "Inner Monologue" trick (predicts time-
  aligned text tokens as a prefix to audio tokens) [S1]. It models both sides of the conversation at
  once → native overlap, backchannels, and barge-in fall out of the architecture.
- **The catch for a companion:** Moshi speaks in ITS trained voice(s). It is not a drop-in voice-clone
  engine; re-creating Rem's specific cloned maid voice inside Moshi is a major undertaking and is not the
  model's purpose. Persona is baked into the speech model's weights, not a swappable system prompt +
  RAG/memory stack.
- **Ultravox (speech-in, text-out).** A multimodal LLM that consumes audio directly (skips a separate
  STT stage) and emits text, which you still send to a TTS. Lowers the front-half latency but does NOT
  give you the back-half voice — you keep a TTS anyway, so it is a partial change, not a full-duplex S2S.
- **Why these beat a cascade on paper:** no inter-stage handoffs, no STT→LLM→TTS serialization, turn-
  taking learned end-to-end. Full-duplex S2S is still "mostly research-grade" for production companions
  per current framework surveys [S2].

## How it applies to Rem (why REJECTED as a replacement)
- **Loses Rem's voice identity.** Rem's value rests on her specific cloned voice (Chatterbox/GPT-SoVITS
  + emotion reference bank, +13-19 ST measured expressiveness). Moshi would replace that with its own
  voice; cloning Rem into it is unproven, large effort, and risks timbre drift [internal: MEMORY/
  companion-arch-research].
- **Loses the brain.** Rem's qwen3:14b persona v2 (whiplash registers, /no_think guard) + mem0 6-category
  memory (~874 points) + ChromaDB lore is a deliberately engineered cognition layer. An S2S model bakes
  persona into speech weights — no clean swap-in of memory, lore, or tool-calling.
- **Loses the avatar emotion loop.** Rem's `[emotion]` tag drives Live2D/VRM expression + body gesture +
  TTS exaggeration. An S2S model emits audio, not emotion tags → the avatar choreography wiring breaks.
- **Cascade is the right call for Rem** because each stage is independently swappable/tunable (the exact
  reason Pipecat-style cascades exist, entry 05). The latency gap is closeable with streaming +
  warm models (entry 04) WITHOUT discarding voice/brain/avatar.
- **Keep as a research watch-item, not a roadmap item.** Revisit only if (a) a voice-cloneable full-
  duplex S2S appears AND (b) it can emit avatar-drivable emotion/expression signals. Until both hold,
  Rem's cascade + streaming wins.

## Sources
- [S1] "Moshi: a speech-text foundation model for real-time dialogue" — arXiv 2410.00037 + kyutai-labs/moshi GitHub (160 ms theoretical / 200 ms practical, Mimi codec, Inner Monologue) — https://arxiv.org/abs/2410.00037
- [S2] Ry Walker — "Agentic Voice APIs Compared" (full-duplex S2S "still mostly research-grade") — https://rywalker.com/research/agentic-voice-apis

## Status notes
rejected = as a CORE replacement for Rem's stack. The full-duplex naturalness (overlap/backchannel) it
offers is instead pursued additively on the cascade via barge-in + smart-turn + backchannels
(entries 01, 03, 08).

## Related
[[rem/conversation_knowledge_db/sources/06-end-to-end-s2s-models-rejected]] [[model_comparison]] [[auto-3b5e62d6aa]] [[rem/conversation_knowledge_db/entries/05-full-duplex-stacks-pipecat-livekit]] [[09-rejected-llama32-vision-mllama]] [[01-semantic-turn-detection]] [[auto-105a4e3437]] [[NEXTROUND_clipsfinal_2026-06-28]]
