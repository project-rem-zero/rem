---
title: 'Stopping Self-Barge-In on Open-Mic Speakers: AEC vs Ducking for Voice Companions'
project: rem
kb: conversation
tags:
- aec
- barge-in
- double-talk
- echo-cancellation
- open-mic
---

# Stopping Self-Barge-In on Open-Mic Speakers: AEC vs Ducking for Voice Companions

- **Category/Tags:** barge-in | aec, echo-cancellation, open-mic, double-talk
- **Status:** evaluate
- **Date:** 2026-06-27

## Summary
When a voice companion plays its own TTS through speakers (no headphones), the mic re-captures that audio and the VAD/barge-in logic mistakes it for the user, causing self-interruption and STT transcribing the bot's own words. The fix is a layered one: enable the browser's `getUserMedia` `echoCancellation` (free, cancels loudspeaker crosstalk but imperfect), and where that leaks, add either a real acoustic-echo-cancellation (AEC) stage (libwebrtc APM/AEC3 or SpeexDSP, both needing the TTS as a time-aligned far-end reference) for full-duplex barge-in, or server-side ducking/half-duplex gating during playback - which is robust but kills the ability to interrupt. The hard case underneath all of this is double-talk (user and bot speaking at once), which degrades every AEC.

## Key facts / findings
- The WebRTC `echoCancellation` constraint is defined as reducing "crosstalk between the user's output device and their input device... by applying a filter that negates the sound being produced on the speakers from being included in the input track" - i.e. it targets actual loudspeaker playback, not only the remote peer stream [S1].
- That property is for *local* audio tracks only; tracks from an `RTCPeerConnection` never expose it because RTP carries no such info - confirming it operates on the locally rendered/captured signal [S1].
- It is enabled by default in Chrome, Firefox (since v46), and Safari 11, so an app gets it without asking - but implementations differ (Firefox applies it "very aggressively") and effectiveness is inconsistent across hardware [S2].
- Quality varies sharply by browser: Chrome best, Safari strong (esp. Apple HW), "Firefox's WebRTC AEC implementation is the least sophisticated." Failure modes: speakerphone use, reflective rooms (glass/tile), high volume, and a ~3-4 s AEC stabilization window at session start where cancellation is weakest [S3].
- The self-trigger loop is explicit: agent TTS -> speaker -> mic picks it up -> STT transcribes the TTS as "user input"; this is the root cause of self-barge-in on speakers [S3].
- The libwebrtc Audio Processing Module (APM/AEC3) is the standard open-source AEC. The classic Python binding (`webrtc-audio-processing`, xiongyihui) shipped only noise suppression, VAD, and AGC - no AEC - and is pre-alpha/Linux-only from 2018, so it is *not* a drop-in echo canceller [S6]. LiveKit's `livekit.rtc.apm` exposes AEC3 with an `echo_cancellation` flag and a reverse/render path; like all real AEC it must be fed the far-end (TTS) signal, time-aligned with capture, as a reference [S4].
- Double-talk is the hardest AEC design problem: when both ends speak, the adaptive filter must freeze/hold to avoid diverging, or it corrupts and stops cancelling - exactly the moment barge-in needs to work [S5].
- For a loudspeaker device the geometry is brutal: the speaker is closer to the mic than the user, so the near-end-to-echo ratio (NER) is "much less than 0 dB, more often even less than -10 dB," while reliable detection wants SNR a few dB above 0. Barge-in AEC also can't lean on non-linear residual-echo suppressors because they distort the wake/interrupt word; it must rely on linear adaptive filtering [S5].
- Ducking (cutting mic gain while the agent speaks) eliminates echo but disables barge-in - "acceptable for IVR... unacceptable for conversational agents." Middle grounds: partial ducking (10-20 dB) or echo-aware barge-in that distinguishes a real interruption from residual echo after AEC [S3].
- What frameworks do: Pipecat (Daily) handles AEC at the media-server level and its WebRTC transport bundles echo cancellation + noise reduction + AGC [S3][S7]. LiveKit uses client-side WebRTC AEC for conferencing and offers Krisp/ai-coustics plugins for enhanced cancellation; it warns *not* to double-process (don't run a cancellation model on already-cleaned audio) [S4]. Krisp enables acoustic echo cancellation by default and plugs into both Pipecat and LiveKit [S4].

## How it applies to Rem
- **Step 1 - turn on the free layer.** In OLV's browser `getUserMedia`, set `echoCancellation: true` (and `noiseSuppression: true`, `autoGainControl` as desired). Prefer Chromium over Firefox for Rem's tab - Chrome's AEC is materially better [S1][S3]. Critically, play Chatterbox TTS out the **same default output device** the browser AEC monitors, so the canceller actually has the playback as its reference; routing TTS to a different device defeats it.
- **Step 2 - accept the limits.** Browser AEC will still leak during the first few seconds, at high volume, and in echoey rooms, and double-talk will punch holes in it [S3][S5]. So echoCancellation alone is not enough to trust Silero VAD (threshold ~0.4) and native barge-in on speakers.
- **Step 3 - add a self-barge-in guard, not a hard mute.** Pure server-side ducking/half-duplex gating (ignore mic while TTS plays) is the simplest reliable fix and stops self-interruption outright - but it kills true barge-in, which is one of OLV's strengths. Prefer **partial ducking (10-20 dB)** or **echo-aware gating**: during active TTS, raise the effective barge-in bar (higher VAD threshold and/or require sustained speech), and only accept an interruption when mic energy exceeds the estimated residual-echo level [S3]. This keeps full-duplex feel while rejecting the bot's own voice.
- **Step 4 - if leakage persists, add a real AEC stage for full duplex.** Insert a native AEC ahead of STT/VAD, feeding Rem's TTS output as the time-aligned far-end reference: libwebrtc APM/AEC3 (e.g. via `livekit.rtc.apm` in Python) or SpeexDSP's echo canceller [S4][S5]. This is the only path that preserves genuine interrupt-while-she's-talking. Watch the ~800 ms voice-to-voice budget - AEC adds frame-aligned processing and reference-delay tuning - and don't stack it on top of an already-cancelling layer (LiveKit's double-processing warning) [S4].
- **Recommended hybrid for Rem-on-speakers:** browser `echoCancellation: true` + same-device TTS playback + echo-aware barge-in gating (partial duck during playback). Move to a native APM/AEC3 stage only if real-room testing still shows self-triggering. And note the trivial escape hatch: a headset eliminates the entire problem, so AEC effort is specifically the "speakers" mode cost.

## Sources
- [S1] MediaTrackSettings: echoCancellation property - MDN - https://developer.mozilla.org/en-US/docs/Web/API/MediaTrackSettings/echoCancellation
- [S2] getUserMedia() Audio Constraints - addpipe blog - https://blog.addpipe.com/getusermedia-audio-constraints/
- [S3] Voice AI Echo Cancellation: Causes, Fixes, and Best Practices - Coval - https://www.coval.ai/blog/voice-ai-echo-cancellation
- [S4] Noise & echo cancellation - LiveKit Documentation - https://docs.livekit.io/transport/media/noise-cancellation/
- [S5] Acoustic Echo Cancellation (AEC) Barge-In - VOCAL Technologies - https://vocal.com/echo-cancellation/aec-barge-in/
- [S6] webrtc-audio-processing - PyPI - https://pypi.org/project/webrtc-audio-processing/
- [S7] Transports - Pipecat Documentation - https://docs.pipecat.ai/pipecat/learn/transports

## Status notes
Confidence: high on the core mechanics (browser AEC cancels loudspeaker crosstalk but imperfectly; ducking vs full-duplex tradeoff; double-talk and negative-NER difficulty are well sourced). Medium on exact integration cost in OLV. Open follow-ups: (1) confirm Chrome routes app/tab audio through its AEC reference when TTS plays via the page vs a separate process - verify empirically with Rem's actual setup; (2) benchmark `livekit.rtc.apm` AEC3 (or `speexdsp-python`) latency against the 800 ms budget and find the right TTS-reference delay; (3) test whether Silero threshold-raising during playback alone suppresses self-barge-in well enough to skip a native AEC stage.

## Related
[[rem/facetime_companion_knowledge_db/entries/08-barge-in-interruption-ai-call]] [[rem/conversation_knowledge_db/entries/01-barge-in-interruption-aec]] [[rem/conversation_knowledge_db/sources/01-barge-in-interruption-aec]] [[rem/facetime_companion_knowledge_db/sources/08-barge-in-interruption-ai-call]] [[12-pipecat-livekit-turn-barge-in-impl]] [[rem/conversation_knowledge_db/entries/08-backchannel-fillers-overlap]] [[auto-53383893fe]] [[auto-0dd06cb7fe]]
