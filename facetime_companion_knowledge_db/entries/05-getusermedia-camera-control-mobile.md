---
title: getUserMedia Camera Control on Mobile Web
project: rem
kb: facetime_companion
tags:
- camera-switch
- facingmode
- ios-safari
- mobile
- secure-context
---

# getUserMedia Camera Control on Mobile Web

- **Category/Tags:** mobile | facingmode, camera-switch, ios-safari, secure-context
- **Status:** verified
- **Date:** 2026-06-27

## Summary
On mobile the camera is chosen with the facingMode constraint ("user" front / "environment" rear). Switching cameras live means re-requesting a stream (stop the old track, getUserMedia again, or replaceTrack on the peer connection). getUserMedia needs a secure context, and iOS Safari adds strict autoplay/inline rules that must be satisfied or video silently fails.

## Key facts / findings
- facingMode is a ConstrainDOMString accepting "user", "environment", "left", "right"; pass it inside a constraints object, not video: true [S1].
- Strictness: a bare string or { ideal: ... } is a preference (browser falls back if unavailable); { exact: "environment" } fails the request if no such camera exists [S1]. RTP carries no facing info, so WebRTC-received tracks never expose this property [S1].
- Switching: MDN's own example flips facingMode between "user"/"environment" and notes you "may need to stop the current track before switching cameras" — call track.stop(), then getUserMedia with the new constraint [S2]. On a live call, prefer RTCRtpSender.replaceTrack() to swap without renegotiation.
- Secure context: getUserMedia is HTTPS-only; without it navigator.mediaDevices is undefined and the call throws TypeError. Permission requires a top-level secure origin [S2].
- iOS Safari quirks: the <video> must have playsinline or it force-enters fullscreen on iPhone; autoplay is allowed only if muted or the media has no audio track, and an autoplaying element pauses when off-screen or if it gains/unmutes audio without a user gesture [S3].
- A "user gesture" on iOS means the JS call resulted directly from a touchend, click, doubleclick, or keydown handler [S3]. iOS typically keeps only one camera active at a time, so reliably release the current track before opening the other facing mode [S2].

## How it applies to Rem
- Rem's phone client should default to facingMode: "user" (selfie view, so Rem "sees" the user's face for qwen2.5vl) with a flip control to "environment" for showing surroundings.
- Use { ideal: "user" } not { exact: ... } to avoid OverconstrainedError on odd devices; if on an active RTCPeerConnection, swap via replaceTrack() instead of tearing down [S1][S2].
- The avatar <video>/canvas and any camera preview must set playsinline autoplay muted and start media from a tap, or iOS Safari will break the call [S3].
- Rem's HTTPS (self-signed today; Funnel for public) already meets the secure-context requirement [S2].

## Sources
- [S1] MDN — MediaTrackConstraints.facingMode — https://developer.mozilla.org/en-US/docs/Web/API/MediaTrackConstraints/facingMode
- [S2] MDN — MediaDevices.getUserMedia() — https://developer.mozilla.org/en-US/docs/Web/API/MediaDevices/getUserMedia
- [S3] WebKit — New <video> Policies for iOS — https://webkit.org/blog/6784/new-video-policies-for-ios/

## Status notes
MDN + WebKit are authoritative. Confidence high. The "one camera active at a time" behavior is widely reported and consistent with iOS resource handling; treat stop-before-switch as the safe default.

## Related
[[rem/facetime_companion_knowledge_db/sources/05-getusermedia-camera-control-mobile]] [[rem/facetime_companion_knowledge_db/entries/09-serving-olv-frontend-to-phone]] [[11-shipped-facetime-tailscale-serve-camera-flip]] [[07-privacy-always-watching-companion]] [[rem/facetime_companion_knowledge_db/sources/09-serving-olv-frontend-to-phone]] [[auto-dec89c7550]] [[auto-749d27e052]] [[rem/facetime_companion_knowledge_db/entries/02-webrtc-fundamentals-ai-call]]
