---
title: Tuning Proactive Glance Cadence and Non-Visual Triggers for the Proactivity
  Gate
project: rem
kb: proactivity
tags:
- cadence
- interruptibility
- non-visual
- proactivity
- triggers
---

# Tuning Proactive Glance Cadence and Non-Visual Triggers for the Proactivity Gate

- **Category/Tags:** proactivity | cadence, triggers, non-visual, interruptibility
- **Status:** evaluate
- **Date:** 2026-06-27

## Summary
Rem's glance loop should stop treating "scene changed" as the only reason to speak. The strongest research-backed pattern is a single motivation/expected-value gate fed by many triggers (visual change is just one), where the decision to speak balances the value of contributing now against the cost of interrupting. Comparable systems converge on the same shape: a continuous low-frequency sensing loop, an explicit silence/pause trigger, and hard rate limits so proactivity stays selective. Cadence numbers (look interval, cooldown) should be treated as a floor plus a frequency cap, with the actual "speak now?" decision made by motivation scoring, not by the timer alone.

## Key facts / findings
- The Inner Thoughts framework runs a continuous covert thought loop and fires on two trigger types: `on_new_message` (any event) and `on_pause` (silence exceeding ~10s, enabling proactive topic suggestions). Speaking is gated by an intrinsic-motivation threshold (1-5 scale) scored on heuristics like relevance, information gap, expected impact, and urgency - not by next-speaker prediction. It beat a turn-prediction+persona baseline with an ~82% preference rate across all seven metrics [S1].
- Inner Thoughts uses a "silence decay" term: motivation to speak rises the longer silence persists (dp = lambda^(t-tau_p)), so the system eventually initiates if nothing else happens - a principled subjective-time/idle trigger rather than a fixed timer [S1].
- Horvitz's attention-sensitive alerting frames the decision as expected value: weigh the context-sensitive cost of deferring against the cost of interruption, reasoning under uncertainty from user activity and content. "Bounded deferral" holds a message until a less disruptive moment but not indefinitely - defer, don't drop [S2].
- Interrupting at task breakpoints (natural pauses) lowers interruption cost (resumption lag, errors, frustration); resumption of an interrupted task can take ~10-25 minutes, which is why fire-at-breakpoint beats fire-immediately [S5].
- Field/elicitation work on proactive speech agents: people (and thus agents) interrupt sooner when urgent, time interruptions using cues from the interrupted task, and the best windows are low-workload/idle moments - so observable task state and urgency should modulate timing, "user looks idle" alone is not sufficient [S3].
- Notification-fatigue practice gives concrete rate-limiting guidance: cap frequency (e.g., a few per hour, not per minute), batch/throttle to avoid "storms," and time delivery to receptivity (time-optimized notifications report markedly higher engagement; poorly-timed/irrelevant volume drives opt-out). Relevance mismatch and volume overload are the top fatigue causes [S4].
- Companion systems echo this: AIRI (open-source Neuro-sama-style) runs an autonomous loop with idle animations and persistent memory feeding what it brings up [S6]; Replika sends proactive "reach out" messages throughout the day but exposes user controls for when/how often, treating frequency as a tunable, consented setting [S7].

## How it applies to Rem
- **Keep the sensing loop fast, gate the speaking slow.** Retain the ~20s look interval as a cheap perception tick, but route every tick into one motivation/expected-value gate (analogous to Inner Thoughts' evaluation step), not a direct scene-change -> comment path. Speak only when `motivation > threshold AND not in cooldown AND at/near a breakpoint` [S1][S2][S5].
- **Starting cadence:** keep the 120s comment cooldown as a hard floor, and add a coarse frequency cap (e.g., max ~3-4 spontaneous comments/hour) so a busy scene can't turn into a firehose [S4]. Tune both later via the chattiness metric below.
- **Non-visual triggers to fuse into the same gate (each just raises/lowers motivation, doesn't directly speak):**
  1. **Silence/idle duration** - adopt an `on_pause` trigger (~10s) with a silence-decay term so motivation climbs the longer no one has spoken; this is what lets Rem break a lull on her own [S1].
  2. **Time-of-day / presence windows** - weight receptivity by time (quiet hours suppressed; return-from-away is a natural breakpoint that warrants a check-in) [S4][S5].
  3. **Calendar events** - meeting in progress = high interruption cost (defer); meeting just ended = breakpoint (good moment), per bounded deferral [S2][S5].
  4. **App-focus / task state** - if the user is typing or in a focus app, treat as busy and defer to the next idle/breakpoint; don't fire mid-task [S3][S5].
  5. **Memory-driven follow-ups** - let retrieval surface unfinished threads as an information-gap/relevance signal, the way Inner Thoughts and Replika use conversation history to make a proactive line feel earned [S1][S7].
- **Selectivity as the feature:** every candidate utterance gets scored expected value = P(relevant/wanted) x value - interruption cost; below threshold it is deferred (bounded), not spoken. This keeps the rejected "firehose" failure mode off the table while still letting Rem initiate on context, not just pixels [S2][S4].

## Sources
- [S1] Proactive Conversational Agents with Inner Thoughts (arXiv 2501.00383, CHI 2025) - https://arxiv.org/html/2501.00383v2
- [S2] Attention-Sensitive Alerting (Horvitz et al., UAI 1999) - https://arxiv.org/abs/1301.6707
- [S3] Eliciting Spoken Interruptions to Inform Proactive Speech Agent Design - https://arxiv.org/abs/2106.02077
- [S4] How to Reduce Notification Fatigue: 7 Proven Product Strategies (Courier) - https://www.courier.com/blog/how-to-reduce-notification-fatigue-7-proven-product-strategies-for-saas
- [S5] Oasis: Linking notification delivery to breakpoints in task execution (Iqbal & Horvitz, TOCHI) - https://www.interruptions.net/literature/Iqbal-TOCHI10.pdf
- [S6] AIRI - open-source autonomous AI companion/VTuber - https://github.com/moeru-ai/airi
- [S7] Replika - proactive notifications / messaging controls - https://help.replika.com/hc/en-us/articles/360027515872-How-do-I-set-up-my-app-s-notifications

## Status notes
Confidence: medium-high on the architecture (one motivation/expected-value gate fed by multiple triggers, silence-decay, breakpoint deferral, hard rate caps) - these are directly supported by Inner Thoughts [S1], Horvitz alerting/breakpoints [S2][S5], and notification-fatigue practice [S4]. Lower confidence on the specific starting numbers (20s look / 120s cooldown / ~3-4 per hour): the ~10s pause trigger and "few per hour" cap are borrowed analogs, not Rem-measured. Companion-system specifics (AIRI [S6], Replika [S7]) confirm the pattern but published sources are thin on exact cadence values - Neuro-sama's loop is closed-source. Open follow-ups: (1) real-usage A/B on cooldown and per-hour cap; (2) a chattiness/selectivity metric (comments-per-hour vs user-rated relevance) to tune the motivation threshold; (3) validate each non-visual trigger's lift individually before fusing all six.

## Related
[[03-proactive-glance-loop]] [[rem/proactivity_knowledge_db/entries/02-glance-loop-perceive-decide-speak]] [[11-olv-proactive-speak-and-ev-trigger]] [[rem/proactivity_knowledge_db/sources/02-glance-loop-perceive-decide-speak]] [[rem/home_ai_knowledge_db/entries/10-proactive-not-annoying-design]] [[rem/proactivity_knowledge_db/entries/01-proactive-vs-reactive-agents]] [[rem/proactivity_knowledge_db/entries/15-ambient-presence-driven-proactivity]] [[rem/home_ai_knowledge_db/sources/10-proactive-not-annoying-design]]
