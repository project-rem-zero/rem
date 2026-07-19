---
title: Home Assistant Assist + LLM voice
project: rem
kb: home_ai
tags:
- home-assistant
- llm
- ollama
- voice-assistant
---

# Home Assistant Assist + LLM voice

- **Category/Tags:** voice-assistant | home-assistant, llm, ollama
- **Status:** verified
- **Date:** 2026-06-27

## Summary
Home Assistant (HA) "Assist" is the leading open, local-first voice stack for the smart home. A pipeline chains wake word -> speech-to-text -> a conversation agent (built-in intents or an LLM) -> text-to-speech, with each stage swappable as a separate service. Since the 2023 "Year of the Voice" push, Assist supports fully local voice and can hand open-ended queries to a local or cloud LLM that is allowed to call HA services.

## Key facts / findings
- The Assist loop: wake word fires, STT transcribes, a conversation agent picks an action, TTS speaks the reply; stages are wired over the Wyoming protocol so any one can be replaced [S5][S4].
- "Year of the Voice" was declared for 2023; Rhasspy creator Mike Hansen (synesthesiam) joined Nabu Casa full-time to lead it. By year-end voice control worked in 50+ languages, local [S3].
- Local engines: faster-whisper (STT) and Piper (TTS, runs on minimal hardware, fully offline). Speech-to-Phrase is a faster closed-vocabulary STT for a Raspberry Pi 4 [S4].
- LLM agents: Ollama (local), plus OpenAI, Anthropic, Google and OpenRouter cloud integrations act as conversation agents. Entities "exposed to Assist" give the LLM context and the ability to call services/actions; MCP adds external tools [S5].
- prefer_local_intents handles predefined commands ("turn on the lights") locally and only escalates unknown queries to the LLM, cutting latency [S5].
- Streaming TTS cut spoken-response latency ~9.5-13x; HA's own test ran Ollama gemma3:4b on an RTX 3090 + Piper on an i5 [S5].
- Voice Preview Edition (Voice PE) hardware launched Dec 19 2024 at $59 USD (current MSRP $69 USD / 59 EUR): ESP32-S3 (16MB flash, 8MB PSRAM), dual mics, XMOS XU316 (echo/noise cancel, AGC), internal speaker + 3.5mm out, Wi-Fi/BT 5.0, ESPHome firmware, Grove port [S1][S2].

## How it applies to Rem
- This is the clearest fix for Rem's home-control gap: Rem has no IoT control today. Status: **evaluate**.
- HA could run on the laptop (C2) or a Pi; Rem's qwen3:14b on l3e7 can register as HA's conversation agent (Ollama integration over Tailscale), so spoken/typed commands flowing through OLV could call real HA services.
- Voice PE (~$59) gives Rem cheap room satellites for far-field voice independent of the OLV browser tab, feeding the glance loop / OVERWATCH with presence and voice events.
- Keep heavy LLM inference on l3e7's 3090, not ricksanchez (thermal); HA's own RTX 3090 reference matches l3e7.

## Sources
- [S1] Home Assistant Voice Preview Edition (specs/price) — https://www.home-assistant.io/voice-pe/
- [S2] The era of open voice assistants has arrived — https://www.home-assistant.io/blog/2024/12/19/voice-preview-edition-the-era-of-open-voice/
- [S3] 2023: Home Assistant's year of Voice — https://www.home-assistant.io/blog/2022/12/20/year-of-voice/
- [S4] Wyoming protocol README — https://github.com/rhasspy/wyoming/blob/master/README.md
- [S5] Building the AI-powered local smart home — https://www.home-assistant.io/blog/2025/09/11/ai-in-home-assistant/

## Status notes
Price varies by region/retailer; launch was $59 USD, current official MSRP shows $69 USD / 59 EUR.

## Related
[[rem/home_ai_knowledge_db/sources/02-home-assistant-assist-llm-voice]] [[rem/home_ai_knowledge_db/entries/04-rhasspy-wyoming-offline-voice]] [[auto-b8fbf62081]] [[auto-85565b1472]] [[rem/home_ai_knowledge_db/INDEX]] [[rem/home_ai_knowledge_db/sources/04-rhasspy-wyoming-offline-voice]] [[auto-1c26a0ef7d]] [[rem/home_ai_knowledge_db/entries/05-willow-esp32-voice]]
