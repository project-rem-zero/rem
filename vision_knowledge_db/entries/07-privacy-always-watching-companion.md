---
title: Privacy for an Always-Watching Companion
project: rem
kb: vision
tags:
- consent
- on-device
- privacy
- redaction
- retention
---

# Privacy for an Always-Watching Companion

- **Category/Tags:** privacy | on-device, retention, consent, redaction
- **Status:** evaluate
- **Date:** 2026-06-27

## Summary
A companion that periodically looks at the user's screen and camera is, by design, surveillance-shaped. Rem's saving grace is that everything is local — but "local" is necessary, not sufficient. This entry sets the privacy bar and what Rem should log, redact, and forget.

## Key facts / findings
- **On-device = the foundational control:** if data never leaves the device there is no cloud transmission; this aligns with data-minimization and storage-limitation principles [S1]. Rem already meets this (all VLM/brain/TTS local; no cloud APIs) [internal: MEMORY/mekahime-tech-stack].
- Best-practice always-on patterns: process locally, **promptly delete** raw audio/frames, and give the user **user-controlled retention** [S2][S3].
- **Redaction:** redact PII *before* it enters longer-term storage (local PII scrubbing) — relevant because Rem's glance descriptions can contain on-screen text (passwords, messages, account info) via the VLM's OCR [S3].
- **Consent / transparency:** browser/meeting-assistant analyses are criticized for acting without transparent consent; an always-watching companion needs an explicit, obvious on/off and an indication when it's looking [S2][S3].
- Rem's glance loop already has a hard kill switch (`REM_GLANCE_ENABLED`) and fail-safe-silent default, and capture only happens when the user *shares* a screen/camera in the UI [internal: glance_gate.py].

## How it applies to Rem
- **Keep raw frames ephemeral:** the VLM describe should consume the frame in-memory and discard it; persist only the short text description, never the screenshot. (Confirm no frame is written to disk in the glance path.)
- **What gets logged today:** v1 glances do NOT persist to conversation history [internal: MEMORY/tools-radar] — privacy-friendly by accident; if we later persist, redact OCR'd secrets first.
- **Retention policy to define:** how long glance descriptions and any presence/face records live (suggest short rolling window for glances; face data = embeddings only, see face-id entry).
- **Visible "I'm looking" cue:** since capture is user-initiated (screen share) the consent surface exists, but an explicit avatar indicator when a glance fires would make it honest.
- This is the right ethical bar to match/beat MekaHime: same local-only stance, plus explicit redaction + retention we can state plainly to the user.

## Sources
- [S1] On-device AI (European Data Protection Supervisor) — https://www.edps.europa.eu/data-protection/technology-monitoring/techsonar/device-artificial-intelligence_en
- [S2] AI assistants always-on / consent concerns (EurekAlert) — https://www.eurekalert.org/news-releases/1094225
- [S3] Local PII redaction before AI ingestion (CamoText) — https://camotext.ai/

## Status notes
Evaluate -> should become policy. Open: confirm the glance path never persists raw frames; define explicit retention windows; add a visible looking-now cue.

## Related
[[07-privacy]] [[rem/facetime_companion_knowledge_db/INDEX]] [[rem/proactivity_knowledge_db/entries/08-companion-projects-proactivity-bar]] [[13-overwatch-ambient-awareness]] [[rem/memory_architecture_knowledge_db/entries/09-companion-memory-failure-modes]] [[rem/home_ai_knowledge_db/INDEX]] [[rem/proactivity_knowledge_db/entries/15-ambient-presence-driven-proactivity]] [[03-proactive-glance-loop]]
