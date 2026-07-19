---
title: E5 — Emotional Memory Across Sessions (BUILT + tested, flag-gated)
project: rem
kb: emotion
tags:
- built
- cross-session
- dam-llm
- emotional-memory
- internal
- per-entity-sentiment
- sidecar
- tested
---

# E5 — Emotional Memory Across Sessions (BUILT + tested, flag-gated)

- **Category/Tags:** internal | built, tested, emotional-memory, dam-llm, per-entity-sentiment, cross-session, sidecar, mem0-alongside, baseline-shift, end-of-session-summary, reversible-flag, l3e7-compute
- **Status:** evaluate
- **Date:** 2026-06-27

## Summary
E5 adds **cross-session emotional memory** on top of the live E3 mood spine: an evolving affective
profile for "z" that records how interactions have FELT over time, so Rem opens each new session in a
mood consistent with the recent relationship arc (warmer after good sessions, cooler after a hostile
one, then recovering). Built and simulation-tested; **dormant behind `REM_EMO_MEMORY` (default off)**,
zero live disruption. This is `EMOTION_PLAN.md` P5 and the direct successor to entry 16 (E3 mood spine).

## Key facts / findings
- **Architecture follows entry 03 / MemEmo:** the affective layer is a **dedicated sidecar**, NOT inside
  mem0 (mem0 ranked last on affective memory). DAM-LLM (arXiv:2510.27418) evolving weighted-averaged
  per-entity sentiment is the model used.
- **Persistent profile** (`~/ai-character/staged/emo_memory/profile.json` + sqlite mirror): long-term
  VAD EWMA, a **bounded** baseline shift (`±0.22` valence cap — nudges personality, never overwrites it),
  recent-session highlights, and per-topic recurring sentiment.
- **End-of-session summary on l3e7** (`qwen2.5:7b-instruct`, NEVER rick's GPU): session user-text +
  measured mood trajectory → `{tone, summary, topics[]}`, folded by weighted averaging. Rule-based
  fallback if l3e7 is down (fold never blocks).
- **Session-start recall** seeds the E3 spine: sets the *opening mood* (blend of arc + shifted baseline)
  and the *baseline* the mood decays toward, plus a one-line affective context for the prompt ("Across
  your recent time together, things with Master have felt …"). It also **lazily folds any un-summarized
  prior session first**, so the summary is guaranteed even after a crash/dirty disconnect.
- **Reversible & identity-safe:** `rem_mood._base()` returns the canonical constants unless
  `REM_EMO_MEMORY=1` AND a shift exists → **byte-identical to E3 when off** (verified). All brain hooks
  are flag-gated + try/except.
- **Measured (3-session sim, summaries on l3e7):** ewma valence warm **+0.319 → hostile +0.255 →
  recover +0.285**; baseline shift **+0.010 → −0.025 → −0.008**; profile persisted across reloads;
  topic sentiment accumulated (gratitude/joy +, interaction −). Direction correct, drift deliberately
  gentle/bounded. PASS.
- **Compute placement:** summary LLM + embeddings on l3e7; profile math + mood seeding on rick CPU.
  **Nothing added to rick's GPU** (rick busy at 70% caps on the persona experiment).

## How it applies to Rem
- Closes the long-horizon half of the affect loop: E3 = mood within a session; **E5 = the relationship's
  emotional arc across sessions.** No comparable OSS companion ships either; Replika only *claims* the
  latter.
- Live components: new `staged/emo_memory/rem_emo_memory.py`; patched `staged/mood/rem_mood.py`
  (`set_baseline`/`seed_mood`/`_base`) and `basic_memory_agent.py` (session-start + per-turn hooks).
  Backups in `~/ai-character/backups/e5_emo_20260627_123720/`.
- **Go-live = install `emo_memory.conf.template` drop-in + restart; revert = remove it.** Tune magnitude
  by ear: `REM_EMO_SHIFT_K`, `REM_EMO_ALPHA`, `REM_EMO_OPEN_BLEND`, `REM_EMO_MAX_SHIFT_V`.
- Full writeup: `~/ai-character/training/emotion_eval/E5_EMO_MEMORY.md`.
- Status `evaluate`: built + simulation-passed, awaiting live A/B + owner's blind taste before `adopted`.

## Sources
- [S1] DAM-LLM — Dynamic Affective Memory Management (evolving per-entity sentiment) — https://arxiv.org/abs/2510.27418
- [S2] MemEmo benchmark (2026; mem0 ranked last on affective memory) — https://arxiv.org/html/2602.23944
- [S3] Internal: `~/ai-character/staged/mem0/EMOTION_PLAN.md` (P5 — emotional memory across sessions)
- [S4] Internal: entry 03 (Mood Persistence & Emotional Memory), entry 16 (E3 Mood Spine deployed)
- [S5] Internal: `~/ai-character/training/emotion_eval/E5_EMO_MEMORY.md`

## Status notes
Built + simulation-tested behind the flag; not yet live. Next: enable, A/B by ear with the owner, then
P4 b/c (voice-tone SER + face affect) to feed the spine *how* he says it, not just the words. Confidence:
HIGH on mechanics/reversibility (measured); MEDIUM on the chosen drift magnitudes (tune by ear).

## Related
[[03-mood-persistence-emotional-memory]] [[16-e3-mood-spine-deployed]] [[09-rem-live-emotion-stack]] [[14-more-emotion-e15-vs-indextts2]] [[15-e15-deployed-live-tuning]] [[11-emotion-baseline-results]] [[auto-cb23fc9c37]] [[auto-5d63b677da]]
