---
title: Rem Home AI Knowledge DB — INDEX
project: rem
kb: home_ai
---

# Rem Home AI Knowledge DB — INDEX

Persistent knowledge base on **ambient / always-on home AI** for Rem: the Jarvis/Cortana pattern, Home Assistant + LLM voice, open voice/agent projects, always-on presence (Neuro-sama), multi-device/ambient computing, and proactive-but-not-annoying design.

- **Host of record:** `ricksanchez` (headless Linux). DB lives at `~/work/home_ai_knowledge_db/`.
- **Browse copy (OneDrive):** `C:\Users\m808b\OneDrive\Desktop\Rem_Review\docs\home_ai_knowledge_db\`.
- **Queryable:** Qdrant collection `home_ai_kb` on rick (:6333), embedded with `nomic-embed-text` on l3e7. See `QUERY.md` to search / re-ingest.
- **Family:** part of Rem's per-component knowledge DBs (`emotion_knowledge_db`, `brain_testing_knowledge_db`, `vision_knowledge_db`, `memory_architecture_knowledge_db`, `persona_knowledge_db`, `conversation_knowledge_db`, `proactivity_knowledge_db`, `methodology_knowledge_db`, `facetime_companion_knowledge_db`, plus `voice_training_db` / `motion_research_db`).
- **Last updated:** 2026-06-27 (created — 10 entries).

---

## Entries

01 [home-ai/verified] Jarvis/Cortana-style ambient assistant pattern — the always-on persona that watches over devices; four pillars (ambient awareness, proactivity, persona, continuity); threshold-gated to avoid nagging. Rem already has all four.
02 [voice-assistant/verified] Home Assistant Assist + LLM voice — the leading open local voice stack (wake->STT->LLM agent->TTS over Wyoming); Ollama as conversation agent; Voice PE (~$59) room hardware. The fix for Rem's IoT-control gap.
03 [project/verified] Leon — self-hosted assistant (2.0 LLM-first rewrite); Skills->Actions->Tools taxonomy worth borrowing; rejected as a foundation (OLV is ahead).
04 [voice-assistant/verified] Rhasspy + Wyoming — fully-offline toolkit + the JSONL/PCM protocol behind HA satellites; l3e7 could host Wyoming STT/TTS for room satellites. Rhasspy v3 archived; Wyoming is live.
05 [project/evaluate] Willow + WIS — ESP32-S3 far-field voice (~$50), 500ms claim, WIS Whisper STT ~140ms on a 4090; upstream stalled (last release Feb 2025) — hardware/inspiration only.
06 [agentic/evaluate] Open Interpreter + 01 — "AI that operates your machine"; now a Rust sandboxed coding agent; gated tool-use path for Rem, but never raw exec() on the fleet.
07 [agentic/evaluate] AutoGPT / agentic in the home — the plan->act->observe loop; reject unbounded autonomy, borrow orchestration (step budgets, cost ceilings, observe-then-confirm). Rem's bounded glance loop is the correct model.
08 [presence/verified] Neuro-sama always-on presence — real proof persistent presence + persona + autonomous speech works at scale; "always-on without annoying" = have something to do + low latency + strict gate.
09 [ambient/verified] Multi-device orchestration / ambient computing — follow-me presence routing, Omnisense-style sensing, Matter, Wyoming room satellites. Rem already does cross-device presence routing over Tailscale.
10 [home-ai/verified] Proactive-but-not-annoying design — Horvitz EVI (net value of alerting, BusyBody) + Inner Thoughts motivation gate (preferred ~82%, turn-appropriateness p=2.4e-6). The theory behind Rem's proactivity gate.

---

## How this DB is structured / how to add
See `SCHEMA.md` for the entry template and full add procedure. In short: new topic -> new `entries/<slug>.md` from the template -> note important citations in `sources/` -> add a line above -> add an object to `MANIFEST.json` -> re-ingest (`QUERY.md`) -> refresh the OneDrive copy.

## Open questions / next research
1. Concrete HA integration plan: run HA on the laptop/Pi, register qwen3:14b (l3e7 Ollama) as the conversation agent over Tailscale, expose a minimal safe entity set — measure added latency.
2. Voice satellites: is a Wyoming/ESP32 room mic worth it vs the browser, and how does satellite audio feed the glance loop / OVERWATCH without a creepy always-listening feel?
3. Gated tool-use for Rem: minimal sandboxed skill (read-only file lookup) on l3e7 with allowlist + per-action confirmation, before any write/exec.
4. Translate Horvitz net-value-of-alerting + Inner Thoughts motivation score into actual numbers for Rem's EV gate; A/B against the current rate-limited glance loop.
5. Does Matter/home-device control belong in Rem at all, or stay a "talk to HA" boundary to avoid scope creep?

## Related
[[rem/memory_architecture_knowledge_db/INDEX]] [[rem/proactivity_knowledge_db/INDEX]] [[rem/facetime_companion_knowledge_db/INDEX]] [[rem/conversation_knowledge_db/INDEX]] [[rem/emotion_knowledge_db/INDEX]] [[rem/persona_knowledge_db/INDEX]] [[rem/brain_testing_knowledge_db/INDEX]] [[rem/vision_knowledge_db/INDEX]]
