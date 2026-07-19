---
title: Rem's Live Emotion Stack (Current State)
project: rem
kb: emotion
tags:
- capstone
- chatterbox
- emotion-tag
- gaps
- internal
- live-state
- live2d
- phased-plan
---

# Rem's Live Emotion Stack (Current State)

- **Category/Tags:** internal | live-state, capstone, emotion-tag, chatterbox, live2d, gaps, phased-plan
- **Status:** adopted (live)
- **Date:** 2026-06-27 (updated 2026-06-27 — folded in `EMOTION_PLAN.md`)

## Summary
The current, verified end-to-end emotion path in the live Rem stack, so any future emotion work starts
from ground truth instead of stale memory. Rem's emotion loop is fully integrated: brain emits an
emotion tag → it drives both the voice (Chatterbox exaggeration) and the avatar (Live2D expression +
body gesture). This is the baseline the rest of this DB proposes to extend (perception, mood state,
mood persistence).

## Key facts / findings
- **Emotion source.** qwen3:14b (generic, persona via prompt `rem-persona-v2-live.txt`, `/no_think`
  guard) emits an inline `[emotion]` tag per reply. Vocabulary: neutral/happy/angry/sad/relaxed/
  surprised + ~28 synonym keys in the emotionMap (joy/smirk/embarrassed/annoyed/nervous/etc.).
- **Voice channel (LIVE).** Chatterbox via `rem-chatterbox.service` :9890 (ref emotion_bank_bd/
  neutral.wav). `conversations/tts_manager.py::_emotion_from_actions` reverse-maps emotion index →
  name; strong emotions (happy/angry/surprised/laugh/startled/shocked/excited) → exaggeration 0.8,
  else 0.6. GPT-SoVITS `rem-gptsovits` :9880 is the flat fallback.
- **Avatar channel (LIVE).** Open-LLM-VTuber Live2D Rem. Tag → `emotionMap` (model_dict.json) →
  expression index; the `main-remfix1.js` frontend patch also calls `startRandomMotion(<emotion>,2)`
  so each emotion fires its artist-authored body gesture. 16 expressions, bouncy physics, per-emotion
  orientations, zero orientation-snap (see entry 05 + motion_research_db).
- **What is NOT in the loop:** (1) no perception of the USER's emotion (entry 01); (2) no persistent
  mood state — each emotion tag is independent, no carry-over (entries 02-03); (3) emotion-driven TTS
  *prosody* is a single global exaggeration knob, not per-emotion targeting; (4) some brain emotion-tag
  variants ([smirking]/[determined]) aren't in the emo_map so they don't drive the avatar.
- **Known fragility:** the avatar's emotion→gesture firing depends on `main-remfix1.js`, a BUILT
  artifact — a frontend rebuild silently drops it (emotions revert to face-only).
- **Pipeline framing (from `EMOTION_PLAN.md` §0, re-verified live 2026-06-27).** The plan inspected
  the same loop as a 4-stage pipeline and confirmed the shape of the gap: **Perception = NONE** (STT
  transcribes words only; `qwen2.5vl:7b` vision is reactive screen-describe, not user-affect),
  **State/Decision = NONE persistent** (grep for `valence|arousal|mood|affect_state` across the
  codebase = empty), **Expression = strong** (text persona + face `.exp3` + body gesture + a little
  voice), **Dynamics = NONE** (expression reverts after each utterance; mem0 — ~874 pts, 6-cat —
  stores facts/episodes but **no affective state**). Counts confirmed: **16 expressions, 28 tag keys**.
  Verdict: Rem has a strong *expression* layer driven by a *single per-utterance discrete label*, but
  is missing the **front of the pipeline** (perceive the user) and the **spine** (persistent affect),
  and **voice carries the least emotion** of her four channels (~7–8 ST vs MekaHime ~15–18 ST).

## How it applies to Rem
- **Phased upgrade roadmap (`EMOTION_PLAN.md` §4, impact ÷ effort).** This entry is the live baseline
  the plan extends; the plan sequences the work as:
  - **P0 — Harden + baseline:** make the `main-remfix1.js` gesture patch rebuild-proof; tighten the
    emotion-tag prompt to exact emo_map keys; capture a baseline emotion eval (the harness, entry 10). S.
  - **P1 — Richer emotion-conditioned VOICE ★ top lever:** replace the binary 0.6/0.8 exaggeration
    with `exaggeration = f(arousal, intensity)`; rebuild the per-emotion reference bank from cleaned
    BD clips; wire **IndexTTS2 selectively** for high-range lines (timbre-decoupled emotion). ~double
    the prosodic range — the #1 measured gap. M.
  - **P2 — Emotion-register MOTION + FACE driven by STATE (not tag) ★ top lever:** scale gesture
    amplitude / expression fade / gesture choice from arousal+valence; keep artist choreography. S–M.
  - **P3 — The AFFECT-STATE spine (PAD mood + decay) ★ biggest architectural win:** see entries 02-03. M.
  - **P4 — PERCEPTION of the user's emotion** (text→voice→face, staged a→b→c): see entry 01. M.
  - **P5 — EMOTIONAL MEMORY across sessions** (evolving per-entity sentiment, NOT inside mem0): entry 03. M.
- This is the integration point for every proposed upgrade in this DB:
  - Entry 01 (perceive user emotion) → inject into the same prompt hook the vision-describe uses.
  - Entries 02-03 (mood state + persistence) → hold a VA mood vector in the mem0 sidecar (:9899),
    update with momentum μ≈0.8, inject "current mood" into the system prompt so voice + expression +
    word choice all flow from one coherent carried state.
  - Entry 04 (IndexTTS2 selective) → richer per-emotion prosody for soft/tender lines.
- Quick wins flagged by the competitive audit: tighten the emotion-tag prompt to exact emo_map keys
  (fixes #4 above); harden the frontend gesture patch (fixes fragility).

## Sources
- [S1] Internal: `~/ai-character/staged/mem0/COMPETITIVE_AUDIT.md` (live-state verification, 2026-06-27)
- [S2] Internal: memory `companion-arch-research` (capstone section), `avatar-motion-emotion-study`, `mekahime-audio-prosody`
- [S3] Live components: `rem-chatterbox.service`, `conversations/tts_manager.py`, `model_dict.json`, `frontend/assets/main-remfix1.js`
- [S4] Internal: `~/ai-character/staged/mem0/EMOTION_PLAN.md` (phased, research-grounded emotion plan; live-state re-verification §0; phased plan §4; harness §6 → entry 10)

## Status notes
`adopted` = this is the live baseline. **Folded in `EMOTION_PLAN.md`** (`~/ai-character/staged/mem0/
EMOTION_PLAN.md`, 2026-06-27) — its §0 live re-verification and §4 phased roadmap are summarised above;
its §6 emotion-test harness is captured as new **entry 10**; its affect-state design feeds entries
02-03. The report was absent at DB-creation time and is now closed out.

## Related
[[15-e15-deployed-live-tuning]] [[16-e3-mood-spine-deployed]] [[rem/emotion_knowledge_db/INDEX]] [[05-emotion-driven-avatar-motion]] [[11-emotion-baseline-results]] [[rem/conversation_knowledge_db/entries/10-rem-live-conversation-stack]] [[04-emotion-controllable-local-tts]] [[10-rem-live-memory-architecture]]
