---
title: WebRTC Fundamentals for an AI Call
project: rem
kb: facetime_companion
tags:
- datachannel
- getusermedia
- ice
- peerconnection
- webrtc
---

# WebRTC Fundamentals for an AI Call

- **Category/Tags:** webrtc | getusermedia, peerconnection, ice, datachannel
- **Status:** verified
- **Date:** 2026-06-27

## Summary
WebRTC gives a browser the primitives for a live call: getUserMedia to capture mic/camera, RTCPeerConnection to negotiate and stream media peer-to-peer, RTCDataChannel for arbitrary low-latency data, plus signaling and STUN/TURN/ICE to traverse NAT. Unlike WebSocket (TCP), WebRTC media rides UDP/SRTP with a jitter buffer and congestion control, making sub-second, real-time media feasible.

## Key facts / findings
- Capture: MediaDevices.getUserMedia() prompts for permission and resolves to a MediaStream of the requested tracks; it is available only in secure contexts (HTTPS) — otherwise navigator.mediaDevices is undefined and access throws TypeError [S1].
- Connection: a typical call follows a 13-step offer/answer flow — getUserMedia -> RTCPeerConnection + addTrack() -> createOffer()/setLocalDescription() -> exchange SDP via signaling -> setRemoteDescription() -> createAnswer() -> media flows once a candidate pair is chosen [S2].
- Signaling is out-of-band and undefined by WebRTC: you supply any channel (e.g. WebSocket) to exchange SDP offers/answers and ICE candidates [S2].
- ICE candidate types: host (direct IP), srflx (server-reflexive, via STUN — learns public IP:port), prflx (peer-reflexive), and relay (via TURN). UDP candidates are tried first because they're faster [S2].
- STUN is lightweight (discover your public address); TURN relays all traffic and is the fallback when direct/reflexive paths fail — more resource-intensive [S2].
- Data: RTCDataChannel runs over SCTP, is DTLS-encrypted, and supports reliable/ordered or unreliable/unordered modes via maxRetransmits / maxPacketLifeTime; default max message ~64 KB (most browsers 256 KB+) [S3].

## How it applies to Rem
- Move Rem's phone client to WebRTC for mic (and camera) media so audio gets UDP transport + jitter buffering — closer to the ~300 ms turn budget than a WebSocket/TCP audio pipe.
- Use a RTCDataChannel for control/telemetry (emotion, barge-in signals, transcripts) alongside the media tracks, avoiding a second socket.
- Rem already serves HTTPS (self-signed) at l3e7 over Tailscale — satisfies the secure-context requirement for getUserMedia [S1]. For off-mesh phone access, Tailscale Funnel gives a public HTTPS origin.
- Stand up a TURN server (e.g. coturn): peer-to-peer/STUN won't always traverse carrier-grade NAT on mobile, and TURN relay is the documented fallback [S2].

## Sources
- [S1] MDN — MediaDevices.getUserMedia() — https://developer.mozilla.org/en-US/docs/Web/API/MediaDevices/getUserMedia
- [S2] MDN — WebRTC connectivity (ICE/STUN/TURN/signaling) — https://developer.mozilla.org/en-US/docs/Web/API/WebRTC_API/Connectivity
- [S3] MDN — Using WebRTC data channels — https://developer.mozilla.org/en-US/docs/Web/API/WebRTC_API/Using_data_channels

## Status notes
All facts are direct MDN. Confidence high. Open question: whether OLV's current transport is WebSocket-based audio (likely) and the effort to bridge to WebRTC.

## Related
[[rem/facetime_companion_knowledge_db/entries/03-livekit-agents-ai-video-call]] [[rem/facetime_companion_knowledge_db/sources/02-webrtc-fundamentals-ai-call]] [[rem/facetime_companion_knowledge_db/sources/01-ai-video-call-ux-pattern]] [[rem/facetime_companion_knowledge_db/entries/01-ai-video-call-ux-pattern]] [[rem/facetime_companion_knowledge_db/entries/04-pipecat-realtime-agent-pipeline]] [[auto-85565b1472]] [[rem/conversation_knowledge_db/entries/05-full-duplex-stacks-pipecat-livekit]] [[rem/conversation_knowledge_db/sources/05-full-duplex-stacks-pipecat-livekit]]
