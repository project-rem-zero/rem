---
title: Emotion-Controllable Local / Open-Source TTS
project: rem
kb: emotion
tags:
- chatterbox
- emotivoice
- expressiveness
- gpt-sovits
- indextts2
- license
- orpheus
- tts
---

# Emotion-Controllable Local / Open-Source TTS

- **Category/Tags:** tts | indextts2, chatterbox, emotivoice, orpheus, gpt-sovits, expressiveness, license
- **Status:** adopted (Chatterbox live) / evaluate (IndexTTS2 selective)
- **Date:** 2026-06-27

## Summary
The voice is Rem's primary emotion channel (the MekaHime finding: emotion lives in the voice, not the
face — entry 07). The bottleneck has never been *identity* (her voice clone is saturated, fidelity
0.886 > 0.869 same-speaker ceiling) but *expressiveness* — flat ~7-8 ST prosody vs real anime-girl
~15-18 ST. This entry catalogues the local emotion-controllable TTS options, how each controls
emotion, license, and ceilings. Chatterbox is Rem's current live voice; IndexTTS2 is the evaluated
upgrade for high-range lines.

## Key facts / findings
- **IndexTTS2** — richest control. Three modes: emotion reference audio (+ `emo_alpha` 0–1), an
  **8-float emotion vector** (happy/angry/sad/afraid/disgusted/melancholic/surprised/calm), and natural-
  language emotion descriptions (fine-tuned Qwen3 instruction). Standout: **disentangles emotion from
  timbre** (GRL) → keep one fixed Rem voice and dial emotion independently. Code Apache-2.0 but the
  **model is effectively non-commercial** (Bilibili license) — review before any public ship [S1][S2].
- **Chatterbox (Resemble AI)** — single **"exaggeration" knob** (default 0.5; >0.7 dramatic, <0.3
  calm) + `cfg_weight` pacing. **MIT license** (most permissive), ~sub-200ms latency, tiny VRAM —
  easiest real-time integration. Lower expressive ceiling than IndexTTS2 and single global knob (no
  per-emotion targeting); inaudible Perth watermark [S3][S4].
- **EmotiVoice (NetEase Youdao)** — prompt-controlled emotion/style + explicit pitch/speed/energy
  factors, bilingual EN+ZH, 2000+ voices, **Apache-2.0** (commercial OK). Older (2023), more coarse
  "style-tag" than fine-grained [S5].
- **Orpheus-TTS (Canopy Labs)** — **inline paralinguistic tags** in text (`<laugh> <sigh> <gasp>` …),
  **Apache-2.0**, Llama-3B backbone → heavier locally (fits 24GB; Q4/Q8 GGUFs exist) [S6].
- **GPT-SoVITS** — **reference-audio-driven**; emotion inherited from the chosen reference clip (no
  numeric/text knob), **MIT**. Strong cloning; emotion is *implicit* → must manage a library of
  emotional reference clips (this is Rem's emotion_bank approach) [S7].
- **Measured Rem result (internal):** in a 6-emotion head-to-head vs the real English-dub-Rem
  centroid, Chatterbox averaged 0.863 fid / 7.0 ST (hi-knob 0.873/8.1, 0 WER); IndexTTS2 0.811 fid /
  8.0 ST but ERRATIC (single highest 13.9 ST on soft, sad only 4.7; its emotion vector perturbs
  timbre — "happy" collapsed identity to 0.733). GPT-SoVITS BD finetunes (rem_bd1v2) hit higher fid
  but garbled novel emotional lines. **Verdict: Chatterbox primary, IndexTTS2 selective for soft/tender high-range.**

## How it applies to Rem
- **LIVE:** Chatterbox is Rem's TTS (`rem-chatterbox.service` :9890, ref=emotion_bank_bd/neutral.wav).
  Her `[emotion]` tag → exaggeration in `conversations/tts_manager.py` (strong emotions → 0.8, else
  0.6). GPT-SoVITS (`rem-gptsovits` :9880) is the flat fallback. `adopted`.
- **EVALUATE:** wire IndexTTS2 selectively for soft/tender lines to roughly double expressiveness
  while keeping identity (her timbre is above ceiling, so emotion-decoupling is the right lever). Tune
  emo_vector MODERATE — extreme values dip timbre. CPU-offload its w2v-bert to share the 4090.
- Key structural lesson (entry 07): a finetune CANNOT add prosodic range the BD data lacks (BD source
  clips average only 7.51 ST) — more calm data makes it flatter. Expressiveness must come from an
  explicit-emotion model (IndexTTS2/Chatterbox) or a per-emotion expressive reference bank, NOT from
  more finetuning. This is the central voice-emotion finding.

## Sources
- [S1] IndexTTS2 (arXiv 2506.21619) — https://arxiv.org/abs/2506.21619
- [S2] index-tts/index-tts — https://github.com/index-tts/index-tts
- [S3] ResembleAI/chatterbox (HF) — https://huggingface.co/ResembleAI/chatterbox
- [S4] resemble-ai/chatterbox (GitHub) — https://github.com/resemble-ai/chatterbox
- [S5] netease-youdao/EmotiVoice — https://github.com/netease-youdao/EmotiVoice
- [S6] canopyai/Orpheus-TTS — https://github.com/canopyai/Orpheus-TTS
- [S7] RVC-Boss/GPT-SoVITS — https://github.com/RVC-Boss/GPT-SoVITS

## Status notes
Cross-ref the voice_training_db (`~/work/voice_training_db/`) for the full GPT-SoVITS/Chatterbox/
IndexTTS2 experiment trail. The flatness-is-structural finding is the most important takeaway. Open:
rebuild emotion_bank from cleaned BD clips; IndexTTS2 selective wiring (~1 day).

## Related
[[13-indextts2-integration-specifics]] [[indextts2]] [[14-more-emotion-e15-vs-indextts2]] [[01-perceiving-user-emotion]] [[model_comparison]] [[auto-bf2992f6ed]] [[indextts2_vs_chatterbox]] [[SUMMARY_recommendations]]
