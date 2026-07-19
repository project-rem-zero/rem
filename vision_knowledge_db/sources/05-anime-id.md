---
title: Anime character ID
project: rem
kb: vision
---

# Anime character ID

- gwern Danbooru AI directory: https://gwern.net/doc/ai/anime/danbooru/index
  - Danbooru2018 char-recognition dataset ~1M images / ~70k chars; AniSeg face detection; tagging ecosystem.
- DeepDanbooru (HF Space): https://huggingface.co/spaces/hysts/DeepDanbooru
  - Multi-label danbooru tagger incl character tags (rem_(re:zero)/ram_(re:zero)). WD14 = related/alternative tagger.
- Internal: ~/rem_likeness/ — CCIP (dghs-imgutils) + HSV hair blue/pink veto + WD14, yolov8x6_animeface.pt detector; thresholds.json (CCIP_T 0.14, prec 1.0 / rec 0.684, fp_ram 0, 22 refs).

## Related
[[05-anime-character-id-rem-vs-ram]] [[04_community_anime_voice]] [[06-user-face-recognition]] [[07-mekahime-amika-emotion-model]] [[11-owner-faceid-enrollment-z]] [[rem/persona_knowledge_db/sources/04-tsundere-devoted-but-savage-craft]] [[rem/persona_knowledge_db/sources/06-rp-models-datasets-safety]] [[15-avatar-framing-mekahime-match]]
