---
title: Barge-in / interruption on an AI call
project: rem
kb: facetime_companion
tags:
- barge-in
- echo-cancellation
- full-duplex
- latency
- vad
---

# Barge-in / interruption on an AI call

- **Category/Tags:** barge-in | vad, echo-cancellation, full-duplex, latency
- **Status:** verified
- **Date:** 2026-06-27

## Summary
"Barge-in" lets a user interrupt the AI mid-sentence by simply speaking, the way humans do on a phone call. It requires three things working together: full-duplex audio (mic stays open while TTS plays), low-latency voice activity detection (VAD) that fires the instant speech starts, and acoustic echo cancellation (AEC) so the AI's own playing voice isn't mistaken for the user talking. When VAD detects user speech, the app stops TTS playback immediately and starts capturing the new utterance.

## Key facts / findings
- AEC is a browser-provided audio constraint. MDN defines echo cancellation as a feature that "attempts to reduce or eliminate crosstalk between the user's output device and their input device... apply a filter that negates the sound being produced on the speakers from being included in the input track generated from the microphone" [S1].
- The three relevant getUserMedia audio constraints are echoCancellation, noiseSuppression, and autoGainControl; all are settable booleans ([true,false] capability) [S2]. echoCancellation can also take "all" or "remote-only" [S3].
- VAD in browser is practical client-side: @ricky0123/vad-web runs the Silero VAD model via ONNX Runtime Web, firing onSpeechStart / onSpeechEnd and returning 16 kHz Float32Array segments entirely client-side, no server round-trip [S4]. Tunables that affect interruption feel: speech-probability threshold, negative-speech threshold, and redemption frames (silence frames before ending a segment) [S5].
- Open-LLM-VTuber (OLV) ships barge-in natively: it advertises "hands-free voice interaction, voice interruption," and specifically "Voice interruption without headphones (AI won't hear its own voice)" [S5].
- Gotcha: phone loudspeaker output can defeat browser AEC, because the speaker is loud and far from the mic, leaking the AI's voice back into the mic and causing false interruptions or self-transcription. Mitigations: use headphones/earbuds, keep volume modest, or do server-side echo handling. Browser AEC is tuned and most reliable for the earpiece/headset path.

## How it applies to Rem
- OLV's native barge-in covers Rem's stack already; mic/VAD work in her in-browser 3D runtime today. Keep echoCancellation:true, noiseSuppression:true, autoGainControl:true in the getUserMedia call.
- For a phone "call" with Rem, prefer earbuds so AEC holds; on loudspeaker, expect Rem to occasionally hear herself. Tune redemption frames / speech threshold to trade interruption speed vs. false triggers. This connects to Rem's conversation_kb AEC-vs-ducking work (self-barge-in on open-mic speakers).
- Streaming TTS (already in use) is what makes stop-on-speech feel instant: stop the audio buffer the moment onSpeechStart fires and flush the pending TTS queue.

## Sources
- [S1] MediaTrackSettings: echoCancellation — https://developer.mozilla.org/en-US/docs/Web/API/MediaTrackSettings/echoCancellation
- [S2] Capabilities, constraints, and settings — https://developer.mozilla.org/en-US/docs/Web/API/Media_Capture_and_Streams_API/Constraints
- [S3] MediaTrackConstraints: echoCancellation — https://developer.mozilla.org/en-US/docs/Web/API/MediaTrackConstraints/echoCancellation
- [S4] ricky0123/vad-web — https://github.com/ricky0123/vad
- [S5] Open-LLM-VTuber — https://github.com/Open-LLM-VTuber/Open-LLM-VTuber

## Status notes
Verified by WebFetch on 2026-06-27. Loudspeaker-AEC failure is well-established WebRTC behavior; headphones remain the robust path.

## Related
[[rem/conversation_knowledge_db/entries/01-barge-in-interruption-aec]] [[11-aec-barge-in-without-headphones]] [[rem/conversation_knowledge_db/sources/01-barge-in-interruption-aec]] [[rem/facetime_companion_knowledge_db/sources/08-barge-in-interruption-ai-call]] [[rem/conversation_knowledge_db/sources/13-audio-video-call-modality]] [[rem/facetime_companion_knowledge_db/sources/01-ai-video-call-ux-pattern]] [[auto-0dd06cb7fe]] [[rem/facetime_companion_knowledge_db/entries/01-ai-video-call-ux-pattern]]
