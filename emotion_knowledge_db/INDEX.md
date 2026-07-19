---
title: Rem Emotion Knowledge DB — INDEX
project: rem
kb: emotion
---

# Rem Emotion Knowledge DB — INDEX

Persistent, growing knowledge base on **companion EMOTION** for Rem: perceiving the user's emotion,
modelling Rem's own affect/mood state, expressing it through voice and avatar, and how the field +
comparable projects do it. A permanent reference base — keep appending (see `SCHEMA.md`).

- **Host of record:** `ricksanchez` (headless Linux). DB lives at `~/work/emotion_knowledge_db/`.
- **Browse copy (OneDrive):** `C:\Users\m808b\OneDrive\Desktop\Rem_Review\docs\emotion_knowledge_db\`.
- **Queryable:** Qdrant collection `emotion_kb` on rick (:6333), embedded with `nomic-embed-text`
  on l3e7. See `QUERY.md` to search / re-ingest.
- **Sibling DBs:** `~/work/motion_research_db/` (motion mechanics), `~/work/voice_training_db/`
  (TTS training), `~/work/brain_testing_knowledge_db/` (LLM/persona eval).
- **Last updated:** 2026-06-27 (18 entries — folded in `EMOTION_PLAN.md`: updated 02/03/09, added 10).

---

## Entries

- [Perceiving User Emotion — Text, Voice Prosody, and Face](entries/01-perceiving-user-emotion.md) — local models to read z's emotion from what he types, how he sounds, and his face  [perception, text-emotion, speech-emotion, facial-expression]
- [Affect / Mood STATE Models (VA / PAD / OCC)](entries/02-affect-state-models.md) — the dimensional + appraisal theory Rem needs to carry a real mood  [affect-model, pad, vad, occ-appraisal]
- [Mood Persistence & Emotional Memory](entries/03-mood-persistence-emotional-memory.md) — decay, affective inertia (μ≈0.8), and confidence-weighted emotional memory  [affect-model, mood-decay, affective-inertia]
- [Emotion-Controllable Local / Open-Source TTS](entries/04-emotion-controllable-local-tts.md) — IndexTTS2 / Chatterbox / EmotiVoice / Orpheus / GPT-SoVITS: control, license, ceilings  [tts, chatterbox, indextts2, expressiveness]
- [Emotion-Driven Avatar — Live2D / VRM Expression & Motion Register](entries/05-emotion-driven-avatar-motion.md) — exp3/blendshapes + the register-not-loudness body-motion rule  [avatar, live2d, arkit-blendshapes, motion-register]
- [Measured Rem-vs-MekaHime Prosody & Motion Gaps](entries/06-rem-vs-mekahime-gaps-measured.md) — the objective numbers grounding everything: ~7 vs ~15-18 ST; motion = register not loudness  [internal, measured, prosody, motion-register]
- [How MekaHime / Amika Handles Emotion](entries/07-mekahime-amika-emotion-model.md) — the devoted-but-savage whiplash target; emotion in the voice, not the face  [project, mekahime, persona, voice-emotion]
- [How Comparable Companion Projects Handle Emotion](entries/08-companion-projects-emotion-handling.md) — OLV / Amica / AIRI / Neuro-sama / Replika / Character.AI  [project, comparison, open-llm-vtuber, airi]
- [Rem's Live Emotion Stack (Current State)](entries/09-rem-live-emotion-stack.md) — the verified end-to-end loop today + the EMOTION_PLAN phased roadmap (P0–P5)  [internal, live-state, chatterbox, live2d, phased-plan]
- [Emotion Test / Measurement Harness](entries/10-emotion-test-harness.md) — per-channel prosody/motion/face metrics + cross-channel coherence + brain emotional-IQ, owner blind = ground truth  [internal, harness, coherence, prosody, calibration]
- [Emotion Baseline — Harness Built + Current-State Scores (Phase 1)](entries/11-emotion-baseline-results.md) — the harness is built + the measured baseline: voice ~half MekaHime & SER-illegible, motion swing 4x, coherence 0.709  [internal, baseline, measured, coherence]

---

- [E1 Graded Voice — A/B Results](entries/12-e1-graded-voice-results.md) — per-emotion graded exaggeration+ref bank; cross-emotion spread 2.25→3.16 ST, f0 spread 2.8×, identity preserved; ADOPT pending owner ear  [measured, ab-test, chatterbox, prosody, identity]
- [IndexTTS2 integration specifics](entries/13-indextts2-integration-specifics.md) — infer() API, 4 emotion-control modes, 8-emotion vector + emo_alpha, emotion/timbre disentangled; granularity upgrade over Chatterbox's single exaggeration knob (selective high-range path)  [indextts2, emo_alpha, emotion-vector, chatterbox]
- [MORE Emotion — E1.5 vs IndexTTS2 (4-way A/B)](entries/14-more-emotion-e15-vs-indextts2.md) — richer genuine-Rem refs + intensity scaling; cross-emotion spread 2.25→6.99 ST AND best identity 0.43; IndexTTS2 benchmarked (5GB/RTF0.88) but collapses identity at full intensity — ADOPT E1.5  [measured, ab-test, chatterbox, indextts2, identity]
- [E1.5 DEPLOYED LIVE + Anger/Joy Tuning](entries/15-e15-deployed-live-tuning.md) - E1.5 promoted from staged to Rem's LIVE voice (owner-approved) with anger/joy intensity tuning + intensity-adaptive reference bank; reversible  [internal, deployed, live, chatterbox, reference-bank, prosody]
- [E3 Mood Spine - DEPLOYED LIVE](entries/16-e3-mood-spine-deployed.md) - persistent VAD/PAD mood state that reads the user and carries across turns, injected into prompt + voice, behind a reversible flag  [internal, deployed, live, mood-state, pad, vad, persistence]
- [E5 — Emotional Memory Across Sessions](entries/17-e5-emotional-memory-across-sessions.md) — cross-session affective profile for z (DAM-LLM sidecar to mem0); opens her in a mood matching the relationship arc; built+tested, flag-gated off  [emotional-memory, dam-llm, cross-session, baseline-shift, reversible-flag]
- [MekaHime/Amika — Voice↔Content Coupling + Searchable Clip Index](entries/18-mekahime-voice-content-coupling.md) — per-register prosody+motion model (roast=high/loud/animated, comfort=low/soft/still, assistant=even, lore=calm) + Amika voice-match profile (12-17 ST, 250-300 Hz) + searchable 50-clip index; caveat: clips mix owner+Amika voices  [mekahime, amika, voice-profile, register-coupling, clip-index, benchmark]


## How this DB is structured / how to add
See `SCHEMA.md` for the entry template and the full add procedure. In short: new topic → new
`entries/<slug>.md` from the template → note important citations in `sources/` → add a line above →
add an object to `MANIFEST.json` → re-ingest (`QUERY.md`) → refresh the OneDrive copy.

## Open questions / next research
1. Does z want Rem to **perceive his emotion** (voice tone / face) and react (e.g. soften when tired)? (entry 01)
2. Give Rem a **persistent carried mood** (VA vector + μ≈0.8 inertia in the sidecar) vs stay per-message reactive? (entries 02-03)
3. Wire **IndexTTS2 selectively** for soft/tender high-range lines (keep Chatterbox primary)? (entry 04)
4. Rebuild the **emotion reference bank** from cleaned BD clips and re-validate against the live TTS.
5. **Harden** the frontend emotion→gesture patch (`main-remfix1.js`) against rebuilds. (entries 05, 09)
6. ✅ DONE — **`EMOTION_PLAN.md`** folded in 2026-06-27 (live re-verification + P0–P5 roadmap → entry 09; affect-state design → entries 02-03; emotion-test harness → entry 10).
7. Tighten the brain's emotion-tag vocabulary to exact emo_map keys. (entry 09)
8. Build the **emotion-test harness** (P0) before any emotion lever ships. (entry 10)

## Related
[[rem/brain_testing_knowledge_db/INDEX]] [[rem/persona_knowledge_db/INDEX]] [[rem/proactivity_knowledge_db/INDEX]] [[rem/memory_architecture_knowledge_db/INDEX]] [[rem/vision_knowledge_db/INDEX]] [[rem/conversation_knowledge_db/INDEX]] [[rem/facetime_companion_knowledge_db/INDEX]] [[rem/home_ai_knowledge_db/INDEX]]
