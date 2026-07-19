---
title: How Comparable Companions Do Vision
project: rem
kb: vision
tags:
- airi
- mekahime
- neuro-sama
- open-llm-vtuber
- project
---

# How Comparable Companions Do Vision

- **Category/Tags:** project | neuro-sama, open-llm-vtuber, mekahime, airi
- **Status:** verified
- **Date:** 2026-06-27

## Summary
Benchmarking Rem's vision against the field: Neuro-sama, Open-LLM-VTuber, Amica/AIRI, and MekaHime/Amika. The pattern is consistent — separate the *seeing* from the *talking*, and gate proactive comments — which is exactly Rem's two-stage design.

## Key facts / findings
- **Neuro-sama:** uses **separate, task-specific CV game agents** that run in parallel with the chat LLM (not one big VLM). Game vision is tiny/structured — e.g. **80x60 grayscale** frames into an RL net for osu!; Minecraft pattern recognition — converting on-screen state to structured text the brain consumes [S1][S2]. Lesson: don't make one VLM do everything; specialized cheap perception beats a giant model per task.
- **Open-LLM-VTuber (Rem's stack):** native **camera + screen + screenshot** vision and a configurable **proactive-speak** prompt; runs fully local with Live2D, voice interruption, multi-tool calling [S3]. Community is exploring OmniParser for structured screen understanding [S3].
- **AIRI / Amica:** open-source "build your own Neuro-sama" companions with voice + vision + memory; the differentiators among them are latency, proactivity, and personality, not raw model access [S4].
- **MekaHime/Amika:** local-only, vision is "eyes" that see screen/camera and react in character (e.g. roasting a Minecraft build); two-stage see->react with *deliberately fallible* vision so the comedy comes from persona, on 3×RTX 5090 [internal: MEMORY/mekahime-tech-stack].

## How it applies to Rem
- **Rem already matches the architectural bar:** two-stage see->react (qwen2.5vl describes accurately, qwen3:14b reacts in persona), local-only, on OLV — the same category as MekaHime/AIRI [internal: MEMORY/mekahime-tech-stack].
- **Where Rem can exceed:** accurate low-temp sight (we improved on MekaHime's intentionally-imperfect vision) + the precision-first Rem-vs-Ram character matcher (most projects have no self-recognition) [internal: ~/rem_likeness].
- **Borrow from Neuro-sama:** add cheap specialized perception primitives (pHash gate, Florence-2 OCR/boxes, person-present check) as parallel signals feeding the brain, rather than scaling the one VLM.
- **Gap to close:** proactivity polish (cadence tuning) + persisting glances to memory + lifestyle-data hooks — the behavioral layer, now that capture and gating are live.

## Sources
- [S1] The Truth About Neuro-sama's AI — https://futureaiblog.com/the-truth-about-neuro-samas-ai/
- [S2] Neuro-sama — Grokipedia — https://grokipedia.com/page/Neuro-sama
- [S3] Open-LLM-VTuber (GitHub) — https://github.com/Open-LLM-VTuber/Open-LLM-VTuber
- [S4] AIRI: Building Your Own AI VTuber Like Neuro-sama — https://explainx.ai/blog/airi-ai-vtuber-neuro-sama-guide-2026

## Status notes
Verified externally + internal stack facts. Confidence high. Neuro-sama's exact current vision internals are partly community-reported, not official.

## Related
[[08-comparable-projects]] [[rem/proactivity_knowledge_db/entries/08-companion-projects-proactivity-bar]] [[01-local-vlms-qwen25vl-family]] [[rem/conversation_knowledge_db/entries/09-companion-projects-conversation-bar]] [[08-companion-projects-emotion-handling]] [[03-proactive-glance-loop]] [[rem/persona_knowledge_db/entries/auto-d5854b1a58]] [[rem/latency_knowledge_db/entries/auto-d5854b1a58]]
