---
title: Barge-in / Interruption Handling (and Echo Cancellation)
project: rem
kb: conversation
tags:
- aec
- barge-in
- ducking
- echo-cancellation
- interruption
- silero-vad
---

# Barge-in / Interruption Handling (and Echo Cancellation)

- **Category/Tags:** barge-in | interruption, aec, echo-cancellation, silero-vad, ducking
- **Status:** verified
- **Date:** 2026-06-27

## Summary
Barge-in = letting the user start talking while the avatar is speaking, detecting it, and stopping
TTS playback (and ideally LLM generation) immediately so the turn passes back to the user. The hard
sub-problem is that the microphone hears the avatar's own voice through the speakers ("double-talk"),
so naive VAD triggers on Rem's own output. Open-LLM-VTuber (OLV), Rem's base, supports barge-in
natively; the audio-coupling problem is solved either by headphones/ducking or by acoustic echo
cancellation (AEC). This is the cheapest large conversational win and is already LIVE on Rem.

## Key facts / findings
- **OLV has barge-in natively — VERIFIED in our live install.** OLV's own tagline is "hands-free voice
  interaction, voice interruption, and Live2D ... running locally" [S1]. Release notes: "No more
  tokens will be generated after interruption" — i.e. interruption also halts LLM generation, not just
  audio playback [S1]. Rem's live `conf.yaml` has `vad_model: silero_vad` and `interrupt_method: user`
  set on the agent [internal: live conf.yaml]. So barge-in is enabled in OUR install, confirmed.
- **OLV's detection is two-tier:** browser-side VAD using the `ricky0123/vad-web` library (Silero ONNX
  in-browser) decides when the user is speaking, plus a server-side `SileroVAD` class implementing the
  VAD interface to gate transcription [S1]. When user speech is detected mid-response, the frontend
  signals interrupt → backend stops streaming TTS and stops generating tokens.
- **The double-talk problem (mic hears the avatar).** On a single speaker+mic device the near-end
  (user) to playback (TTS) ratio is often < -10 dB, far below the > 0 dB a naive detector needs, so
  AEC is required to barge-in over a loudspeaker [S2]. Standard WebRTC AEC needs two time-aligned
  streams: mic capture and the playback reference signal; it subtracts expected playback from the mic
  input and must stay robust under double-talk without the adaptive filter diverging [S3].
- **Cheap server-side alternative to full AEC: audio ducking.** Simply do not send mic audio to STT
  while TTS is playing, then wait a brief 200–500 ms after playback stops before re-arming STT so
  residual echo decays [S3]. Tradeoff: pure ducking disables true barge-in (you can't interrupt if the
  mic is muted), so production barge-in usually needs real AEC OR the user wears headphones (which
  removes acoustic coupling entirely — the simplest fix for a desktop companion).
- **Min-duration gate matters.** Robust hand-built pipelines add a 200–300 ms minimum-speech gate
  before cancelling TTS so a cough or a single "um" doesn't kill Rem mid-sentence [internal:
  MEMORY/companion-arch-research]. OLV's Silero block does this via `required_hits`/`smoothing_window`
  (see entry 02).

## How it applies to Rem
- **Already LIVE.** Silero VAD was enabled in OLV's uv env and `conf.yaml` `vad_model: silero_vad`
  (was `null`); the user can talk over Rem and she stops [internal: MEMORY/tools-radar, "Barge-in LIVE
  2026-06-26"]. Install gotcha recorded: `silero-vad` pulled torchaudio 2.11 incompatible with the
  env's torch 2.10.0+cu128 → fixed by pinning `torchaudio==2.10.0` (cu128 index). Revert =
  `vad_model: null`.
- **Open echo-coupling question for Rem.** Rem runs on rick (Linux) with the avatar's voice on
  speakers. If the user is NOT on headphones, the mic will hear Chatterbox output. Verify whether OLV's
  browser path uses the browser's built-in WebRTC AEC (`echoCancellation: true` on getUserMedia) — this
  is the likely reason it works today without a dedicated AEC stage. If self-barge-in (Rem interrupting
  herself) ever appears, this is the cause; fix = ensure browser AEC is on, or add server-side ducking
  with a 300 ms re-arm, or recommend headphones.
- Components: OLV `conf.yaml` (`vad_config`, `interrupt_method`), browser `vad-web`, server `SileroVAD`,
  Chatterbox playback `rem-chatterbox.service` :9890.

## Sources
- [S1] Open-LLM-VTuber — GitHub README + releases — https://github.com/Open-LLM-VTuber/Open-LLM-VTuber
- [S2] VOCAL Technologies — AEC Barge-In (NER < -10 dB on speaker devices) — https://vocal.com/echo-cancellation/aec-barge-in/
- [S3] Coval — Voice AI Echo Cancellation: causes, fixes, best practices (WebRTC AEC mic+ref streams; ducking + 200-500 ms re-arm) — https://www.coval.ai/blog/voice-ai-echo-cancellation

## Status notes
verified = OLV native barge-in confirmed and enabled in Rem's live install. The only un-closed item is
whether acoustic echo from the speaker is handled by browser AEC vs needs server-side ducking — test
without headphones (open question).

## Related
[[rem/conversation_knowledge_db/sources/01-barge-in-interruption-aec]] [[rem/facetime_companion_knowledge_db/entries/08-barge-in-interruption-ai-call]] [[11-aec-barge-in-without-headphones]] [[rem/facetime_companion_knowledge_db/sources/08-barge-in-interruption-ai-call]] [[12-pipecat-livekit-turn-barge-in-impl]] [[rem/conversation_knowledge_db/entries/10-rem-live-conversation-stack]] [[rem/conversation_knowledge_db/entries/02-vad-models-silero-ten-webrtc]] [[11-olv-proactive-speak-and-ev-trigger]]
