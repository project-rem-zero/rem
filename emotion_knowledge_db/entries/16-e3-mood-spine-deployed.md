---
title: E3 MOOD SPINE — DEPLOYED LIVE (persistent VAD mood, reads user + carries across
  turns)
project: rem
kb: emotion
tags:
- decay
- deployed
- internal
- live
- mood-state
- pad
- perception
- vad
---

# E3 MOOD SPINE — DEPLOYED LIVE (persistent VAD mood, reads user + carries across turns)

- **Category/Tags:** internal | deployed, live, mood-state, pad, vad, decay, perception, persistence, prompt-injection, voice-coupling, reversible-flag, alma
- **Status:** adopted
- **Date:** 2026-06-27

## Summary
E3 (the affect-state spine, `EMOTION_PLAN.md` P3) is **LIVE** on rem-avatar behind the reversible flag
`REM_MOOD_ENABLED=1`. Rem now carries one persistent **VAD mood** `{valence, arousal, dominance}` that
**reads the user each turn** (cheap text lexicon → VAD target), **nudges** the mood toward it (affective
inertia, gain 0.40), and **decays** toward her personality baseline between turns (ALMA / Pull-Push;
retention 0.80/min — the load-bearing term). The single mood source drives BOTH her **text tone**
(one line injected into the system prompt) and her **voice intensity** (scales the LIVE E1.5
exaggeration), so she is emotionally *continuous* instead of resetting each line. This closes the
"spine" gap (entries 02-03) on top of the live expression stack (entry 09) and the E1.5 voice (entry 15).

## Key facts / findings
- **New module `~/ai-character/staged/mood/rem_mood.py`** (pure stdlib, sidecar pattern like mem0).
  Baseline `(v=+0.30, a=0.45, d=+0.20)` = devoted-but-savage (mildly warm, medium energy, slightly
  assertive). State persists to `mood_state.json`. Same in-process instance shared with the TTS backend.
- **Perception is deliberately COARSE** (KB warning: fine-grained LLM emotion classification ~25% F1):
  a lexicon over joy/love/excited/sad/angry/fear/hostile + emphasis (`!`, CAPS) + light negation →
  VAD target + confidence. ~0 latency, no GPU, no network.
- **Update law:** `mood += GAIN·conf·(target − mood)`, GAIN=0.40 (μ-style inertia); between turns
  `displacement *= 0.80^elapsed_min`. Discrete `label` by nearest-centroid over the 8 live voice
  buckets (V-A primary, dominance down-weighted); `intensity` → mild/medium/strong tier.
- **Brain hook (`basic_memory_agent.py`):** per turn before generation, decay→perceive→nudge→persist,
  then inject `"Your current mood right now: <label> (intensity <tier>; warmth <v>, energy <a>). Let it
  subtly color your tone... do NOT state it."`. After generation, Rem's own emitted `[emotion]` tag is
  folded back into mood (warm streak warms her; roast cools her). All hooks try/except + flag-gated.
- **Voice hook (`chatterbox_tts.py`):** `exaggeration = clamp(E15_base + 0.60·(arousal·intensity −
  baseline_drive), 0.40…0.92)`, cfg moves opposite. **Centered so baseline mood == E1.5 exactly.**
  Mood NEVER changes the reference clip / bucket (identity-safe E1.5 preserved) — the per-sentence tag
  picks the COLOR, the carried mood sets the STRENGTH. One coherent state across channels.
- **Reversibility verified:** flag OFF → byte-identical E1.5 (Δexag=0, no prompt line). Flag ON live via
  systemd drop-in `rem-avatar.service.d/mood.conf`.
- **LIVE voice A/B (same joy line+ref, only mood differs):** baseline mood f0-range **6.93 ST**
  (= deployed E1.5 joy exactly), excited mood **9.80 ST (+41%)** int-dyn 51.7 dB, low/sad 7.84 ST.
  Mood measurably changes delivery; baseline reproduces E1.5 bit-for-bit.
- **LIVE service:** clean startup, `[mood] E3 mood spine wired in (enabled=1)`, no errors; real
  websocket conversation logged mood carrying+shifting (sad → v −0.04; promotion → smirk v +0.28).
- **Text-tone A/B demo (brain on l3e7's qwen2.5:7b to avoid rick's GPU):** trajectory across 4 turns
  **v +0.06 → −0.06 → +0.11 → +0.25 (smirk)** — reads the user, carries, shifts; turn 4 (neutral
  weather question) stays warm because the good mood persists.
- **Coherence:** no regression by construction — the spine reroutes no channel (face/gesture/voice-ref
  still tag-driven); it only adds intensity variation.
- **Deploy-time caveat (external):** another agent had `mistral-small3.1` (15.3 GB) resident on rick's
  GPU, evicting Rem's brain `qwen3:14b` (no VRAM) → live worded replies temporarily errored. Unrelated
  to E3 (mood ticks succeeded); self-heals when VRAM frees. Did NOT fight for VRAM (avoid collision).

## Deployed config / revert
- Files: NEW `staged/mood/rem_mood.py` (+`mood_state.json`); PATCHED `agent/agents/basic_memory_agent.py`,
  `tts/chatterbox_tts.py`. Backups: `~/ai-character/backups/e3_mood_20260627_104316/`.
- Env-tunable live: `REM_MOOD_GAIN`, `REM_MOOD_RETENTION`, `REM_MOOD_EXAG_K`, `REM_MOOD_BASE_{V,A,D}`.
- **Instant revert:** `sudo rm /etc/systemd/system/rem-avatar.service.d/mood.conf && sudo systemctl
  daemon-reload && sudo systemctl restart rem-avatar`.

## How it applies to Rem
- This is the architectural differentiator no comparable companion ships (entries 02-03, 08). It is the
  spine the voice (P1/E1.5) and motion (P2) levers ride: intensity is now chosen by a genuine carried
  mood, not a per-sentence flip. The brain's tag remains the local color; mood is the carried strength.
- **Next:** E5 emotional memory across sessions (evolving per-"z" sentiment alongside mem0, DAM-LLM
  pattern; mem0 benchmarks last on affect — entry 03); richer perception (voice-prosody SER on the STT
  waveform; face affect) feeding the same impulse; owner-ear blind A/B to tune the gain/decay constants.

## Sources
- Internal: `~/ai-character/training/emotion_eval/E3_MOOD_SPINE.md` (full build/test/deploy record),
  `~/ai-character/staged/mem0/EMOTION_PLAN.md` (§3 design contract, §4 P3).
- Pairs with entries 02 (affect-state models), 03 (mood persistence), 09 (live stack), 15 (E1.5 voice).

## Status notes
Status `adopted` = LIVE in production 2026-06-27. The mood spine itself is fully verified; the only open
item is environmental (rick GPU VRAM contention temporarily blocking the brain), outside E3 scope.

## Related
[[09-rem-live-emotion-stack]] [[17-e5-emotional-memory-across-sessions]] [[15-e15-deployed-live-tuning]] [[11-emotion-baseline-results]] [[03-mood-persistence-emotional-memory]] [[02-affect-state-models]] [[05-emotion-driven-avatar-motion]] [[rem/emotion_knowledge_db/INDEX]]
