---
title: 'Source: Local emotion-perception models (text / voice / face)'
project: rem
kb: emotion
---

# Source: Local emotion-perception models (text / voice / face)

- **GoEmotions** — https://arxiv.org/abs/2005.00547 ; model `SamLowe/roberta-base-go_emotions` (MIT) — https://huggingface.co/SamLowe/roberta-base-go_emotions
- **SpeechBrain SER (categorical, IEMOCAP)** — https://huggingface.co/speechbrain/emotion-recognition-wav2vec2-IEMOCAP
- **audeering wav2vec2 (dimensional arousal/dominance/valence)** — https://huggingface.co/audeering/wav2vec2-large-robust-12-ft-emotion-msp-dim
- **AffectNet (FER + valence-arousal dataset)** — https://doi.org/10.1109/TAFFC.2017.2740923
- **Py-Feat (MIT facial toolbox: AUs, emotion, VA, head pose, gaze, 52 ARKit blendshapes)** — https://github.com/cosanlab/py-feat

## Key takeaways
- All run locally (CPU or 3090), satisfying Rem's local-only constraint.
- Best single first step for Rem = **dimensional SER** (audeering MSP-dim) on z's voice turn → a
  valence/arousal reading that feeds a VA mood vector (entries 02-03).
- **Py-Feat is dual-purpose:** it perceives the user's emotion AND emits 52 ARKit blendshapes — a
  possible single tool spanning perception (entry 01) and avatar expression (entry 05).
- Text option (`roberta-base-go_emotions`, ONNX) is the cheapest if only typed input is read; collapse
  28 classes to Ekman-6 or a valence bucket for control.

## Related
[[01-perceiving-user-emotion]] [[04-emotion-controllable-local-tts]] [[auto-cb23fc9c37]] [[rem/persona_knowledge_db/sources/08-multichannel-persona-coherence]] [[rem/voice_training_db/entries/auto-48c85a7411]] [[05-emotion-driven-avatar-motion]] [[07-mekahime-amika-emotion-model]] [[09-rem-live-emotion-stack]]
