---
title: livekit/agents livekit-agents@1.6.4 livekit-agents@1.6.4
project: rem
kb: latency
tags:
- auto-harvest
- github
- latency
- research-harvest
---

# livekit/agents livekit-agents@1.6.4 livekit-agents@1.6.4

- **Category/Tags:** research-harvest | latency, auto-harvest, github
- **Status:** evaluate
- **Date:** 2026-07-07

## Summary
Auto-harvested candidate lever for the latency module (night-loop research branching). Source flagged `evaluate` until an internal experiment reproduces any claim.

## Key facts / findings
- ## What's Changed

### Bug fixes

**Turn Detector**
* disable retry for eot errors by @chenghao-mou in https://github.com/livekit/agents/pull/6195
* disable eot connection error retry too by @chenghao-mou in https://github.com/livekit/agents/pull/6196

**Turn handling/committing**
* fix(agents): keep STT input anchor on the pipeline across handoff by @chenghao-mou in https://github.com/li
- Derived idea: Disable eot error retry in turn detector for agent handoff with STT
- Hypothesis: Disabling eot error retry will reduce latency spikes during agent handoff by preventing unnecessary reconnection attempts, verified by measuring median handoff latency reduction in 100+ test sessions.

## How it applies to Rem
- Candidate direction: Disable eot connection error retry in turn detector

## Sources
- [S1] livekit/agents livekit-agents@1.6.4 livekit-agents@1.6.4 — https://github.com/livekit/agents/releases/tag/livekit-agents%401.6.4 (retrieved 2026-07-07)

## Status notes
Auto-harvested; numeric claims are quotes, not facts, until measured internally.

## Related
[[auto-c78992efcc]] [[auto-0cda386e21]] [[auto-4bfc437ac7]] [[auto-c066253c1f]] [[auto-4eb4677706]] [[auto-eb166cf28d]] [[auto-85565b1472]] [[12-pipecat-livekit-turn-barge-in-impl]]
