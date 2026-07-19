---
title: Rem Conversation Knowledge DB — INDEX
project: rem
kb: conversation
---

# Rem Conversation Knowledge DB — INDEX

Persistent knowledge base on **real-time spoken dialogue** for Rem: barge-in/interruption, VAD (silero), turn-taking/endpointing, the streaming STT->LLM->TTS latency budget, full-duplex stacks, and what OLV/Pipecat/LiveKit/MekaHime do.

- **Host of record:** `ricksanchez` (headless Linux). DB lives at `~/work/conversation_knowledge_db/`.
- **Browse copy (OneDrive):** `C:\Users\m808b\OneDrive\Desktop\Rem_Review\docs\conversation_knowledge_db\`.
- **Queryable:** Qdrant collection `conversation_kb` on rick (:6333), embedded with `nomic-embed-text` on l3e7. See `QUERY.md` to search / re-ingest.
- **Family:** part of Rem's per-component knowledge DBs (`emotion_knowledge_db`, `brain_testing_knowledge_db`, `vision_knowledge_db`, `memory_architecture_knowledge_db`, `persona_knowledge_db`, `conversation_knowledge_db`, `proactivity_knowledge_db`, `methodology_knowledge_db`, plus `voice_training_db` / `motion_research_db`).
- **Last updated:** 2026-06-28 (added entry 14 — T3 LANE1 brain control-plane fix, live).

---

## Entries

01 [barge-in] Barge-in / Interruption Handling (and Echo Cancellation) — verified — OLV native barge-in confirmed+live; AEC/ducking vs double-talk
02 [vad] VAD Models — Silero vs WebRTC vs TEN, and Rem's Live Tuning — verified — Silero live (prob 0.4, misses 24); TEN VAD = evaluate upgrade
03 [turn-taking] Turn-Taking & Endpointing — evaluate — Pipecat smart-turn semantic EOU (12-31 ms GPU); Rem is VAD-only today
04 [latency] Voice-to-Voice Latency Budget (Sub-800 ms) — verified — 800 ms allocation; streaming -300-600 ms; Rem measured + warm-model fix
05 [full-duplex] Full-Duplex / Real-Time Conversation Stacks — evaluate — Pipecat/LiveKit/Realtime patterns; don't replace OLV
06 [full-duplex] End-to-End S2S (Moshi/Ultravox) as Rem core — REJECTED — loses voice/brain/avatar; cascade is right for Rem
07 [latency] Streaming TTS for Low First-Chunk Latency — adopted — Chatterbox streaming ~472 ms first chunk, live
08 [turn-taking] Backchanneling, Fillers, Overlap — evaluate — Tier-1 filler prompting now; true overlap needs full-duplex
09 [project] What Companion Projects Do — verified — MekaHime/Neuro-sama/OLV bar; warm+stream+barge-in recipe
10 [internal] Rem's Live Conversation Stack — adopted — ground-truth conf.yaml: STT/VAD/barge-in/TTS/brain
11 [barge-in] Stopping Self-Barge-In on Open-Mic Speakers: AEC vs Ducking for Voice Companions — evaluate — keep the mic from hearing Rem's own TTS through speakers
12 [turn-taking] Pipecat & LiveKit Agents — Turn-Taking / Barge-In Implementation Patterns — evaluate — concrete VADParams/endpointing/interruption defaults + smart-turn vs turn-detector models for the OLV upgrade path
13 [full-duplex] Audio+Video Call Modality: Coordinating Live Vision With the Voice Turn Loop — evaluate — add the phone camera as a parallel ~1 fps channel injected between turns; never let a VLM describe gate first-audio; barge-in stays the call signal (companion: facetime_companion_kb)
14 [internal] Brain Control-Plane Fix: Tool-Gating + Brevity + Context-Cap + Recall (T3 LANE1) — adopted — LIVE 2026-06-28: use_mcpp:false kills web-search in voice (AR-15 fix), penalties+600-tok backstop, 24-msg history cap, mem0 recall confirmed, reply-text persisted; lifecycle overhaul in BRAIN_TURN_LIFECYCLE_PLAN.md


---

## How this DB is structured / how to add
See `SCHEMA.md` for the entry template and full add procedure. In short: new topic -> new `entries/<slug>.md` from the template -> note important citations in `sources/` -> add a line above -> add an object to `MANIFEST.json` -> re-ingest (`QUERY.md`) -> refresh the OneDrive copy.

## Open questions / next research
1. (ANSWERED 2026-06-27 → entry 11) AEC without headphones: browser echoCancellation + same-device playback + echo-aware gating, native AEC3 only if it leaks; NEXT: verify Chrome's AEC reference path empirically + benchmark livekit.rtc.apm latency vs the 800ms budget.
2. Smart-turn integration point: where in OLV's audio path would Pipecat smart-turn-v3 slot in, and the measured cut-off improvement.
3. Clause-level TTS firing: does OLV split LLM output at clause boundaries; what Chatterbox chunk_size; the next first-audio win.
4. STT on CPU: would moving faster-whisper to the 3090 cut the 150-300ms STT slice, or is it irrelevant once pipelined?
5. TEN VAD real delta vs Silero end-of-speech lag, measured on-hardware (vendor claims unverified).
6. Tier-1 filler prompting: does a short acknowledgement to mask LLM TTFT feel better, or clash with the whiplash persona?

## Related
[[rem/latency_knowledge_db/INDEX]] [[rem/brain_testing_knowledge_db/INDEX]] [[rem/memory_architecture_knowledge_db/INDEX]] [[rem/persona_knowledge_db/INDEX]] [[rem/proactivity_knowledge_db/INDEX]] [[rem/home_ai_knowledge_db/INDEX]] [[rem/facetime_companion_knowledge_db/INDEX]] [[rem/emotion_knowledge_db/INDEX]]
