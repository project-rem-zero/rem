---
title: Willow — ESP32-S3 voice hardware + Willow Inference Server (WIS)
project: rem
kb: home_ai
tags:
- esp32-s3
- home-assistant
- local-stt
- project
- voice-satellite
---

# Willow — ESP32-S3 voice hardware + Willow Inference Server (WIS)

- **Category/Tags:** project | esp32-s3, voice-satellite, local-stt, home-assistant
- **Status:** evaluate
- **Date:** 2026-06-27

## Summary
Willow (by Tovera) is an open-source, self-hosted far-field voice assistant built on the cheap ESP32-S3-BOX hardware family, marketed as a private Echo/Google Home alternative. It pairs with the optional Willow Inference Server (WIS), a GPU-accelerated local STT/TTS/LLM backend (Whisper + XTTS). The hardware/latency story is genuinely strong, but both repos appear to have stalled: the last Willow release was 0.4.2 on Feb 12, 2025, and WIS shows no releases and broken repo activity panels.

## Key facts / findings
- Latency claim (verified exact wording): "From end of speech to action completed in 500ms or less," pitched as faster than Alexa/Echo or Google Home [S1].
- Hardware: ESP32-S3-BOX family, incl. ESP32-S3-BOX-3 (LCD + touchscreen); ~$50 USD per unit plus USB-C power [S1].
- Wake word: on-device "Hi ESP" or "Alexa" (user-selectable); on-device command recognition possible without a server [S1][S2].
- Integration: Home Assistant, openHAB, and generic REST (any endpoint accepting an HTTP POST) [S1].
- Willow repo: 3.1k stars, 120 forks; latest release 0.4.2 dated Feb 12 (2025); release cadence ran May 2024 -> Feb 2025, then went quiet [S2][S3].
- WIS: "highly optimized language inference server supporting ASR/STT, TTS, and LLM across WebRTC, REST, and WS"; 507 stars; STT = Whisper base/medium/large-v2 via CTranslate2; TTS = XTTS (Coqui) [S4].
- WIS measured STT latency: RTX 4090 + large-v2 = ~140ms for 3.84s audio (27x realtime); GTX 1060 = ~1114ms (3x). Needs >=6GB VRAM for ASR+TTS [S4].
- WIS maintenance: no published releases; repo activity/contributor panels erroring — effectively stalled [S4].

## How it applies to Rem
- Best fit: a cheap ESP32-S3-BOX-3 as a room satellite to extend Rem beyond the browser (offline wake word + far-field mic), which Rem currently lacks.
- Offload path: point Willow at WIS on l3e7's RTX 3090 for fast local Whisper STT (140ms-class), keeping heavy GPU work off the overheating ricksanchez 4090, then bridge transcripts into OLV over Tailscale.
- Caveat: stalled upstream is a real risk. Consider Willow only as hardware + inspiration; for a maintained 2026 path, evaluate Home Assistant's own Voice/Wyoming satellites with WIS or faster-whisper as the STT backend instead.

## Sources
- [S1] Willow project site (heywillow.io) — https://heywillow.io/
- [S2] toverainc/willow GitHub — https://github.com/toverainc/willow
- [S3] Willow releases — https://github.com/toverainc/willow/releases
- [S4] Willow Inference Server GitHub — https://github.com/toverainc/willow-inference-server

## Status notes
Status = evaluate, leaning rejected-as-product due to ~16-month release gap (last 0.4.2, Feb 2025) and stalled WIS; the architecture/latency targets remain a useful reference.

## Related
[[rem/home_ai_knowledge_db/sources/05-willow-esp32-voice]] [[auto-55ba819d7a]] [[rem/home_ai_knowledge_db/entries/04-rhasspy-wyoming-offline-voice]] [[auto-105a4e3437]] [[auto-024c904fa9]] [[auto-8ac2ba25a7]] [[rem/conversation_knowledge_db/sources/04-latency-budget-voice-to-voice]] [[rem/conversation_knowledge_db/entries/04-latency-budget-voice-to-voice]]
