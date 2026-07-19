---
title: Mood Persistence & Emotional Memory
project: rem
kb: emotion
tags:
- affect-model
- affective-inertia
- emotional-memory
- long-conversation
- momentum
- mood-decay
---

# Mood Persistence & Emotional Memory

- **Category/Tags:** affect-model | mood-decay, affective-inertia, emotional-memory, momentum, long-conversation
- **Status:** evaluate
- **Date:** 2026-06-27 (updated 2026-06-27 — folded in `EMOTION_PLAN.md` P5 + mem0-affect callout)

## Summary
Having a mood representation (entry 02) is only half the problem; the other half is making it *persist
and evolve sensibly* across a conversation and across sessions. The literature converges on: emotions
are transient spikes, mood has inertia and decays toward a baseline, and emotional memories should be
confidence-weighted and slowly forgotten. Without this, an agent shows "emotional amnesia" — resetting
to neutral every message. This is exactly Rem's current behavior, so this entry is the missing dynamics.

## Key facts / findings
- **Layered timescales.** ALMA's model: short-term emotion (fast spikes) → medium-term mood (slow
  aggregate) → long-term personality (stable baseline) [S1]. Mood drifts more slowly than momentary
  emotion and biases how new emotions are interpreted.
- **Mood as a decaying aggregate.** In EMA, appraisal frames aggregate into a higher-level mood that
  becomes *disassociated from its trigger* and changes only slowly, returning toward baseline [S2].
- **Affective inertia / momentum (LLM-era).** A representative modern design keeps mood state OUTSIDE
  the LLM in VAD space: per-turn sentiment feeds a second-order, "physics-inspired" update with a
  momentum term μ. **μ ≈ 0.8** (moderate inertia) best balances smoothness vs responsiveness — mirrors
  psychological affective inertia; without it agents show emotional amnesia [S3].
- **Affective memory as confidence-weighted, decaying belief.** DAM-LLM treats each emotional memory
  as a dynamic confidence distribution, Bayesian-updated, with belief-entropy and *active forgetting*;
  it converges to a stable affective state over ~10–15 interactions and compresses memory ~63–70% vs
  vanilla RAG [S4].
- **Memory architecture matters for emotion carry-over.** OS-style tiered memory (Letta/MemGPT)
  handled emotional evolution across sessions better than flat vector retrieval in comparisons [S4].
- **Embodied precedent.** Nadine (LLM social robot) pairs human-like appraisal with per-user episodic
  memory so affect carries across encounters [S5].
- **Decay term is load-bearing (re-confirmed).** The 2025 Pull-Push Engine reimplementation of ALMA
  showed removing the decay-toward-baseline term **saturated the affect trajectory 57–88%** [S6] —
  independent confirmation of the μ/decay principle above.
- **Per-memory evolving sentiment (DAM-LLM specifics).** Each memory holds an **evolving Bayesian
  sentiment profile**, updated by weighted averaging, so sentiment can shift over time (like→dislike);
  reported **Emotional-Resonance 3.8→4.5** [S4]. This is the model for an evolving per-entity ("z")
  sentiment.
- **mem0 is measurably WEAK at affective memory.** The MemEmo benchmark (2026) ranked **mem0 *last***
  on affective memory among general memory libraries [S7]. Rem's mem0 pillar is strong for
  facts/episodes but should **NOT** be the substrate for the emotional-memory layer.

## How it applies to Rem
- Rem's mood today does not persist at all — each `[emotion]` tag is independent. Adding even a simple
  decaying VA mood (entry 02) with a momentum μ≈0.8 update would make her *stay* a bit annoyed after a
  roast, *stay* warm after a tender moment, instead of snapping back to neutral. This is the cheapest
  high-impact emotional realism upgrade.
- Implementation fits Rem's existing infra: hold the mood vector in the mem0 sidecar (`:9899`),
  update it on each turn from the LLM emotion tag (+ optional SER from entry 01), decay toward her
  devoted-but-savage baseline, inject "current mood" into the system prompt. No retraining.
- Emotional memory (DAM-style) is a longer-horizon idea: tag mem0 points with affect and let strongly
  emotional moments with z persist/recall more strongly. Rem's mem0 already has a NOW_AI category and
  fire-and-forget remember — affect-tagging those is a natural extension, not a rebuild.
- **`EMOTION_PLAN.md` P5 (emotional memory across sessions, ~1 day) is the concrete path** — but the
  plan is explicit on the architecture given MemEmo: keep the **evolving per-topic/per-"z" sentiment
  profile alongside (NOT inside) mem0's factual store** (DAM-LLM weighted-averaging pattern), recall it
  into the prompt to color tone, and emit an end-of-session **mood summary** ("today felt warm/tense").
  Do not lean on mem0 alone for the affective layer — it benchmarks last (S7).
- Status `evaluate`: none of this is live; it's the dynamics layer on top of entry 02.

## Sources
- [S1] ALMA: A Layered Model of Affect (Gebhard 2005) — https://dl.acm.org/doi/10.1145/1082473.1082478
- [S2] EMA: A process model of appraisal dynamics — https://www.sciencedirect.com/science/article/abs/pii/S1389041708000314
- [S3] Emotionally Consistent LLM Agents over Long Conversations (VAD + second-order inertia, μ≈0.8) — https://co-r-e.com/method/affective-dynamics-llm-agents
- [S4] Dynamic Affective Memory Management (DAM-LLM) — https://arxiv.org/abs/2510.27418
- [S5] Nadine: LLM-driven Social Robot with Affective Capabilities & Human-like Memory — https://arxiv.org/abs/2405.20189
- [S6] Pull-Push Engine (ALMA reimpl. 2025; decay term load-bearing, 57–88% saturation) — https://arxiv.org/pdf/2507.19495
- [S7] MemEmo benchmark (2026; mem0 ranked last on affective memory) — https://arxiv.org/html/2602.23944
- [S8] Internal: `~/ai-character/staged/mem0/EMOTION_PLAN.md` (§2 Stage-4 Dynamics, §4 P5 emotional memory)

## Status notes
μ≈0.8 is a concrete, copy-able starting constant. Pairs with entry 02 (representation) and entry 09
(Rem live). Confidence: MEDIUM-HIGH on the principle (inertia + decay), the specific constants are
starting points to tune by ear with z.

## Related
[[17-e5-emotional-memory-across-sessions]] [[02-affect-state-models]] [[09-rem-live-emotion-stack]] [[rem/persona_knowledge_db/entries/02-persona-consistency-drift]] [[auto-d3d43164ed]] [[07-mekahime-amika-emotion-model]] [[16-e3-mood-spine-deployed]] [[rem/proactivity_knowledge_db/entries/07-memory-driven-proactivity]]
