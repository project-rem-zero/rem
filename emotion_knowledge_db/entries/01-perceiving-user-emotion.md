---
title: Perceiving User Emotion — Text, Voice Prosody, and Face
project: rem
kb: emotion
tags:
- facial-expression
- local-models
- perception
- speech-emotion
- text-emotion
- valence-arousal
---

# Perceiving User Emotion — Text, Voice Prosody, and Face

- **Category/Tags:** perception | text-emotion, speech-emotion, facial-expression, valence-arousal, local-models
- **Status:** evaluate
- **Date:** 2026-06-27

## Summary
Before Rem can *respond* emotionally she should be able to *read* the user's emotion. Three input
channels exist — text (what z types/says), voice prosody (how he says it), and face (camera). All
three have strong, locally-runnable open models. Rem today reads emotion only implicitly through the
LLM; an explicit perception layer (especially voice + face, since she already has mic + camera) is a
clear upgrade path and would feed the affect-state model in entry 02.

## Key facts / findings
- **Text emotion.** GoEmotions (≈58k Reddit comments, 27 emotions + neutral, multi-label) is the
  standard fine-grained dataset [S1]. `SamLowe/roberta-base-go_emotions` (MIT, ONNX export) runs
  fully offline, 28 sigmoid outputs, ~0.61 weighted F1 with tuned thresholds [S2]. Classes collapse
  cleanly to Ekman-6 or to a valence bucket for simple downstream control.
- **Voice prosody (SER).** Two usable local model types:
  - Categorical: `speechbrain/emotion-recognition-wav2vec2-IEMOCAP`, ~78.7% acc on IEMOCAP, 16 kHz mono [S3].
  - Dimensional: `audeering/wav2vec2-large-robust-12-ft-emotion-msp-dim` outputs continuous
    **arousal / dominance / valence** (~0–1) [S4] — directly feeds a VAD mood vector (entry 02).
  - Datasets: IEMOCAP (acted, categorical+VAD), RAVDESS (acted, 8 emo), MSP-Podcast (largest natural, dimensional).
  - Features: openSMILE eGeMAPS = classic hand-crafted; wav2vec2/HuBERT embeddings = end-to-end SOTA.
- **Face (FER + valence-arousal).** AffectNet (~1M in-the-wild images, 7 expr + continuous VA) is the
  reference dataset [S5]. **Py-Feat** (MIT) is the most avatar-useful: one pass gives Action Units,
  emotions, continuous valence/arousal, head pose, gaze, 478-pt FaceMesh, **and 52 ARKit blendshapes**
  [S6] — i.e. it can perceive the user *and* output avatar-drivable rig values. EmoNet (real-time,
  categorical + VA + landmarks) [S7] and DeepFace (lightweight 7-class) [S8] are lighter alternatives.
- All of the above run on CPU or the 3090 without cloud — consistent with Rem's local-only constraint.

## How it applies to Rem
- Rem has mic (faster-whisper STT) + camera + reactive vision (qwen2.5vl on the 3090). A perception
  layer is mostly wiring: run a SER model on the captured user audio and/or Py-Feat on camera frames,
  emit a VAD estimate or emotion label, and inject it into the prompt (same hook the vision-describe
  text uses in `basic_memory_agent.py`).
- Recommended minimal first step: **dimensional SER** (audeering MSP-dim) on the user's turn → a
  valence/arousal reading → feeds the mood-state model (entry 02). It's cheap and the dimensional
  output is exactly what a persistent mood needs.
- Py-Feat's dual role (perceive user emotion + emit ARKit blendshapes) is worth evaluating as a single
  tool covering both this entry and entry 05.
- Status `evaluate`: nothing here is wired into Rem yet; these are the candidate building blocks.

## Sources
- [S1] GoEmotions: A Dataset of Fine-Grained Emotions — https://arxiv.org/abs/2005.00547
- [S2] SamLowe/roberta-base-go_emotions — https://huggingface.co/SamLowe/roberta-base-go_emotions
- [S3] speechbrain/emotion-recognition-wav2vec2-IEMOCAP — https://huggingface.co/speechbrain/emotion-recognition-wav2vec2-IEMOCAP
- [S4] audeering/wav2vec2-large-robust-12-ft-emotion-msp-dim — https://huggingface.co/audeering/wav2vec2-large-robust-12-ft-emotion-msp-dim
- [S5] AffectNet: A Database for Facial Expression, Valence, and Arousal — https://doi.org/10.1109/TAFFC.2017.2740923
- [S6] Py-Feat (facial expression analysis toolbox) — https://github.com/cosanlab/py-feat
- [S7] EmoNet — https://github.com/face-analysis/emonet
- [S8] DeepFace — https://github.com/serengil/deepface

## Status notes
Open question: does z want Rem to *react to his face/voice tone* (e.g. soften when he sounds tired)?
That's the payoff of this layer and the most "alive" perception upgrade. Confidence: HIGH that the
models work locally; UNTESTED on Rem's actual capture pipeline.

## Related
[[local-emotion-perception-models]] [[rem/voice_training_db/entries/auto-48c85a7411]] [[rem/persona_knowledge_db/entries/auto-48c85a7411]] [[04-emotion-controllable-local-tts]] [[auto-f2657c14b9]] [[auto-bf2992f6ed]] [[auto-cb23fc9c37]] [[rem/emotion_knowledge_db/INDEX]]
