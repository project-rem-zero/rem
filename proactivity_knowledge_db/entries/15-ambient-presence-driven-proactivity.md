---
title: Ambient / Presence-Driven Proactivity at Home
project: rem
kb: proactivity
tags:
- ambient
- evi
- home-ai
- lifestyle
- multi-device
- presence
---

# Ambient / Presence-Driven Proactivity at Home

- **Category/Tags:** lifestyle | ambient, presence, home-ai, evi, multi-device
- **Status:** evaluate
- **Date:** 2026-06-27

## Summary
Most of Rem's proactivity triggers today are scene-change (vision) and time/idle. The home-AI literature points at a richer fuel source: presence and awareness across rooms/devices as the signal for WHEN to speak unprompted. The discipline is using presence to raise relevance while still gating on expected value so Rem stays calm-technology, not a motion-sensor that nags. This is the proactivity-side companion to the home_ai DB.

## Key facts / findings
- Ambient/presence platforms make "walk-up" behavior concrete: Amazon's Omnisense fuses camera, audio, ultrasound, Wi-Fi radar and Wi-Fi CSI so the assistant "recognizes when you walk up... greets you" and can trigger routines on recognizing a specific person [S1].
- Good ambient design is deliberately unobtrusive — tech should "blend into the background" and be "interested in people" before offering suggestions [S2] — i.e. presence raises candidacy, it does not force speech.
- The gate stays expected-value based: Horvitz models attention as a rare commodity and alerts only when net value (value of alerting now minus disruption cost) is positive; BusyBody learns personalized interruption cost from sensed context [S3].
- Inner Thoughts (CHI 2025) operationalizes this for an LLM: an intrinsic-motivation score (1-5 over 8 heuristics incl. urgency, expected impact, relevance) with a tunable threshold; preferred ~82% vs next-speaker baselines, turn-appropriateness p=2.4e-6 [S4].
- Cheap room "satellites" (Wyoming/ESP32, local wake word) can supply presence/voice events per room without a creepy always-streaming feel [S1].

## How it applies to Rem
- Rem already has the spine: cross-device active-presence routing (entry 12) and OVERWATCH ambient awareness injected only in-session (entry 13). The upgrade is to treat **presence transitions** (z arrived at a machine, walked away, switched devices) as candidate proactivity triggers feeding the same motivation/EV gate (entries 10/11), NOT as auto-speak events.
- Keep the brakes: presence raises a candidate's score; the EV/motivation threshold still decides WHETHER to speak, preventing the "motion-sensor firehose" failure mode (entry 09).
- Future fuel: Home Assistant / Wyoming room satellites would give per-room presence and far-field voice; gate any home-derived trigger behind the same expected-value check. Companion module: home_ai_knowledge_db (entries 09, 10).

## Sources
- [S1] Amazon Echo / Alexa+ ambient AI (Omnisense) — https://www.aboutamazon.com/news/devices/amazon-new-echo-devices-alexa-plus
- [S2] Google Design — Mastering Ambiance (ambient computing) — https://design.google/library/mastering-ambiance-ambient-computing
- [S3] Horvitz — Models of Attention in Computing and Communication — http://erichorvitz.com/cacm-attention.htm
- [S4] Proactive Conversational Agents with Inner Thoughts (CHI 2025) — https://arxiv.org/html/2501.00383

## Status notes
Evaluate: presence-as-trigger is a natural extension of the live presence spine, but each presence signal's individual lift should be validated before fusing (mirrors open question 6), and it must stay behind the EV gate.

## Related
[[rem/proactivity_knowledge_db/sources/15-ambient-presence-driven-proactivity]] [[rem/home_ai_knowledge_db/entries/10-proactive-not-annoying-design]] [[rem/home_ai_knowledge_db/entries/01-jarvis-cortana-ambient-pattern]] [[rem/proactivity_knowledge_db/entries/03-lifestyle-context-awareness]] [[rem/home_ai_knowledge_db/entries/09-ambient-computing-multi-device]] [[14-jarvis-home-ai-architecture]] [[03-proactive-glance-loop]] [[10-glance-cadence-nonvisual-triggers]]
