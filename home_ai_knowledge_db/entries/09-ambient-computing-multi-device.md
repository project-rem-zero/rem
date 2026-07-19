---
title: Multi-Device Orchestration / Ambient Computing
project: rem
kb: home_ai
tags:
- ambient
- matter
- multi-device
- presence-routing
- voice-satellites
---

# Multi-Device Orchestration / Ambient Computing

- **Category/Tags:** ambient | multi-device, presence-routing, matter, voice-satellites
- **Status:** verified
- **Date:** 2026-06-27

## Summary
Ambient computing is the vision of technology embedded invisibly in the environment that you interact with naturally, "blending into the background" so attention stays on people, not devices [S5]. For an assistant, this means one continuous experience that follows the user across rooms and devices, driven by presence and awareness rather than a single wake-word box. The enabling pieces are presence/proximity sensing, device-to-device routing, follow-me audio, an interoperability layer (Matter), and lightweight room "satellites."

## Key facts / findings
- Google frames ambient computing as tech that should be "bland and boring, not striking," fading into the background and earning trust by being "interested in people" before offering suggestions [S5].
- Amazon's Alexa+ pushes "ambient AI experiences that fade into the background." Its Omnisense platform fuses camera (13 MP), audio, ultrasound, Wi-Fi radar, accelerometer and Wi-Fi CSI for presence/proximity [S2].
- Presence-driven behavior is concrete: "Alexa recognizes when you walk up to the device, greets you, and shows you the information you want," and can trigger routines when it recognizes a specific person [S2].
- Matter is an IP-based interoperability standard maintained by the Connectivity Standards Alliance (CSA), running over Wi-Fi and the Thread low-power mesh (BLE for commissioning), emphasizing responsive local control and cross-brand interop [S1].
- Voice satellites (Wyoming protocol) turn cheap devices (Raspberry Pi, ESP32) into per-room endpoints; wake-word runs locally so only post-wake audio streams, and replies play back on the originating room's speaker [S3][S4].

## How it applies to Rem
- Rem already implements the core ambient pattern: cross-device active-presence routing means she speaks on whichever machine z is at — the "follow me" idea, done over Tailscale instead of Echo MRM.
- OVERWATCH (5-min screenshot/webcam beacons -> VLM on l3e7, injected only during a voice session) is Rem's privacy-bounded version of Omnisense-style ambient sensing [S2]; her glance loop is the perceive->decide->maybe-act cadence.
- Future: room "satellites" (Wyoming-style, wake-word local) [S3][S4] would let Rem hear z in any room while keeping audio local; Matter [S1] is the standard path if Rem ever drives lights/devices as part of proactive acts.

## Sources
- [S1] Build With Matter — CSA — https://csa-iot.org/all-solutions/matter/
- [S2] Amazon's Echo Dot Max & Echo Studio for Alexa+ (Omnisense, ambient AI) — https://www.aboutamazon.com/news/devices/amazon-new-echo-devices-alexa-plus
- [S3] wyoming-satellite (remote voice satellite) — https://github.com/rhasspy/wyoming-satellite
- [S4] Wyoming Protocol — Home Assistant — https://www.home-assistant.io/integrations/wyoming/
- [S5] Mastering Ambiance: Human-Centered Ambient Home Tech — Google Design — https://design.google/library/mastering-ambiance-ambient-computing

## Status notes
Presence routing + ambient sensing are adopted/live in Rem; Matter and room voice satellites are evaluate-stage (not yet wired in).

## Related
[[rem/home_ai_knowledge_db/sources/09-ambient-computing-multi-device]] [[rem/proactivity_knowledge_db/sources/15-ambient-presence-driven-proactivity]] [[rem/proactivity_knowledge_db/entries/15-ambient-presence-driven-proactivity]] [[rem/home_ai_knowledge_db/entries/01-jarvis-cortana-ambient-pattern]] [[rem/home_ai_knowledge_db/sources/01-jarvis-cortana-ambient-pattern]] [[13-overwatch-ambient-awareness]] [[12-cross-device-active-presence-routing]] [[rem/proactivity_knowledge_db/sources/03-lifestyle-context-awareness]]
