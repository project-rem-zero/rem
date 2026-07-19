---
title: 'SHIPPED: Firefox-Android voice-in (push-to-talk), TTS playback, and self-view
  PiP fixed'
project: rem
kb: facetime_companion
tags:
- autoplay
- firefox-android
- mobile
- olv
- project
- push-to-talk
- tts
- vad
---

# SHIPPED: Firefox-Android voice-in (push-to-talk), TTS playback, and self-view PiP fixed

- **Category/Tags:** project | olv, mobile, firefox-android, vad, push-to-talk, tts, autoplay, getusermedia, self-view, shipped
- **Status:** adopted
- **Date:** 2026-06-27

## Summary
After entry 12 made the phone client load and connect, three usability bugs remained on **Firefox-Android (Pixel 9 Pro)**: (1) Rem could not hear the owner, (2) her TTS playback was buggy, (3) the self-view camera PiP had disappeared. All three were fixed in the mobile layer only (`assets/rem-mobile*`) — the brain/GPU/persona artifacts were not touched and no backend restart was needed. The headline fix is a **push-to-talk** button, because OLV's always-on VAD (silero via AudioWorklet + onnxruntime-WASM) is unreliable on Firefox-Android. Validated with a headless Firefox mobile harness through the real `:8443`, and confirmed server-side (a PTT send made the server run ASR + honor a barge-in interrupt).

## Key facts / findings
- **Voice-in (Issue 1).** OLV runs voice detection CLIENT-SIDE: silero-VAD in an AudioWorklet backed by onnxruntime-web (WASM). That combination is flaky on Firefox-Android (AudioWorklet/WASM/mic-samplerate quirks), so speech frequently never reaches the server's faster-whisper. The harness confirmed the protocol: `useSendAudio` chunks a Float32 buffer into 4096-sample frames and sends `{type:"mic-audio-data",audio:[...]}` then `{type:"mic-audio-end"}`; the server (`websocket_handler._handle_audio_data`) appends raw float32 to a per-client buffer assumed to be **16 kHz mono**, and `mic-audio-end` triggers ASR.
- **PTT fix (Issue 1).** Added a big "Talk" button (bottom-center). Hold to record, release to send. It captures the mic via getUserMedia, records through a ScriptProcessorNode (more reliable on Firefox than AudioWorklet), resamples to 16 kHz mono (linear), and sends the IDENTICAL `mic-audio-data` + `mic-audio-end` frames over the app's own websocket (captured as `window.__remWS` in the pre-bundle shim). On press it also sends `{type:"interrupt-signal"}` for barge-in. The server pipeline is unchanged; PTT just substitutes for the broken client VAD. The native VAD mic remains for Chrome.
- **TTS (Issue 2).** Playback is `new Audio("data:audio/wav;base64,...")` gated on `canplaythrough`; lip-sync uses a separate Web Audio handler. On Firefox-Android `canplaythrough` is unreliable unless `preload=auto` and the element is explicitly loaded, and the lip-sync AudioContext gets suspended when the tab backgrounds — both cause silence/stutter. Fix (no bundle edit): the pre-bundle shim wraps `window.Audio` to force `preload=auto` + `playsinline` + `load()` on every clip, and the mobile layer resumes ALL tracked AudioContexts on focus/visibility/touch (keep-alive).
- **Self-view (Issue 3).** The Chakra camera panel that showed the owner's own feed gets trapped off-screen in the mobile layout — measured at x:-544 — because an ancestor stacking/transform defeats `position:fixed` on the PiP. Fix: hide the Chakra panel and render our OWN `<video id=rem-selfview>` fed by the camera stream (captured in the pre-bundle getUserMedia wrapper as `window.__remCamStream`), pinned bottom-left above the controls inside the safe area, mirrored for the front camera, and following the front/back flip.
- **Firefox-specific:** PTT exists because Firefox-Android's AudioWorklet+onnx-WASM VAD is unreliable; the Audio preload/playsinline/load hardening + AudioContext-resume target Firefox's stricter autoplay/suspend; the self-view rebuild sidesteps Firefox's handling of fixed elements inside transformed ancestors. None of these are needed on desktop (all scoped behind `(max-width:820px),(pointer:coarse)` + a touch/coarse JS guard).

## How it applies to Rem
- Files (frontend `~/ai-character/avatar/Open-LLM-VTuber/frontend/`, served live, no restart):
  - `assets/rem-mobile-pre.js` — now also captures `window.__remWS` (client socket), `window.__remCamStream` (camera), and hardens `window.Audio`.
  - `assets/rem-mobile.js` — adds push-to-talk (record->resample 16k->send mic-audio-data/end + barge-in), the `#rem-selfview` PiP, and an AudioContext keep-alive.
  - `assets/rem-mobile.css` — `#rem-ptt` pill (bottom-center, red pulsing while recording), `#rem-selfview` (bottom-left PiP, mirrored), `#rem-toast`; the broken Chakra self-view rule removed.
- Owner steps (Firefox/Android, Tailscale on): open `https://ricksanchez.tail33ae98.ts.net:8443` -> tap "Tap to start Rem" -> **HOLD the blue Talk button while speaking, release to send**. Camera (top-right) shows your self-view (bottom-left); Flip (bottom-right) switches front/back.
- Verified @ 412x915 DPR 2.625 through the real :8443 (Firefox UA): PTT hold->record, release-> server logged `Transcribing audio input...` + interrupt honored (WS frames: interrupt-signal x1, mic-audio-data x6, mic-audio-end x1); self-view bound a live 640x480 mirrored stream bottom-left; controls do not overlap; desktop unchanged.
- Revert: `cp frontend/.facetime_backup_20260627-141516/rem-mobile* frontend/assets/` (index.html + main-remfix2.js untouched).

## Sources
- [S1] Open-LLM-VTuber README — client-side VAD (silero via AudioWorklet/onnxruntime-web) — https://github.com/Open-LLM-VTuber/Open-LLM-VTuber
- [S2] MDN — ScriptProcessorNode (deprecated but widely supported; used over AudioWorklet for Firefox reliability) — https://developer.mozilla.org/en-US/docs/Web/API/ScriptProcessorNode
- [S3] MDN — HTMLMediaElement.canplaythrough / preload behavior — https://developer.mozilla.org/en-US/docs/Web/API/HTMLMediaElement/canplaythrough_event
- [S4] MDN — Autoplay guide / AudioContext.resume on gesture — https://developer.mozilla.org/en-US/docs/Web/Media/Autoplay_guide
- [S5] MDN — position:fixed containing block is a transformed ancestor (why the PiP was trapped) — https://developer.mozilla.org/en-US/docs/Web/CSS/position#fixed_positioning

## Status notes
Adopted/live 2026-06-27. PTT is the dependable Firefox-Android mic path; always-on VAD was judged not reliably fixable on Firefox-Android quickly. Validated via headless Firefox harness + server logs; physical-phone audible-TTS and real-mic transcription quality are the remaining real-device checks. PTT uses tap/hold via pointer events; if a future device misbehaves with hold, the same handler can fall back to tap-to-toggle.

## Related
[[14-firefox-tts-glitch-blob-url-fix]] [[12-mobile-usable-wss-fullscreen-tapstart]] [[11-shipped-facetime-tailscale-serve-camera-flip]] [[rem/facetime_companion_knowledge_db/entries/09-serving-olv-frontend-to-phone]] [[rem/conversation_knowledge_db/entries/01-barge-in-interruption-aec]] [[auto-105a4e3437]] [[11-olv-proactive-speak-and-ev-trigger]] [[rem/home_ai_knowledge_db/entries/02-home-assistant-assist-llm-voice]]
