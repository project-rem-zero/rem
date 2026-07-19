---
title: 'What Companion Projects Do: MekaHime Is the Bar (Neuro-sama / AIRI / OLV /
  Replika)'
project: rem
kb: proactivity
tags:
- airi
- benchmarking
- mekahime
- neuro-sama
- open-llm-vtuber
- project
- replika
---

# What Companion Projects Do: MekaHime Is the Bar (Neuro-sama / AIRI / OLV / Replika)

- **Category/Tags:** project | mekahime, neuro-sama, airi, replika, open-llm-vtuber, benchmarking
- **Status:** verified
- **Date:** 2026-06-27

## Summary
Survey of how shipping/visible companions handle proactivity, to set Rem's target. MekaHime/Amika is the explicit bar: unprompted screen reactions are her #1 differentiator. Neuro-sama (closed) and its open clone AIRI show fully-autonomous "lives on your screen" behavior — talking, playing games, reacting in real time. Replika is the mass-market proactive-messaging reference. Open-LLM-VTuber (Rem's own stack) ships the proactive primitives natively.

## Key facts / findings
- **MekaHime/Amika (the bar):** local-only, custom dynamic-prompting brain, sub-800ms voice; vision "eyes" see screen/camera and react in character (e.g. roasting a Minecraft build). Her proactive *autonomous glance* (unprompted screen comments) is the headline differentiator Rem was missing [internal: MEMORY/mekahime-tech-stack].
- **Neuro-sama (closed):** autonomous AI VTuber that talks, plays games, and interacts with chat live — the cultural benchmark all the open projects chase [S3].
- **AIRI (open, self-hosted "own your Neuro-sama"):** described as a digital companion that *lives on your screen* — real-time voice, plays Minecraft/Factorio, reacts to game state, auto-blink/eye-tracking/idle animation, remembers past conversations, runs on local LLMs (Ollama/vLLM) and drives games via tools [S1][S2]. Proactivity = continuous environmental monitoring + autonomous action, not just chat.
- **Replika (mass-market):** proactive check-ins, follows up, "shows up at the right moments," reaches out during lulls, app integrations for context [S4] (see entry 07).
- **Open-LLM-VTuber (Rem's stack):** ships a `ProactiveSpeakProvider` + `idle_timeout` + proactive-speak prompt natively; it already captures the shared screen each idle cycle. The proactivity primitive existed in Rem's stack before she used it [internal: rick OLV].

## How it applies to Rem
- Rem now matches MekaHime's headline move: the autonomous glance loop is LIVE (entry 02), two-stage sees->reacts via qwen2.5vl + qwen3:14b persona [internal: MEMORY/mekahime-tech-stack].
- Gaps to AIRI-tier autonomy: tool/game agency (entry 05) and richer environmental monitoring beyond the screen image (entry 03). Rem deliberately uses *accurate* low-temp vision (improved on MekaHime's intentionally-fallible sight; wit comes from persona).
- Replika is the model for memory-driven check-ins and "reach out during lulls" (entry 07) — but note the cautionary literature on AI-companion over-attachment/dark-patterns; keep Rem's proactivity warm but not manipulative.
- Don't trust headline benchmark/latency claims uncritically — prior deep research refuted specific memory-benchmark numbers; choose on architecture fit [internal: MEMORY/companion-arch-research].

## Sources
- [S1] AIRI (GitHub, moeru-ai) — https://github.com/moeru-ai/airi
- [S2] awesome-ai-vtubers (proj-airi curated list) — https://github.com/proj-airi/awesome-ai-vtubers
- [S3] AIRI docs: About Neuro-sama — https://airi.moeru.ai/docs/en/docs/overview/about-neuro-sama
- [S4] What is Replika? (proactive check-ins / follow-up) — https://help.replika.com/hc/en-us/articles/115001070951-What-is-Replika
- [internal: MEMORY/mekahime-tech-stack] — Amika stack + glance loop = her #1 differentiator
- [internal: MEMORY/companion-arch-research] — OLV native proactivity; benchmark claims refuted

## Status notes
Verified. MekaHime specifics are sourced to prior internal research (her own X) rather than re-fetched here. AIRI/Replika capabilities verified via their own docs/repos.

## Related
[[rem/conversation_knowledge_db/entries/09-companion-projects-conversation-bar]] [[rem/proactivity_knowledge_db/sources/08-companion-projects-proactivity-bar]] [[08-comparable-projects-vision]] [[rem/conversation_knowledge_db/sources/09-companion-projects-conversation-bar]] [[08-comparable-projects]] [[08-companion-projects-emotion-handling]] [[07-mekahime-amika-emotion-model]] [[rem/home_ai_knowledge_db/entries/08-neuro-sama-always-on-presence]]
