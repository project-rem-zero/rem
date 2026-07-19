---
title: 'Lifestyle & Context Awareness: Turning Situation Into Well-Timed Remarks'
project: rem
kb: proactivity
tags:
- activity-recognition
- app-focus
- context-aware
- lifestyle
- presence
- time-of-day
---

# Lifestyle & Context Awareness: Turning Situation Into Well-Timed Remarks

- **Category/Tags:** lifestyle | context-aware, activity-recognition, presence, time-of-day, app-focus
- **Status:** evaluate
- **Date:** 2026-06-27

## Summary
Proactivity is only as good as its situational input. Context-aware computing supplies the "when/what" signals a companion needs: time-of-day, calendar, the app/window in focus, activity (typing vs idle vs away), presence/absence, and ambient cues. The literature treats these as a feature vector feeding a model that anticipates needs and picks low-burden moments. For Rem, this is what fuels the Amika-style lifestyle nag and lets a comment land *because of context*, not just because pixels changed.

## Key facts / findings
- Context is conventionally decomposed into **physical** (lighting, noise), **user** (profile, location, people nearby), and **time** (time of day/week/season) context [S1][S2].
- **Presence/availability can be forecast** from proximal activity context + time-of-day + day-of-week + calendar items (Horvitz "Coordinates"): the system predicts *when* a user will return / be available, which is exactly the signal for "should I speak now or wait" [S3].
- **Context-aware delivery measurably reduces the perceived burden** of interruptions vs random timing (CHI 2005) [S4].
- Activity recognition can detect postural/ambulatory transitions in real time; "salient recent transitions among landmark states" are strong availability predictors [S3][S2].
- Practical companion signals are cheap on a PC: foreground window title, idle time (last-input), clock, calendar — no wearables needed.

## How it applies to Rem
- Rem already has a STAGED lifestyle screen-time logger on l3e7 (`C:\rem\lifestyle\`): samples `GetForegroundWindow` every 20s with `GetLastInputInfo` idle-guard, emits an Amika-style nag line ("Today so far: 4.1h browser, mostly youtube...") pulled over HTTP into her prompt [internal: MEMORY/tools-radar]. This is the lifestyle-context feed; awaiting go-live.
- Add time-of-day register switches (morning greeting, late-night "go to bed" nag) and app-in-focus awareness so a glance comment is grounded in *what she's actually doing*, not just the screen image.
- `ActivityWatch` (local REST API, per-URL/AFK data) is the heavier upgrade path if per-site breakdowns are wanted [internal: MEMORY/tools-radar].
- Feed presence/idle state into the glance gate's cooldowns: when the user is away or deep-focused, suppress; when they just returned (a landmark transition), that's a good moment to speak.

## Sources
- [S1] Context-Aware Computing overview (ScienceDirect Topics) — https://www.sciencedirect.com/topics/computer-science/context-aware-computing
- [S2] Architectures for Activity Recognition and Context-Aware Computing — https://www.researchgate.net/publication/292448266_Architectures_for_Activity_Recognition_and_Context-Aware_Computing
- [S3] Coordinates: Probabilistic Forecasting of Presence and Availability (Horvitz et al.) — https://arxiv.org/pdf/1301.0573
- [S4] Using context-aware computing to reduce the perceived burden of interruptions (CHI 2005) — https://dl.acm.org/doi/10.1145/1054972.1055100
- [internal: MEMORY/tools-radar] — lifestyle screen-time logger (staged) + ActivityWatch (evaluate)

## Status notes
EVALUATE — logger is built/tested but not yet feeding Rem live. The context signals are cheap; the design work is mapping context -> register/cadence without becoming naggy (see entries 01, 04).

## Related
[[rem/proactivity_knowledge_db/sources/03-lifestyle-context-awareness]] [[rem/proactivity_knowledge_db/entries/15-ambient-presence-driven-proactivity]] [[rem/home_ai_knowledge_db/entries/10-proactive-not-annoying-design]] [[rem/proactivity_knowledge_db/sources/15-ambient-presence-driven-proactivity]] [[rem/proactivity_knowledge_db/entries/07-memory-driven-proactivity]] [[10-glance-cadence-nonvisual-triggers]] [[rem/home_ai_knowledge_db/entries/01-jarvis-cortana-ambient-pattern]] [[rem/proactivity_knowledge_db/entries/01-proactive-vs-reactive-agents]]
