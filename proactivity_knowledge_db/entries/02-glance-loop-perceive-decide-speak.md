---
title: 'The Glance Loop: Background Perceive -> Decide -> (Maybe) Speak'
project: rem
kb: proactivity
tags:
- cadence
- debouncing
- glance-loop
- idle-loop
- salience
- scene-change
---

# The Glance Loop: Background Perceive -> Decide -> (Maybe) Speak

- **Category/Tags:** glance-loop | idle-loop, salience, debouncing, scene-change, cadence
- **Status:** adopted
- **Date:** 2026-06-27

## Summary
The glance loop is a background timer that periodically *perceives* (screen/camera/clock), turns the perception into a small factual description, and runs a gate that decides whether the moment is worth a comment. The hard problem is not perceiving — it is the *not-too-chatty* control: rate-limit the expensive perception, detect whether anything meaningfully changed, and enforce a cooldown so the companion comments occasionally, not every cycle. Rem already runs this live.

## Key facts / findings
- The architectural pattern: a cheap pre-check ("am I even due to look?") guards the expensive VLM/perception call, then a post-perception gate decides comment-vs-silent. This protects the GPU and prevents a firehose [internal: rick ~/ai-character/staged/vision_glance/glance_gate.py].
- **Salience/trigger scoring** in the research uses similarity weighted by importance and temporal decay; *longer silence raises the urge to speak* (accumulated desire to maintain presence) [S1].
- Rem's live gate uses three tunable controls: `MIN_INTERVAL` (look at most every 20s), `COMMENT_COOLDOWN` (speak at most every 120s if scene unchanged), `FORCE_COOLDOWN` (30s floor even on a big change), plus a Jaccard text-diff `CHANGE_THRESHOLD` (0.45) over stop-word-filtered VLM description tokens [internal: glance_gate.py].
- A "big scene change overrides the quiet cooldown" rule lets her react fast to genuinely new things while staying quiet during steady work — the same idea as breakpoint-aware interruption (entry 04).
- Fail-safe to *silent*: empty/failed description -> stay quiet. Single global kill switch `REM_GLANCE_ENABLED` [internal: glance_gate.py].
- LIVE STATUS (verified read-only 2026-06-27): glance gate is imported and wired into OLV `conversations/conversation_handler.py`, the systemd drop-in `/etc/systemd/system/rem-avatar.service.d/vision.conf` sets `REM_GLANCE_ENABLED=1`, and `rem-avatar` is active. OLV's own `ProactiveSpeakProvider` already captures the shared screen each idle cycle (conf `idle_timeout: 15`) — the gate just makes it well-behaved [internal: rick OLV].

## How it applies to Rem
- This IS Rem's proactivity backbone. The behavior layer was the only gap; it is now live. Perception = qwen2.5vl:7b on l3e7's 3090 (~1-3s/glance), reaction = qwen3:14b in persona [internal: MEMORY/mekahime-tech-stack].
- Tuning levers are all env vars (no code edit): widen `COMMENT_COOLDOWN` if she's chatty, lower `CHANGE_THRESHOLD` if she misses obvious changes.
- Next: extend the same gate to non-screen cues (clock/time-of-day, calendar, app-in-focus) so a "glance" can be triggered by context, not just pixels (entries 03, 07).

## Sources
- [S1] Proactive Conversational Agents with Inner Thoughts (salience = sim x importance x decay; silence raises motivation) — https://arxiv.org/html/2501.00383v2
- [S2] Sensing Interruptibility in the Office (CHI 2018) — https://dl.acm.org/doi/10.1145/3173574.3174165
- [internal: MEMORY/tools-radar] — "Autonomous vision glance-loop" staged then go-live
- [internal: MEMORY/mekahime-tech-stack] — glance loop = MekaHime's #1 differentiator (unprompted screen reactions)

## Status notes
ADOPTED — confirmed live on rick this session (env + wiring + active service). Debounce constants are first-pass defaults; expect tuning against real usage.

## Related
[[rem/proactivity_knowledge_db/sources/02-glance-loop-perceive-decide-speak]] [[10-glance-cadence-nonvisual-triggers]] [[03-proactive-glance-loop]] [[04-scene-change-detection]] [[rem/conversation_knowledge_db/entries/13-audio-video-call-modality]] [[auto-2e28bcd226]] [[rem/home_ai_knowledge_db/entries/10-proactive-not-annoying-design]] [[rem/conversation_knowledge_db/entries/03-turn-taking-endpointing-smart-turn]]
