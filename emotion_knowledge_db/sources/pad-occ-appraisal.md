---
title: 'Source: Affect models — PAD / circumplex / OCC appraisal'
project: rem
kb: emotion
---

# Source: Affect models — PAD / circumplex / OCC appraisal

- **PAD emotional state model** — https://en.wikipedia.org/wiki/PAD_emotional_state_model
- **Circumplex model of affect (Posner, Russell & Peterson 2005)** — https://pmc.ncbi.nlm.nih.gov/articles/PMC2367156/
- **Computationally Modeling Human Emotion (Marsella, Gratch & Petta, CACM)** — https://cacm.acm.org/research/computationally-modeling-human-emotion/
- **ALMA: A Layered Model of Affect (Gebhard 2005)** — https://dl.acm.org/doi/10.1145/1082473.1082478
- **FAtiMA Toolkit — Emotional Appraisal** — https://fatima-toolkit.eu/5-emotional-appraisal/

## Key takeaways
- **PAD/VAD (Mehrabian & Russell 1974):** continuous 3-D mood space (Pleasure/valence, Arousal,
  Dominance). Continuous → decayable, trackable mood. "VAD" usually drops Dominance.
- **Russell circumplex (1980):** 2-D valence × arousal — the plane behind nearly all ML "valence-
  arousal" outputs and dimensional SER/FER models.
- **OCC (Ortony, Clore & Collins 1988):** appraisal theory; emotions from appraising events/agents/
  objects → 22 emotion types. Dominant model for rule-based emotional agents.
- **Combine them:** appraise event (OCC) → emotion → map into PAD mood → decay to personality baseline.
  ALMA formalizes the three timescales (emotion / mood / personality); FAtiMA ships an OCC reasoner +
  a persistent continuous mood. This is the design Rem would adopt to gain a real carried mood. See
  entries 02-03.

## Related
[[02-affect-state-models]] [[local-emotion-perception-models]] [[rem/persona_knowledge_db/entries/auto-48c85a7411]] [[auto-cb23fc9c37]] [[03-mood-persistence-emotional-memory]] [[rem/voice_training_db/entries/auto-48c85a7411]] [[07-mekahime-amika-emotion-model]] [[auto-6c493b31f2]]
