---
title: Sources — Turn-Taking & Endpointing (Smart Turn)
project: rem
kb: conversation
---

# Sources — Turn-Taking & Endpointing (Smart Turn)

- [S1] pipecat-ai/smart-turn-v2 & smart-turn-v3 — Hugging Face — https://huggingface.co/pipecat-ai/smart-turn-v2
  - Waveform semantic VAD; output prob ≥ 0.5 = turn complete; ONNX local/offline; v3 further compacted.
- [S2] Daily.co — Smart Turn v2: faster inference and 13 new languages — https://www.daily.co/blog/smart-turn-v2-faster-inference-and-13-new-languages-for-voice-ai/
  - Latency: 12.5 ms (L40S), 19.1 ms (A100), 30.8 ms (L4), 74.5 ms (T4), 410 ms CPU; ~99% EN acc; 360 MB; trained on fillers (um/hmm); works alongside VAD.
- [S3] A Hierarchical End-of-Turn Model with Primary Speaker Segmentation — arXiv — https://arxiv.org/html/2603.13379v1
  - 2025-2026 research frontier for end-of-turn detection.
- [internal] MEMORY/companion-arch-research.md — fixed 800 ms timeout adds ~1 s; VAD-only endpointing limitation.

## Related
[[rem/conversation_knowledge_db/entries/03-turn-taking-endpointing-smart-turn]] [[rem/facetime_companion_knowledge_db/sources/04-pipecat-realtime-agent-pipeline]] [[12-pipecat-livekit-turn-barge-in-impl]] [[auto-cf8f9f3de7]] [[rem/conversation_knowledge_db/sources/02-vad-models-silero-ten-webrtc]] [[rem/facetime_companion_knowledge_db/sources/01-ai-video-call-ux-pattern]] [[auto-20a26cc933]] [[01-semantic-turn-detection]]
