---
title: MekaHime / Amika — Voice↔Content Coupling + Searchable Clip Index
project: rem
kb: emotion
tags:
- amika
- benchmark
- clip-index
- mekahime
- project
- prosody
- register-coupling
- voice-profile
---

# MekaHime / Amika — Voice↔Content Coupling + Searchable Clip Index

- **Category/Tags:** project | mekahime, amika, voice-profile, register-coupling, prosody, clip-index, benchmark
- **Status:** verified (internal measurement, 2026-06-28)
- **Date:** 2026-06-28

## Summary
Deepening of the Amika benchmark (entries 06/07). Built a **searchable per-clip index** over all 50
clips (transcript + octave-robust prosody + optical-flow motion + hand-labeled register/scenario/
speaker) and used it to derive, for the first time, a **per-register voice↔content coupling** — what
her prosody and body motion do in each dialogue register. Also pins a concrete **Amika voice-match
profile** (target ranges) for benchmarking Rem's TTS. Full study: `MEKAHIME_STUDY.md` (Rem_Review/docs
+ rick claude_context + l3e7 `E:\rem\archive\mekahime\`).

## Key facts / findings
- **Searchable index (NEW):** `~/mekahime/mekahime_clip_index.json/.csv` + l3e7
  `E:\rem\archive\mekahime\analysis\`. One record/clip: register, speaker, scenario, transcript,
  prosody (octave-robust f0 range/CV/median, WPM, pauses, loudness dyn), motion, key quote.
  Rebuild: `~/mekahime/build_meka_index.py` (parselmouth via `~/pw` venv).
- **Measurement caveat (decisive):** each clip mixes the male owner (~105-155 Hz) and Amika
  (~250-310 Hz), so whole-clip pitch is bimodal and range stats inflate. Amika's TRUE voice = the
  single-speaker/amika-dominant clips. Octave-jump correction (500 Hz ceiling + 3xMAD log trim) brings
  clean single-speaker clips to ~8-17 ST, consistent with the prior corrected ~15-18 ST.
- **Amika voice-match profile (target):** pitch center 250-300 Hz; **pitch range 12-17 ST**
  (single-speaker median ~14); f0 CV 0.30-0.50; articulation 150-165 WPM; ~10 pauses/clip
  (pause-ratio 0.10-0.20, ~0.4-0.5 s holds); loudness dynamic range 25-33 dB; audible sighs/scoffs/
  exasperation. The reference clip's prosody is the lever (NOT sampling temp).
- **Register frequency (39 persona clips):** roast/nag 46%, deadpan-assistant 33%, comfort 15%,
  lore/intellect 5%. Roast is the DEFAULT register; marketing/music clips (11) excluded.
- **VOICE↔CONTENT COUPLING (the actionable model):**
  - **Roast/nag = HIGH + LOUD + FAST-MOVING:** f0 highest (~280 Hz), loudness dyn highest (~33 dB),
    body motion highest (~1.5). Punchy/energetic.
  - **Comfort = LOW + SOFT + STILL + PAUSED:** f0 drops to her bottom (~150-180 Hz), body quietest
    (~0.5), deliberate pauses. Sincerity = restraint.
  - **Assistant = MID + EVEN + EFFICIENT:** mid pitch (~247 Hz), lowest loudness dyn (~23 dB), fewest
    pauses (flowing briefings). Contempt lives in word choice, not prosody.
  - **Lore = CALM + MEASURED:** tightest f0 range (~15 ST), lowest CV (~0.2), almost no body motion.
- **Motion cross-link (quantified per register):** body-motion energy swings roast 1.5 -> comfort 0.5
  -> lore 0.1 (3-15x) and does NOT track instantaneous loudness — confirms "motion = emotional
  register, voice drives only the mouth" (entry 06) and ties it to the dialogue register.

## How it applies to Rem
- Sets concrete TTS targets: lift Rem from ~6 ST / CV 0.13 toward 12-17 ST / CV 0.3-0.5 via an
  expressive per-emotion reference bank or explicit-emotion TTS (BD source is capped at 7.51 ST mean,
  so a plain finetune cannot reach it — entry 06).
- The per-register coupling is the spec for Rem's emotion-coupled voice+motion: roast->high/loud/
  animated, comfort->low/soft/still, assistant->even, lore->calm; voice envelope demoted to mouth.
- The scenario->response map (study Phase 3) is the few-shot spec for Rem's persona registers.

## Sources
- [S1] Internal study `MEKAHIME_STUDY.md` (2026-06-28) — Rem_Review/docs, rick claude_context, l3e7 archive.
- [S2] Internal artifacts: `~/mekahime/mekahime_clip_index.{json,csv}`, `build_meka_index.py`,
  `prosody_results.json`, `~/work/motion_metrics/`.
- [S3] Entries 06 (measured gaps) and 07 (emotion model) — this extends both.

## Status notes
`verified` = our own measurements, reproducible via `build_meka_index.py`. The load-bearing new fact is
the per-register voice↔content↔motion coupling; the caveat (speaker mixing inflates whole-clip pitch)
must be carried forward to any re-measurement.

## Related
[[06-rem-vs-mekahime-gaps-measured]] [[07-mekahime-amika-emotion-model]] [[04-emotion-controllable-local-tts]] [[rem/proactivity_knowledge_db/entries/08-companion-projects-proactivity-bar]] [[rem/conversation_knowledge_db/entries/09-companion-projects-conversation-bar]] [[rem/persona_knowledge_db/sources/08-multichannel-persona-coherence]] [[NEXTROUND_clipsfinal_2026-06-28]] [[auto-7910924104]]
