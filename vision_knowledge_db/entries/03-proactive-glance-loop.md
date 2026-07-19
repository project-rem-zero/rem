---
title: Proactive Screen/Camera "Glance Loop"
project: rem
kb: vision
tags:
- autonomy
- cadence
- glance-loop
- latency
- proactive
---

# Proactive Screen/Camera "Glance Loop"

- **Category/Tags:** glance-loop | proactive, cadence, latency, autonomy
- **Status:** adopted
- **Date:** 2026-06-27

## Summary
The single biggest differentiator of top companions (MekaHime/Amika, Neuro-sama) is *unprompted* vision: the AI looks at your screen/camera on its own and comments. This entry covers the proactive "glance loop" design — capture cadence, what triggers a comment, and Rem's now-live implementation.

## Key facts / findings
- Open-LLM-VTuber natively supports **camera + screen + screenshot vision** and a configurable **"proactive speak"** prompt that lets the AI initiate based on settings [S1].
- OLV's `ProactiveSpeakProvider` already captures the shared screen each idle cycle and forwards the frame; the missing piece was a behavior gate, not capture plumbing [internal: MEMORY/tools-radar].
- Research framing (ProAgent): effective proactive agents use **on-demand tiered perception** — continuously sense, but escalate to expensive reasoning only when context warrants; CoT fusion of visual + persona context improved proactivity prediction by **+33.4%** [S2].
- Cost/latency budget for Rem: each glance describe = **~1-3s** qwen2.5vl call on the 3090 [internal: MEMORY/tools-radar]; running it every idle cycle is spammy and wasteful — hence rate limits + scene-change gating.
- Cloud reference point (not adopted): Gemini Multimodal Live API does sub-second streaming of camera/screen/audio — the bar for "feels live," but cloud-only [S3].

## How it applies to Rem
- **LIVE as of 2026-06-27.** Staged at `~/ai-character/staged/vision_glance/`, gone live (backup `backup_golive_20260627_073553`, plus a keep-alive conf backup). The gate `glance_gate.py` enforces: **MIN_GLANCE_INTERVAL ~20s** (how often the VLM is bothered), **COMMENT_COOLDOWN ~120s** (how often Rem actually speaks), **FORCE_COOLDOWN ~30s** floor even on big changes, single switch `REM_GLANCE_ENABLED`. Fail-safe = stay silent [internal: ~/ai-character/staged/vision_glance/glance_gate.py].
- Two-stage method (sees -> reacts): VLM describes accurately at low temp; the wit/savagery comes from the qwen3:14b persona, not from a fallible VLM. This deliberately improves on MekaHime's intentionally-imperfect sight.
- Next: persist glances to conversation history (v1 does not), and add lifestyle-data hooks (screen-time) so the nag has fuel.

## Sources
- [S1] Open-LLM-VTuber (GitHub) — https://github.com/Open-LLM-VTuber/Open-LLM-VTuber
- [S2] ProAgent: Proactive LLM Agents via Sensory Contexts — https://www.emergentmind.com/papers/2512.06721
- [S3] Google Private AI Compute / Multimodal Live (context) — https://blog.google/innovation-and-ai/products/google-private-ai-compute/

## Status notes
Adopted/live. Confidence high (verified staged + live backups). Open: does the 20s/120s cadence feel right to the user, or too chatty/too quiet? Needs live tuning.

## Related
[[03-proactive-and-olv]] [[10-glance-cadence-nonvisual-triggers]] [[rem/proactivity_knowledge_db/sources/02-glance-loop-perceive-decide-speak]] [[rem/proactivity_knowledge_db/entries/02-glance-loop-perceive-decide-speak]] [[08-comparable-projects-vision]] [[rem/proactivity_knowledge_db/entries/08-companion-projects-proactivity-bar]] [[11-olv-proactive-speak-and-ev-trigger]] [[rem/proactivity_knowledge_db/entries/15-ambient-presence-driven-proactivity]]
