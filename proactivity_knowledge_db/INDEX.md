---
title: Rem Proactivity Knowledge DB — INDEX
project: rem
kb: proactivity
---

# Rem Proactivity Knowledge DB — INDEX

Persistent knowledge base on **autonomous/proactive behavior** for Rem: the glance loop, lifestyle/context awareness, interruption timing/etiquette, agentic tool-use, initiative safety, and MekaHime's proactivity as the bar.

- **Host of record:** `ricksanchez` (headless Linux). DB lives at `~/work/proactivity_knowledge_db/`.
- **Browse copy (OneDrive):** `C:\Users\m808b\OneDrive\Desktop\Rem_Review\docs\proactivity_knowledge_db\`.
- **Queryable:** Qdrant collection `proactivity_kb` on rick (:6333), embedded with `nomic-embed-text` on l3e7. See `QUERY.md` to search / re-ingest.
- **Family:** part of Rem's per-component knowledge DBs (`emotion_knowledge_db`, `brain_testing_knowledge_db`, `vision_knowledge_db`, `memory_architecture_knowledge_db`, `persona_knowledge_db`, `conversation_knowledge_db`, `proactivity_knowledge_db`, `methodology_knowledge_db`, plus `voice_training_db` / `motion_research_db`).
- **Last updated:** 2026-06-27 (updated — added 1 entry: ambient/AV/live-call companion cross-link).

---

## Entries

01 [proactivity/verified] Proactive vs Reactive Agents — motivation-gated speaking beats turn-prediction (Inner Thoughts, 82% pref); proactivity helps as validation, hurts when pre-emptive.
02 [glance-loop/adopted] The Glance Loop — periodic perceive->decide->maybe-speak; rate-limit + scene-change + cooldown + fail-safe-to-silent. LIVE on Rem (REM_GLANCE_ENABLED=1).
03 [lifestyle/evaluate] Lifestyle & Context Awareness — time/calendar/app-focus/presence as proactivity fuel; Rem's lifestyle logger staged.
04 [proactivity/verified] Interruption Timing & Etiquette — interruptions cost ~25min recovery; defer to breakpoints; expected-value alerting (Horvitz).
05 [tool-use/evaluate] Agentic Tool-Use — ReAct Thought-Action-Observation loop; DO-vs-TALK routing; safe tools first (reminders/search/memory).
06 [agentic/verified] Autonomous Loops & Safety — bounded loops, permission scope, human-on-the-loop; Rem's gate already has the brakes.
07 [proactivity/evaluate] Memory-Driven Proactivity — episodic memory enables follow-ups/callbacks; mem0 store live, trigger not built.
08 [project/verified] Companion Projects — MekaHime is the bar (autonomous glance); AIRI/Neuro-sama/Replika/OLV survey.
09 [proactivity/rejected] Rejected: Maximal Initiative Firehose — every-cycle proactivity destroys trust; selectivity is the feature.
10 [proactivity/evaluate] Tuning Proactive Glance Cadence and Non-Visual Triggers for the Proactivity Gate — one motivation/expected-value gate fed by silence/time/calendar/focus/presence/memory, not just scene change
11 [proactivity/verified] OLV Proactive-Speak Internals + EV Trigger Design — OLV = frontend idle timer (idleSecondsToSpeak=5, allowProactiveSpeak=false) → ai-speak-signal → one prompt key, no WHETHER gate + skip_memory/skip_history footgun; design a motivation/expected-value gate (Inner Thoughts, Horvitz EVI) in front of it.
12 [lifestyle/adopted] Cross-Device Active-Presence Tracking + Proactive Output Routing - active-device + ntfy/OLV/toast routing.
13 [ambient-awareness/built-live] OVERWATCH - cross-device + office ambient awareness, surfaced only in-session.
14 [proactivity/evaluate] Jarvis/Cortana Home-AI Architecture - identify-him (InsightFace) -> read-activity (app+VLM fusion) -> active-mode state machine -> curiosity-on-wake (EV gate) -> phone FaceTime (Tailscale cert + cam-flip) + KDE Connect messaging; synthesis + decision brief.
15 [lifestyle/evaluate] Ambient / Presence-Driven Proactivity at Home - treat presence transitions (arrived/left/switched device) as candidate triggers feeding the same EV/motivation gate, not auto-speak; ambient design stays unobtrusive (companion: home_ai_knowledge_db)


---

## How this DB is structured / how to add
See `SCHEMA.md` for the entry template and full add procedure. In short: new topic -> new `entries/<slug>.md` from the template -> note important citations in `sources/` -> add a line above -> add an object to `MANIFEST.json` -> re-ingest (`QUERY.md`) -> refresh the OneDrive copy.

## Open questions / next research
1. (ANSWERED 2026-06-27 → entry 10) Cadence + non-visual triggers: keep 20s look as a perception tick, 120s cooldown as a floor, add a ~3-4/hr cap, fuse silence/time/calendar/focus/memory into one motivation gate; NEXT: real-usage A/B + a chattiness/selectivity metric to set the actual numbers.
2. Concrete design of the memory-driven follow-up trigger without feeling like surveillance.
3. Minimal safe tool set + DO-vs-TALK router for OLV's use_mcpp branch; confirmation/permission gating.
4. Does an Inner-Thoughts-style internal thought-stream + motivation score beat the Jaccard-diff gate enough to justify extra local LLM latency?
5. Long-session boredom/repetition: novelty/originality scoring to keep proactive remarks fresh without raising frequency.
6. Validate each non-visual trigger's individual lift before fusing all of them.

## Related
[[rem/brain_testing_knowledge_db/INDEX]] [[rem/emotion_knowledge_db/INDEX]] [[rem/home_ai_knowledge_db/INDEX]] [[rem/conversation_knowledge_db/INDEX]] [[rem/persona_knowledge_db/INDEX]] [[rem/memory_architecture_knowledge_db/INDEX]] [[rem/latency_knowledge_db/INDEX]] [[rem/methodology_knowledge_db/INDEX]]
