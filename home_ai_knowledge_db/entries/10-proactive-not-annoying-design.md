---
title: Proactive-but-Not-Annoying Design for a Home AI
project: rem
kb: home_ai
tags:
- attention
- evi
- home-ai
- interruptibility
- proactivity
---

# Proactive-but-Not-Annoying Design for a Home AI

- **Category/Tags:** home-ai | proactivity, interruptibility, evi, attention
- **Status:** verified
- **Date:** 2026-06-27

## Summary
An always-on home AI must decide not just what to say but *whether and when* to say it. The classic theory is Eric Horvitz's decision-theoretic treatment of attention: model the cost of interruption and only alert when the net expected value is positive [S2]. The modern LLM analogue is the "Inner Thoughts" framework (CHI 2025), which gives a conversational agent an intrinsic-motivation score per candidate thought and speaks only when that score clears a tunable threshold [S1]. Together they give principled gating for unprompted speech.

## Key facts / findings
- Horvitz treats human attention as "a rare commodity" and uses decision-theoretic / probabilistic reasoning to balance information awareness against disruption [S2].
- The Notification Platform computes a net value of alerting (value of alerting now vs. value later, minus the attentional cost of disruption); alerts whose disruption cost dominates stay "in the red" and are withheld [S2][S3].
- BusyBody is a learning component that builds personalized models of the cost of interruption from sensed context [S2].
- Inner Thoughts (Liu et al., CHI 2025) runs five stages: trigger -> memory retrieval -> thought formation (System 1/System 2) -> intrinsic-motivation evaluation (1-5 over eight heuristics: relevance, info gaps, expected impact, urgency, coherence, originality, balance, dynamics) -> participation when score exceeds a configurable threshold [S1].
- It also uses turn-taking prediction (turn-allocation vs. self-selection) to pick the moment; users preferred it ~82% of the time vs. next-speaker baselines, with turn-appropriateness strongly significant (p=2.4x10^-6) [S1].

## How it applies to Rem
- This is the exact theory behind Rem's proactivity gate: Inner Thoughts' intrinsic-motivation score + threshold maps onto Rem's planned expected-value gate, and Horvitz's net-value-of-alerting is the cost side (don't speak when disruption outweighs value) [S1][S2].
- Rem's glance loop (perceive->decide->maybe-speak, rate-limited, scene-change gated) is a poor-man's EVI gate; adding an explicit motivation score per candidate utterance is the upgrade [S1].
- Privacy/local-first already holds: OVERWATCH injects ambient context only during a voice session, with bounded retention and a pause switch — interruptibility cost-modeling [S2] should consume that same signal (is z heads-down? in a call?) before Rem self-selects a turn.

## Sources
- [S1] Proactive Conversational Agents with Inner Thoughts — https://arxiv.org/html/2501.00383
- [S2] Models of Attention in Computing and Communication (Horvitz, project) — http://erichorvitz.com/cacm-attention.htm
- [S3] Models of Attention... — CACM 46(3), ACM DL — https://dl.acm.org/doi/10.1145/636772.636798

## Status notes
Inner Thoughts gate = evaluate/in-design; Horvitz EVI principle = adopted as the conceptual basis for the existing rate-limited glance loop. Privacy patterns = adopted (live in OVERWATCH).

## Related
[[rem/proactivity_knowledge_db/entries/15-ambient-presence-driven-proactivity]] [[rem/home_ai_knowledge_db/sources/10-proactive-not-annoying-design]] [[10-glance-cadence-nonvisual-triggers]] [[rem/home_ai_knowledge_db/entries/01-jarvis-cortana-ambient-pattern]] [[11-olv-proactive-speak-and-ev-trigger]] [[rem/proactivity_knowledge_db/entries/04-interruption-timing-etiquette]] [[03-proactive-glance-loop]] [[14-jarvis-home-ai-architecture]]
