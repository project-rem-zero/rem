---
title: IndexTTS2 Integration Specifics (Emotion + Duration Control)
project: rem
kb: emotion
tags:
- chatterbox-compare
- emoalpha
- emotion-vector
- indextts2
- tts
- zero-shot
---

# IndexTTS2 Integration Specifics (Emotion + Duration Control)

- **Category/Tags:** tts | indextts2, emotion-vector, emo_alpha, zero-shot, chatterbox-compare
- **Status:** evaluate
- **Date:** 2026-06-27

## Summary
IndexTTS2 (IndexTeam / Bilibili) is an autoregressive, zero-shot TTS whose headline features are **explicit emotion control fully disentangled from speaker timbre** and **duration control**. It clones a voice from a short speaker reference (`spk_audio_prompt`) while letting emotion be set independently four ways: a separate emotion-reference clip, an 8-dim emotion vector, a natural-language emotion text description (parsed by a fine-tuned Qwen3), or by reusing the speaker clip as its own emotion source. Intensity is a single `emo_alpha` scalar. It's Apache-2.0, Chinese+English, and is the concrete upgrade path for the soft/tender high-range lines where Rem's current Chatterbox (single `exaggeration` knob) tops out (emotion entries 04/06, open-q #3).

## Key facts / findings
- **Core identity:** autoregressive zero-shot TTS adding (a) precise duration control and (b) emotion–speaker disentanglement; aimed at uses needing tight audio-visual sync (dubbing) [S2].
- **Exact `infer()` signature** (from source `infer_v2.py`): `infer(spk_audio_prompt, text, output_path, emo_audio_prompt=None, emo_alpha=1.0, emo_vector=None, use_emo_text=False, emo_text=None, use_random=False, interval_silence=200, verbose=False, max_text_tokens_per_segment=120, stream_return=False, more_segment_before=0, **generation_kwargs)` [S3].
- **Four emotion-control modes:** (1) separate `emo_audio_prompt` (emotion ref distinct from timbre ref); (2) `emo_vector` 8-float list; (3) `use_emo_text=True` + `emo_text` natural-language description (→ emotion vector via fine-tuned Qwen3); (4) reuse the speaker clip itself for emotion [S1][S3][S4].
- **8-emotion vector order** (confirmed in code): `[happy, angry, sad, afraid, disgusted, melancholic, surprised, calm]` (Chinese labels 高兴/愤怒/悲伤/恐惧/反感/低落/惊喜/自然) [S1][S3].
- **Emotion intensity:** `emo_alpha`, range 0.0–1.0, default 1.0 — scales how strongly the reference emotion applies [S1][S3].
- **Streaming:** `stream_return=True` enables streamed chunks; `interval_silence` (ms, default 200) and `max_text_tokens_per_segment` (default 120) govern segmentation. Streaming maturity is still evolving (open community issue #408) [S3].
- **Duration control:** two modes — explicit token-count for exact duration, or free autoregressive that preserves prompt prosody. NOTE: the GitHub README states this is *"not yet enabled in this release"* — treat precise duration control as paper-described, not fully exposed [S1][S2].
- **Architecture/stability:** GPT latent representations + a three-stage training paradigm; the emotion-text path is a "soft instruction mechanism" from a fine-tuned Qwen3 [S2].
- **Performance modes:** constructor `IndexTTS2(cfg_path, model_dir, use_fp16=False, use_cuda_kernel=False, use_deepspeed=False)`; FP16 is "faster, less VRAM, very small quality loss" [S1].
- **Languages:** Chinese (Mandarin) + English, cross-lingual capable [S1][S4]. **License:** Apache-2.0 [S5][S1].
- **Quality claims (paper):** beats MaskGCT, F5-TTS, CosyVoice2, SparkTTS on WER, speaker similarity, and emotional fidelity [S2][S4].
- **vs Chatterbox (Rem's current TTS):** Chatterbox exposes a *single* `exaggeration` param (~0.5 neutral → 2.0 dramatic → 0.25 subdued), no separate emotion reference, no emotion vector, no text-emotion description. IndexTTS2 is far more granular: per-emotion 8-dim control + independent emotion-vs-timbre refs + natural-language emotion prompts [S1][S3][S6].

## How it applies to Rem
- Rem's live voice is **Chatterbox streaming (~472 ms first chunk, adopted — conversation entry 07)**; the measured prosody gap vs MekaHime is ~half the semitone range (emotion entry 06). Emotion entry 12 already lifted Chatterbox spread via per-emotion graded exaggeration + a reference bank, but that's still one global knob.
- **Selective-wire plan (answers emotion open-q #3):** keep Chatterbox as the primary low-latency path; route only the *soft/tender, high-range* lines — where Chatterbox's single knob can't reach — to IndexTTS2 using mode (1) a curated emotion-reference clip per target emotion, or mode (2) the 8-emotion vector mapped from Rem's emotion tag. `emo_alpha` is the live intensity dial to tie to arousal.
- **Emotion-tag → control mapping:** Rem's brain already emits emotion tags (emotion entry 09). The 8-vector `[happy, angry, sad, afraid, disgusted, melancholic, surprised, calm]` is a clean target to map those tags onto — a direct valence/arousal → expression lever for voice, parallel to the avatar emo_map work (entry 05).
- **Costs / risks:** IndexTTS2 is autoregressive and heavier than Chatterbox; **VRAM/RTF are not officially published** — must be benchmarked on the 3090 before committing, and its latency likely breaks the sub-800 ms budget for *streaming* turns, which is why it should be a *selective* (pre-rendered / non-time-critical) path, not the default. Duration control is not yet exposed in the public release.

## Sources
- [S1] index-tts/index-tts — GitHub README — https://github.com/index-tts/index-tts
- [S2] IndexTTS2 (arXiv 2506.21619) — https://arxiv.org/abs/2506.21619
- [S3] indextts/infer_v2.py (infer() signature + emotion labels) — https://github.com/snicolast/ComfyUI-IndexTTS2/blob/main/indextts/infer_v2.py
- [S4] IndexTTS2 official project / demo page — https://index-tts.github.io/index-tts2.github.io/
- [S5] IndexTTS-2 model info (Apache-2.0, pricing) — SiliconFlow — https://www.siliconflow.com/models/indextts-2
- [S6] Chatterbox (Resemble AI) — `exaggeration` parameter — https://www.resemble.ai/learn/models/chatterbox

## Status notes
Evaluate. `infer()` args + 8-emotion order + `emo_alpha` read from source (not invented). VRAM and real-time-factor NOT officially documented — benchmark before adopting. Duration control flagged "not yet enabled". Open: measure IndexTTS2 VRAM/RTF on the idle 3090; A/B its soft high-range lines vs the entry-12 graded Chatterbox to confirm the upgrade is worth a second TTS in the stack.

## Related
[[indextts2]] [[04-emotion-controllable-local-tts]] [[14-more-emotion-e15-vs-indextts2]] [[auto-bf2992f6ed]] [[indextts2_vs_chatterbox]] [[auto-6ff06f598f]] [[EXP_D_E_RESULTS]] [[auto-e30c9058cb]]
