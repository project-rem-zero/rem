---
title: 'Source: IndexTTS2'
project: rem
kb: emotion
---

# Source: IndexTTS2

- **Title:** IndexTTS2: A Breakthrough in Emotionally Expressive and Duration-Controlled Auto-Regressive Zero-Shot TTS
- **URLs:** https://arxiv.org/abs/2506.21619 · https://github.com/index-tts/index-tts

## Key takeaways
- Emotion-controllable zero-shot TTS that **disentangles emotion from speaker timbre** (GRL) — clone a
  voice once, dial emotion independently. This is the architectural answer to "more range without
  changing identity," which matters for Rem because her timbre is already above the same-speaker ceiling.
- Three control modes: (1) emotional reference audio + `emo_alpha` (0–1), (2) an 8-float emotion vector
  (happy/angry/sad/afraid/disgusted/melancholic/surprised/calm), (3) natural-language emotion
  description via a fine-tuned Qwen3 instruction. Adds explicit duration control.
- License: code Apache-2.0 but the **model weights are effectively non-commercial** (separate Bilibili
  license needed for commercial use) — fine for private Rem, review before any public ship.
- Measured on Rem (internal): expressive but ERRATIC across emotions; the emotion vector can perturb
  timbre at extreme values (a "happy" vector collapsed identity to 0.733). Use MODERATE settings,
  selectively for soft/tender high-range lines. See entry 04.

## Related
[[13-indextts2-integration-specifics]] [[04-emotion-controllable-local-tts]] [[auto-bf2992f6ed]] [[14-more-emotion-e15-vs-indextts2]] [[auto-e30c9058cb]] [[auto-6ff06f598f]] [[auto-ef90dd3ccc]] [[SUMMARY_recommendations]]
