---
title: 'Rejected: Maximal Initiative (the Every-Cycle Proactivity Firehose)'
project: rem
kb: proactivity
tags:
- anti-pattern
- chattiness
- next-speaker-prediction
- proactivity
- rejected
---

# Rejected: Maximal Initiative (the Every-Cycle Proactivity Firehose)

- **Category/Tags:** proactivity | rejected, anti-pattern, chattiness, next-speaker-prediction
- **Status:** rejected
- **Date:** 2026-06-27

## Summary
The tempting but wrong design: make the companion speak on *every* perception cycle (comment on every screen frame, fill every silence, react to everything). It's trivial to build — OLV's proactive provider will happily run the screen through the VLM and talk each idle tick. We reject it. Both the HCI interruption literature and the proactive-dialogue literature show that ungated, maximal initiative destroys trust and is experienced as nagging/surveillance, regardless of how good each individual remark is.

## Key facts / findings
- The raw proactive-speak path is literally a "firehose ... spammy and ignores whether anything changed" — which is exactly why a gate was built on top of it [internal: glance_gate.py docstring].
- **Interruption cost:** random/constant interruptions make users slower, more error-prone, more frustrated and anxious; deferring to breakpoints is strictly better [S1][S2] (entry 04).
- **Trust backfire:** unsolicited/pre-emptive proactivity can erode perceived competence and trust; users repeatedly ask for *control over when* proactivity is active [S3][S4] (entry 01).
- **Mechanical trigger is also rejected:** speaking based on next-speaker-prediction ("is it my turn?") underperforms motivation/salience-gated speaking by a wide margin (82% preference for the gated approach) [S5]. Always-on initiative is the degenerate case of the same mistake.
- Net: more proactivity is not better proactivity. Value comes from *selectivity* — speaking rarely, at salient moments, at low-cost times.

## How it applies to Rem
- Rem explicitly does NOT run the firehose: the live glance gate enforces rate limits, scene-change thresholds, cooldowns, and fail-safe-to-silent (entry 02). Keep it that way.
- Anti-patterns to keep rejected: removing the `COMMENT_COOLDOWN`, dropping the `CHANGE_THRESHOLD` to ~0, commenting on every frame, or filling every VAD silence. If she ever feels chatty, widen cooldowns rather than narrow them.
- The right knob direction is *fewer, better-timed* remarks. Selectivity is the feature, not a limitation.

## Sources
- [S1] The Cognitive Cost of Notifications — https://psychuniverse.com/cognitive-cost-of-notifications/
- [S2] Cost of Computer-Initiated Interruptions (Springer) — https://link.springer.com/chapter/10.1007/978-3-540-73105-4_90
- [S3] Proactive AI Adoption can be Threatening: When Help Backfires — https://arxiv.org/html/2509.09309v1
- [S4] Need Help? Designing Proactive AI Assistants for Programming (CHI 2025; users want control) — https://dl.acm.org/doi/10.1145/3706598.3714002
- [S5] Inner Thoughts (motivation-gating beats next-speaker prediction, 82% preference) — https://arxiv.org/html/2501.00383v2
- [internal: glance_gate.py] — "firehose ... spammy" is the stated reason the gate exists

## Status notes
REJECTED as a design. Documented so the gate's cooldowns are never "optimized away." The capability (speak more) is one env var; the discipline (speak less, better) is the actual product.

## Related
[[rem/proactivity_knowledge_db/sources/09-rejected-maximal-initiative-firehose]] [[rem/home_ai_knowledge_db/entries/10-proactive-not-annoying-design]] [[rem/methodology_knowledge_db/entries/10-speculative-eval-first-rejected]] [[rem/proactivity_knowledge_db/entries/04-interruption-timing-etiquette]] [[10-glance-cadence-nonvisual-triggers]] [[11-olv-proactive-speak-and-ev-trigger]] [[03-proactive-glance-loop]] [[rem/conversation_knowledge_db/entries/06-end-to-end-s2s-models-rejected]]
