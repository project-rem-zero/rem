---
title: Initiative Timing & Interruption Etiquette
project: rem
kb: proactivity
tags:
- breakpoints
- interruptibility
- interruption-cost
- notification-timing
- proactivity
---

# Initiative Timing & Interruption Etiquette

- **Category/Tags:** proactivity | interruption-cost, breakpoints, interruptibility, notification-timing
- **Status:** verified
- **Date:** 2026-06-27

## Summary
Deciding *whether* to speak is half the problem; *when* is the other half. Decades of HCI research quantify the cost of badly-timed interruptions and show that deferring to natural task breakpoints, and estimating the user's interruptibility, sharply lowers that cost. A proactive companion should treat every unsolicited utterance as an interruption with a price tag and only "spend" at low-cost moments.

## Key facts / findings
- **Interruptions are expensive:** knowledge workers are interrupted roughly every ~11 minutes and can take up to ~25 minutes to return to full focus; the average person gets 50-80 notifications/day [S1].
- Random-moment notifications make users **slower, more error-prone, and more frustrated/anxious** than the same notification at a good moment [S2][S1].
- **Breakpoint deferral works:** holding a notification until a meaningful task boundary measurably lowers disruption vs interrupting mid-subtask [S2][S5].
- **Interruptibility can be sensed/forecast** from activity + context, letting a system pick low-cost moments (Sensing Interruptibility; Coordinates) [S3][S6].
- **Attention-sensitive / expected-cost framing (Horvitz):** decide to alert by weighing the expected value of the information against the expected cost of the interruption given the user's attentional state [S4].

## How it applies to Rem
- Rem's glance `COMMENT_COOLDOWN`/`FORCE_COOLDOWN` are a crude but real interruption-budget: she "spends" at most ~once per 2 min unless something big changes [internal: glance_gate.py, entry 02].
- Upgrade path: gate comments on *breakpoints* — fire after the foreground app changes, after idle returns, or at a natural pause (VAD silence) rather than mid-typing/mid-task. The lifestyle logger's app-switch + idle signals (entry 03) are ready-made breakpoint detectors.
- Use an expected-value test in the gate: only speak if (perceived salience of the remark) > (estimated interruption cost given current activity). Today the gate approximates this with scene-change distance + cooldown; presence/focus state would make it a true cost model.
- Barge-in (Silero VAD) is already live, so the *user* can cheaply cut Rem off — which lowers the downside of a mistimed remark [internal: MEMORY/tools-radar].

## Sources
- [S1] The Cognitive Cost of Notifications (PsychUniverse summary of the ~11min/~25min/50-80 figures) — https://psychuniverse.com/cognitive-cost-of-notifications/
- [S2] Reminders, Alerts and Pop-ups: The Cost of Computer-Initiated Interruptions (Springer) — https://link.springer.com/chapter/10.1007/978-3-540-73105-4_90
- [S3] Sensing Interruptibility in the Office (CHI 2018) — https://dl.acm.org/doi/10.1145/3173574.3174165
- [S4] Attention-Sensitive Alerting (Horvitz et al.) — https://arxiv.org/pdf/1301.6707
- [S5] Iqbal, Managing Interruptions / breakpoints (thesis) — https://fileserver-az.core.ac.uk/download/pdf/4820702.pdf
- [S6] Coordinates: Probabilistic Forecasting of Presence and Availability — https://arxiv.org/pdf/1301.0573

## Status notes
Verified — these are foundational, repeatedly-replicated HCI findings (Horvitz, Iqbal, Bailey-line of work). The ~11/~25 min figures are popularized rules-of-thumb; the directional finding (random timing is costly, breakpoints help) is robust.

## Related
[[rem/proactivity_knowledge_db/sources/04-interruption-timing-etiquette]] [[rem/home_ai_knowledge_db/entries/10-proactive-not-annoying-design]] [[10-glance-cadence-nonvisual-triggers]] [[rem/proactivity_knowledge_db/entries/09-rejected-maximal-initiative-firehose]] [[auto-a198bb91b9]] [[auto-2aae9db9a4]] [[auto-8f35ae0ed8]] [[rem/proactivity_knowledge_db/entries/01-proactive-vs-reactive-agents]]
