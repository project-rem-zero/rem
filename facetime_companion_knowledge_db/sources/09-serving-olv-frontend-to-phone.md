---
title: Sources — Serving the OLV frontend to a phone
project: rem
kb: facetime_companion
---

# Sources — Serving the OLV frontend to a phone
- [S1] MDN getUserMedia — https://developer.mozilla.org/en-US/docs/Web/API/MediaDevices/getUserMedia — secure-context only; mediaDevices undefined/TypeError on insecure pages; HTTPS/file:///localhost exceptions.
- [S2] Tailscale Funnel — https://tailscale.com/docs/features/tailscale-funnel — TLS-only; ts.net DNS names; ports 443/8443/10000; auto valid HTTPS certs; Serve = tailnet-only.

## Related
[[rem/facetime_companion_knowledge_db/entries/09-serving-olv-frontend-to-phone]] [[rem/facetime_companion_knowledge_db/sources/02-webrtc-fundamentals-ai-call]] [[rem/facetime_companion_knowledge_db/sources/05-getusermedia-camera-control-mobile]] [[rem/facetime_companion_knowledge_db/sources/08-barge-in-interruption-ai-call]] [[11-shipped-facetime-tailscale-serve-camera-flip]] [[rem/conversation_knowledge_db/sources/05-full-duplex-stacks-pipecat-livekit]] [[12-mobile-usable-wss-fullscreen-tapstart]] [[rem/conversation_knowledge_db/sources/13-audio-video-call-modality]]
