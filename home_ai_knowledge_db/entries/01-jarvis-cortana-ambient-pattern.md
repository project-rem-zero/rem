---
title: Jarvis/Cortana-style ambient assistant pattern
project: rem
kb: home_ai
tags:
- ambient
- context-awareness
- home-ai
- persona
- proactivity
---

# Jarvis/Cortana-style ambient assistant pattern

- **Category/Tags:** home-ai | ambient, proactivity, persona, context-awareness
- **Status:** verified
- **Date:** 2026-06-27

## Summary
The "Jarvis/Cortana" pattern is the popular ideal of an always-on, persona-driven AI that quietly watches over your home and devices, holds context, and speaks up when useful. It is a *design pattern*, not a shippable product: real fictional namesakes inspire many homebrew builds, but no off-the-shelf system delivers the whole fantasy. It matters for Rem because Rem is explicitly an attempt to realize this pattern responsibly with local models and privacy bounds.

## Key facts / findings
- The conceptual roots are ubiquitous/calm computing: Mark Weiser coined "ubiquitous computing" (~1988, Xerox PARC) and argued the best technology "disappears" and recedes into the background rather than demanding attention [S1].
- Modern framing calls this "ambient agents": context-aware systems that are continuous (not episodic), environmental (not device-bound), proactive (act when signal thresholds are met), and multimodal (vision/audio/location/logs) — explicitly contrasted with reactive command-and-response assistants [S2].
- The recommended guard against annoyance is threshold-gated action: intervene only "when a combination of signals exceeds a threshold," not on a constant interruption loop [S2].
- Real homebrew "JARVIS" builds are common but reveal the gaps. One weekend build (Raspberry Pi + Home Assistant + USB speakerphone + OpenAI) got lights/scenes working but hit a hard wall: "you can talk to Home Assistant to actually change things... or you can talk to OpenAI and have a conversation, but OpenAI can't manipulate anything in your home," plus heavy setup friction "not for the average person" [S3].
- A more advanced open-source "jarvis" leans into persona + continuity: talk "as if Jarvis is a third person in the room," 100% local/offline, never-forgets memory via a self-organizing knowledge graph, location/time awareness, screenshot OCR, and many tool integrations [S4]. This shows the pattern's four pillars: ambient awareness, proactivity, persona, continuity.

## How it applies to Rem
- Rem already implements the core pillars the homebrew builds chase. Ambient awareness = OVERWATCH (5-min screenshot/webcam beacons described by a central VLM on l3e7). Proactivity = the glance loop (periodic perceive->decide->maybe-speak, rate-limited and scene-change gated). Persona = qwen3:14b witty "made by z" character on OLV's 3D VRM avatar. Continuity = mem0 + Qdrant long-term memory.
- Adopt the threshold/expected-value framing [S2] directly into Rem's motivation gate (Inner Thoughts / Horvitz EVI) so proactivity stays calm-technology, not nagging.
- Rem already solves the "can converse but can't act" gap [S3] via tool/device routing and cross-device active-presence — keep that as a differentiator.
- Honest gap: the fictional "runs the whole house seamlessly" promise is unmet anywhere; treat it as direction, not spec. Bias toward privacy bounds (awareness injected only during voice sessions) over maximal ambience.

## Sources
- [S1] Ubiquitous computing (Mark Weiser, calm technology) — https://en.wikipedia.org/wiki/Ubiquitous_computing
- [S2] Ambient Agents: The Next Frontier in Context-Aware AI — https://www.digitalocean.com/community/tutorials/ambient-agents-context-aware-ai
- [S3] I Made Myself a JARVIS Over the Weekend — https://c33tech.com/blog/2024/01/i_made_myself_a_jarvis_over_the_weekend/
- [S4] isair/jarvis (open-source local assistant) — https://github.com/isair/jarvis

## Status notes
Pattern facts are verified; the "complete Jarvis" remains aspirational. Confidence high on pillars, medium on which proactivity threshold tuning feels best — needs live testing.

## Related
[[rem/home_ai_knowledge_db/sources/01-jarvis-cortana-ambient-pattern]] [[14-jarvis-home-ai-architecture]] [[rem/proactivity_knowledge_db/entries/15-ambient-presence-driven-proactivity]] [[rem/home_ai_knowledge_db/INDEX]] [[rem/home_ai_knowledge_db/entries/09-ambient-computing-multi-device]] [[rem/home_ai_knowledge_db/entries/10-proactive-not-annoying-design]] [[rem/proactivity_knowledge_db/sources/15-ambient-presence-driven-proactivity]] [[rem/home_ai_knowledge_db/entries/08-neuro-sama-always-on-presence]]
