---
title: Sources — getUserMedia camera control on mobile
project: rem
kb: facetime_companion
---

# Sources — getUserMedia camera control on mobile
- [S1] MDN facingMode — https://developer.mozilla.org/en-US/docs/Web/API/MediaTrackConstraints/facingMode — values user/environment/left/right; exact fails if unavailable; WebRTC tracks omit it.
- [S2] MDN getUserMedia — https://developer.mozilla.org/en-US/docs/Web/API/MediaDevices/getUserMedia — flip example, stop track before switching, HTTPS requirement, TypeError otherwise.
- [S3] WebKit New <video> Policies for iOS — https://webkit.org/blog/6784/new-video-policies-for-ios/ — playsinline prevents fullscreen; autoplay only if muted; user-gesture = touchend/click/doubleclick/keydown.

## Related
[[rem/facetime_companion_knowledge_db/entries/05-getusermedia-camera-control-mobile]] [[rem/facetime_companion_knowledge_db/sources/09-serving-olv-frontend-to-phone]] [[rem/facetime_companion_knowledge_db/sources/02-webrtc-fundamentals-ai-call]] [[rem/facetime_companion_knowledge_db/sources/08-barge-in-interruption-ai-call]] [[rem/conversation_knowledge_db/sources/13-audio-video-call-modality]] [[rem/facetime_companion_knowledge_db/entries/09-serving-olv-frontend-to-phone]] [[11-shipped-facetime-tailscale-serve-camera-flip]] [[rem/facetime_companion_knowledge_db/sources/06-streaming-video-understanding-live-vlm]]
