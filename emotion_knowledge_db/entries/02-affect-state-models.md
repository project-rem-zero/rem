---
title: Affect / Mood STATE Models for Dialogue Agents (VA / PAD / OCC)
project: rem
kb: emotion
tags:
- affect-model
- circumplex
- mood-state
- occ-appraisal
- pad
- theory
- vad
---

# Affect / Mood STATE Models for Dialogue Agents (VA / PAD / OCC)

- **Category/Tags:** affect-model | pad, vad, circumplex, occ-appraisal, mood-state, theory
- **Status:** evaluate
- **Date:** 2026-06-27 (updated 2026-06-27 — folded in `EMOTION_PLAN.md` P3 + design contract)

## Summary
A companion feels alive when she has a *mood that persists and shifts*, not a fresh emotion sampled
per message. The field gives two complementary tools: **dimensional models** (PAD / valence-arousal)
that represent a continuous, blendable, decayable mood, and **appraisal models** (OCC) that *generate*
discrete emotions from events. The standard architecture combines them: appraise each user turn →
generate emotion(s) → push into a PAD/VA mood vector → decay toward a personality baseline. Rem
currently has no explicit mood state (her emotion is a per-message tag from the LLM); this is the
theory she'd need to gain one.

## Key facts / findings
- **PAD / VAD (Mehrabian & Russell, 1974).** 3-D continuous space: **Pleasure** (valence),
  **Arousal**, **Dominance** [S1]. "VAD" = same model with dominance often dropped. Continuous →
  ideal for a trackable, decayable mood point.
- **Russell's circumplex (1980).** 2-D **valence × arousal**; emotion words sit around a circle [S2].
  This is the plane underpinning nearly all ML "valence-arousal" outputs (and the SER/FER models in entry 01).
- **OCC appraisal (Ortony, Clore & Collins, 1988).** Categorical theory: emotions arise from
  appraising **events** (desirability), **agents/actions** (praiseworthiness), **objects**
  (appealingness) → **22 emotion types** [S3]. The dominant model for rule-based emotional agents.
- **Key distinction:** dimensional = persistent blendable *mood*; appraisal = generates *emotions
  from events*. Hybrid systems map OCC emotions into PAD to maintain a longer-lasting mood [S3].
- **Reference implementations for conversational/embodied agents:**
  - **ALMA (Gebhard 2005)** — three timescales: short-term emotion (OCC rules), medium-term mood
    (point in PAD), long-term personality (Big Five → PAD) [S4].
  - **WASABI (Becker-Asano & Wachsmuth)** — emotional state as a moving point in continuous 3-D PAD,
    with mood-congruency filtering.
  - **EMA (Gratch & Marsella)** — process model of appraisal dynamics (relevance, desirability,
    likelihood, attribution, controllability) [S5].
  - **FAtiMA Toolkit** — open-source OCC appraisal reasoner + a persistent continuous mood
    (−10…+10 valence) updated on each appraised emotion [S6].
- **General companion pattern:** appraise user turn (OCC) → emotion → push into PAD/VA mood → decay
  toward personality baseline → condition the next reply's tone + avatar expression + TTS prosody.
- **ALMA re-validated (2025).** The Pull-Push Engine (arXiv:2507.19495) reimplemented ALMA and proved
  the **decay-toward-baseline term is load-bearing**: removing it saturated the affect trajectory by
  **57–88%** [S7]. The decay constant is not a nicety — it is what keeps mood from pinning.
- **Appraisal lifts believability (measured).** Chain-of-Emotion (Croissant 2024, PLOS ONE) ran a
  *separate appraisal LLM call* per turn → STEU **35/42 vs 24/42** baseline plus higher believability
  ratings [S8] — evidence that even a lightweight explicit appraisal step pays off.
- **The unifying design contract (`EMOTION_PLAN.md` §3).** Represent Rem's emotion as **one state
  object = `{valence∈[-1,1], arousal∈[0,1], dominance∈[-1,1]}` continuous + a derived discrete `label`
  + `intensity∈[0,1]`**, the single source of truth every channel reads from:
  - **Label** is derived from the VAD vector by **nearest-centroid** (each of the live 16 emotionMap
    names gets a VAD anchor) — so the **entire existing tag→face/gesture/voice routing keeps working
    unchanged**; the state lives *behind* the tag, not replacing it.
  - **Intensity** replaces the binary strong/normal exaggeration flip:
    `exaggeration = 0.5 + 0.4·intensity·arousal`; motion amplitude scales with arousal; expression fade
    shortens with arousal (fast surprise, slow calm).
  - **Backward-compatible & reversible:** disable the state module and the raw `[emotion]` tag drives
    everything exactly as today. This matches ALMA (PAD core, discrete emotions as derived events) and
    is the spine the two top levers (voice P1, motion P2) should ride.

## How it applies to Rem
- Today Rem emits a per-message `[emotion]` tag from qwen3 (neutral/happy/angry/sad/relaxed/surprised
  + synonyms), maps it to a Live2D expression + Chatterbox exaggeration, and forgets it. There is **no
  carried mood** — entry 03 covers persistence; this entry is the *representation* she'd carry.
- Cheapest viable upgrade: maintain a single **VA mood point** in the sidecar (alongside mem0), nudged
  each turn by (a) the LLM's emotion tag and/or (b) a dimensional SER reading of z's voice (entry 01),
  decaying toward a Rem-personality baseline (devoted-but-savage ≈ moderate-positive valence, medium
  arousal). Inject the current mood as a line in the system prompt ("Right now Rem feels…") so her
  word choice, expression, and exaggeration all flow from one coherent state.
- OCC full appraisal is likely overkill for a single-user companion; the LLM already does implicit
  appraisal. Borrow OCC's *structure* (was this event good/bad for me/z? who caused it?) only if rule-
  based control is wanted. Recommend dimensional PAD/VA as primary; OCC as optional event tagging.
- **`EMOTION_PLAN.md` P3 (the affect-state spine, ~1–2 days) is the concrete adoption path** for this
  entry: a small mood module (sidecar like mem0, or in `basic_memory_agent`) holding `{valence,
  arousal, dominance}`; each turn the brain's emotion (+ later perceived user emotion, entry 01)
  applies a PAD impulse; between turns exponential decay toward a personality baseline (the load-
  bearing PPE term); derive the discrete label + intensity from the *current mood* (a string of good
  turns warms her up; a roast cools down gradually). Optional lightweight OCC/Chain-of-Emotion
  appraisal call before generation. The plan ranks this the **biggest architectural differentiator** —
  no comparable companion project ships a persistent decaying mood.
- Status `evaluate`: this is the design Rem would adopt to get a real mood; not yet built.

## Sources
- [S1] PAD emotional state model — https://en.wikipedia.org/wiki/PAD_emotional_state_model
- [S2] The circumplex model of affect (Posner, Russell & Peterson 2005) — https://pmc.ncbi.nlm.nih.gov/articles/PMC2367156/
- [S3] Computationally Modeling Human Emotion (Marsella, Gratch & Petta, CACM) — https://cacm.acm.org/research/computationally-modeling-human-emotion/
- [S4] ALMA: A Layered Model of Affect (Gebhard 2005) — https://dl.acm.org/doi/10.1145/1082473.1082478
- [S5] EMA: A process model of appraisal dynamics (Gratch & Marsella) — https://www.sciencedirect.com/science/article/abs/pii/S1389041708000314
- [S6] FAtiMA Toolkit — Emotional Appraisal — https://fatima-toolkit.eu/5-emotional-appraisal/
- [S7] Pull-Push Engine — ALMA reimplemented/validated 2025 (decay term load-bearing; 57–88% saturation if removed) — https://arxiv.org/pdf/2507.19495
- [S8] Chain-of-Emotion (Croissant 2024, PLOS ONE) — separate appraisal call, STEU 35/42 vs 24/42 — https://pmc.ncbi.nlm.nih.gov/articles/PMC11086867/
- [S9] Internal: `~/ai-character/staged/mem0/EMOTION_PLAN.md` (§3 design contract, §4 P3 the affect-state spine)

## Status notes
This pairs tightly with entry 03 (persistence) and entry 09 (Rem's live emotion stack). Decision to
make with z: does Rem get a real carried mood, or stay per-message reactive? The former is the single
biggest "feels alive" emotion upgrade after proactivity.

## Related
[[pad-occ-appraisal]] [[03-mood-persistence-emotional-memory]] [[auto-f2657c14b9]] [[01-perceiving-user-emotion]] [[auto-6c493b31f2]] [[auto-cb23fc9c37]] [[16-e3-mood-spine-deployed]] [[rem/voice_training_db/entries/auto-48c85a7411]]
