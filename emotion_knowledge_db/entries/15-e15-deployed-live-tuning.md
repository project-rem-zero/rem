---
title: E1.5 DEPLOYED LIVE + Anger/Joy Tuning (Rem's live voice, 2026-06-27)
project: rem
kb: emotion
tags:
- chatterbox
- deployed
- ecapa
- identity
- intensity-adaptive
- internal
- live
- reference-bank
---

# E1.5 DEPLOYED LIVE + Anger/Joy Tuning (Rem's live voice, 2026-06-27)

- **Category/Tags:** internal | deployed, live, chatterbox, reference-bank, intensity-adaptive, identity, ecapa, prosody, anger-fix, joy-tuning, revert
- **Status:** adopted
- **Date:** 2026-06-27

## Summary
E1.5 was promoted from staged to **Rem's LIVE voice** (owner approved "go with e1.5"). It is a
two-file change on top of the live Chatterbox stack: (1) `services/chatterbox/server.py` now accepts
an optional per-request `audio_prompt_path` (falls back to fixed `CB_REF` if missing — the voice can
never break on a bad ref path); (2) the OLV TTS backend `chatterbox_tts.py` replaces the old 2-value
exaggeration logic with the E1.5 per-emotion table: a richer genuine-Rem reference per emotion
(`emotion_bank_e15/`) plus an intensity tier (mild/medium/strong) that sets exaggeration+cfg_weight.
The brain's emotion tag is reverse-mapped (rem Live2D expression name) and normalized into 8 buckets.
Verified live through `:9890`, then two weak spots were fixed by measured A/B and applied live.

## Key facts / findings
- **Live deploy verified (8 congruent lines through :9890):** ECAPA identity mean **0.425** (intact,
  matches staged 0.427), min 0.311; cross-emotion pitch-range spread **8.76 ST** vs **2.25 ST** on the
  old live voice (~3.9x), f0 spread 128 Hz. Low-arousal stays low (neutral/sadness f0 ~243-253),
  high-arousal lifts (joy/disgust/smirk f0 331-371). Per-emotion ref confirmed applied per request.
- **ANGER identity fix (applied live).** Staged E1.5 anger used `anger_indig.wav` (ECAPA 0.329 — the
  one soft spot). A/B: repointing anger to **`roast.wav` at the strong tier** raised identity to
  **0.481** (+0.170) while keeping force (range 9.79 ST, int-dyn 51 dB, f0 355 — actually MORE energetic
  than the indignant ref's 33 dB). `roast@medium` only reached 0.347, so **strong tier on roast** is the
  win. Deployed.
- **JOY de-manic (applied live).** Owner ear: joy "sounds off / forced." Measured: staged joy
  (`joy_bright.wav` @ strong, ex 0.85) was the single most extreme emotion (f0 371, range 14.5 ST) =
  the manic quality. A/B 4-way: `joy_bright@medium` keeps identity (0.482) + expressiveness (13.8 ST)
  but softens the push. The 4-way joy ladder (A bright@strong / B bright@medium / C happy@medium /
  D happy@mild) was pushed to the owner, who **picked option D**: warm BD `happy.wav` @ mild tier
  (ex 0.45/cfg 0.55). **D is the FINAL live joy** — verified live identity 0.468, range 6.93 ST, f0 303
  Hz (warm/natural over manic). **Finding: reference choice is a warmth<->expressiveness dial; tier is
  an intensity dial** — the owner preferred warmth over pitch-range for joy.
- **Quick-screen of all 8 (live):** identity neutral 0.408, sadness 0.485, fear 0.484, disgust 0.411,
  smirk 0.424, joy 0.488(now 0.482 medium), surprise 0.387, anger 0.311->0.481. No other emotion below
  the ~0.2 noise floor; surprise (0.387) is the next-lowest but above baseline mean (0.363) and was left
  as-is.
- **Revert (instant, one command):** restore both files from
  `~/ai-character/backups/e15_deploy_20260627_101605/` and `systemctl restart rem-chatterbox rem-avatar`.
  Server's `CB_REF` is unchanged (emotion_bank_bd/neutral.wav), so revert is clean.

## Deployed config (live table in chatterbox_tts.py)
| emotion | ref (emotion_bank_e15) | tier | exagg | cfg |
|---|---|---|---|---|
| neutral | neutral.wav | mild | 0.45 | 0.55 |
| sadness | sad_heavy.wav | mild | 0.45 | 0.55 |
| fear | fear_worried.wav | medium | 0.65 | 0.45 |
| disgust | roast.wav | medium | 0.65 | 0.45 |
| smirk | roast.wav | medium | 0.65 | 0.45 |
| surprise | surprise_anim.wav | strong | 0.85 | 0.35 |
| **joy** | **happy.wav** | **mild** | 0.45 | 0.55 | (FINAL = owner pick option D; was joy_bright strong) |
| **anger** | **roast.wav** (was anger_indig.wav) | strong | 0.85 | 0.35 |

## How it applies to Rem
- This is the live voice now. Any further per-emotion change is a one-line edit of `E15_TABLE` in
  `chatterbox_tts.py` (ref filename + tier) then `systemctl restart rem-avatar`. New refs go in
  `~/ai-character/data/voice_refs/emotion_bank_e15/`.
- Methodology held: build -> measure (ECAPA identity + prosody spread) + owner blind ear -> keep/revert
  -> log here. Nothing shipped on vibes; both fixes have before/after numbers.
- **Next BIG lever = E3 mood spine** (per the emotion plan): a persistent valence-arousal state that
  decays/carries across turns, fed by reading the USER's emotion (dimensional SER on his audio, entry
  01/02), so intensity/tier is chosen by genuine mood rather than per-sentence tag. That moves Rem from
  "expressive per line" to "emotionally continuous."

## Sources
- Live deploy + verification: `~/ai-character/training/emotion_eval/DEPLOY_E15.md`,
  `E15/live_verify/` (deployed__*.wav + manifest), `E15/tuning/` (cand_manifest.json + A/B wavs).
- Staged A/B that motivated E1.5: entry 14, `MORE_EMOTION_RESULTS.md`.
- Backup/revert point: `~/ai-character/backups/e15_deploy_20260627_101605/`.

## Status notes
Status `adopted` = LIVE in production as of 2026-06-27 10:21. Open item: owner to pick joy warmth
(A/B/C/D) by ear; if he wants warmer, swap joy ref to `happy.wav` (one-line). Confidence HIGH on
identity/prosody (measured live); joy "warmth" is an ear preference awaiting his pick.

## Related
[[09-rem-live-emotion-stack]] [[14-more-emotion-e15-vs-indextts2]] [[16-e3-mood-spine-deployed]] [[04-emotion-controllable-local-tts]] [[12-e1-graded-voice-results]] [[EXP_D_E_RESULTS]] [[11-emotion-baseline-results]] [[17-e5-emotional-memory-across-sessions]]
