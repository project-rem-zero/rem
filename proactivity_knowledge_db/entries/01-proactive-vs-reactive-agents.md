---
title: 'Proactive vs Reactive Agents: When to Initiate Rather Than Wait'
project: rem
kb: proactivity
tags:
- initiative
- intrinsic-motivation
- proactive-dialogue
- proactivity
- turn-taking
---

# Proactive vs Reactive Agents: When to Initiate Rather Than Wait

- **Category/Tags:** proactivity | proactive-dialogue, initiative, turn-taking, intrinsic-motivation
- **Status:** verified
- **Date:** 2026-06-27

## Summary
A reactive assistant only answers when spoken to; a proactive one decides on its own when it has something worth saying. The research consensus (2024-2026) is that good proactivity is NOT next-speaker prediction ("is it my turn?") but motivation-based ("do I actually have a worthwhile contribution, and is now a good moment?"). The strongest framework, Inner Thoughts, runs a continuous internal thought stream and only speaks when a thought's self-scored motivation clears a bar. Done well it raises perceived intelligence and likeability; done badly it erodes trust.

## Key facts / findings
- **Inner Thoughts (CHI 2025)** generates a parallel stream of internal thoughts and speaks based on *intrinsic motivation*, not turn-prediction. Pipeline = Trigger -> Retrieval -> Thought Formation (System-1 + System-2) -> Evaluation -> Participation [S1][S2].
- It scores each thought on 8 heuristics from a 24-person think-aloud study: Relevance, Information Gap, Expected Impact, Urgency, Coherence, Originality, Balance, Dynamics (1-5 motivation score) [S1].
- Measured: vs a next-speaker-prediction baseline, Inner Thoughts won all 7 metrics (turn appropriateness p=2.4e-6, coherence p=1.6e-5) with an **82% preference rate** (100 convos, 10 evaluators); user study medians 5-6/7 on anthropomorphism/engagement/likeability [S1].
- **Proactivity helps when it validates after the user spots a problem**; trust and efficiency rose when AI suggestions came *after* the user identified an issue, used as confirmation [S3].
- **Proactivity hurts when it pre-empts or mismatches expectations** — unsolicited expert AI help can *erode* perceived competence ("when help backfires") [S4]. A planning study showed trust can also be *built* over time (3.20 -> 5.00 on a 7-pt scale after use) [S3].
- Surveys frame the open problems: learning-to-ask, topic shifts, planning ahead, and avoiding *fabricated* user needs baked in during training [S5][S6][S7].

## How it applies to Rem
- Rem is today largely reactive. The target model is Inner-Thoughts-style: a background loop forms candidate remarks, scores their motivation/salience, and most of the time stays silent. This is exactly the contract her staged glance gate implements (see entry 02).
- Adopt the "validate-after, don't pre-empt" rule for her nag/roast register: react to what already happened on screen rather than guessing intent [internal: MEMORY/mekahime-tech-stack].
- Keep a user-visible on/off (research repeatedly shows users want control over when proactivity is active) — Rem already has `REM_GLANCE_ENABLED` + "Allow Proactive Speak" toggle.

## Sources
- [S1] Proactive Conversational Agents with Inner Thoughts (CHI 2025) — https://arxiv.org/html/2501.00383v2
- [S2] Inner Thoughts (ACM proceedings) — https://dl.acm.org/doi/full/10.1145/3706598.3713760
- [S3] Enhancing UX Evaluation: Proactive Dialogue and Timing (CHI 2024) — https://www.mingmingfan.com/papers/CHI24_UX_Proactive_Assistant.pdf
- [S4] Proactive AI Adoption can be Threatening: When Help Backfires — https://arxiv.org/html/2509.09309v1
- [S5] Towards Human-centered Proactive Conversational Agents — https://arxiv.org/html/2404.12670v1
- [S6] ProactiveEval: Unified Evaluation Framework for Proactive Dialogue — https://arxiv.org/pdf/2508.20973
- [S7] ProactiveDialogues reading list — https://github.com/dengyang17/ProactiveDialogues

## Status notes
Verified across multiple peer-reviewed 2024-2025 sources. The 82% preference and timing-of-trust numbers are the load-bearing measured facts.

## Related
[[rem/proactivity_knowledge_db/sources/01-proactive-vs-reactive-agents]] [[10-glance-cadence-nonvisual-triggers]] [[rem/home_ai_knowledge_db/entries/10-proactive-not-annoying-design]] [[rem/home_ai_knowledge_db/sources/10-proactive-not-annoying-design]] [[rem/proactivity_knowledge_db/entries/05-agentic-tool-use-companion]] [[rem/proactivity_knowledge_db/entries/04-interruption-timing-etiquette]] [[rem/proactivity_knowledge_db/entries/03-lifestyle-context-awareness]] [[rem/proactivity_knowledge_db/INDEX]]
