---
title: Serving the Open-LLM-VTuber web frontend to a phone
project: rem
kb: facetime_companion
tags:
- frontend
- pwa
- secure-context
- tailscale-funnel
- three-vrm
---

# Serving the Open-LLM-VTuber web frontend to a phone

- **Category/Tags:** frontend | secure-context, tailscale-funnel, pwa, three-vrm
- **Status:** verified
- **Date:** 2026-06-27

## Summary
A phone browser will only grant mic/camera over a secure context, so the OLV frontend must be served over real HTTPS with a trusted certificate. Self-signed certs work on desktop after manual trust but are painful on mobile. The clean fix is Tailscale Serve (tailnet-only HTTPS) or Tailscale Funnel (public HTTPS), both of which hand you a valid *.ts.net certificate that mobile Safari/Chrome accept without warnings, unlocking getUserMedia and the WebGL/three-vrm avatar.

## Key facts / findings
- Secure context is mandatory: getUserMedia() "is a powerful feature that can only be used in secure contexts; in insecure contexts, navigator.mediaDevices is undefined," and calling it throws a TypeError [S1].
- The only secure-context exceptions are HTTPS, the file:/// scheme, or localhost [S1]. A phone hitting another machine's LAN IP over plain HTTP is not secure — mic/camera silently unavailable.
- Self-signed certs: desktop browsers let you click through/trust, but mobile requires installing the cert into the OS trust store; until then mic/camera prompts won't appear. A genuinely trusted cert removes this entirely.
- Tailscale Funnel gives a public hostname with a valid cert: "Funnel only works over TLS-encrypted connections," "can only use DNS names in your tailnet's domain (tailnet-name.ts.net)," "can only listen on ports 443, 8443, and 10000," and Tailscale "will create valid HTTPS certificates for your tailnet" (Let's Encrypt automation, local TLS termination) [S2].
- Tailscale Serve is the tailnet-only equivalent — same valid ts.net cert, but reachable only by your own devices, not the public internet [S2].
- PWA: add-to-home-screen with a manifest display:"standalone" gives a fullscreen, chromeless avatar "call." The three-vrm/WebGL avatar renders on the phone GPU.

## How it applies to Rem
- l3e7 is already reachable at https://l3e7.tail33ae98.ts.net and can do Funnel — so the self-signed pain is fixable today. Run tailscale serve (if z's phone is on the tailnet) or tailscale funnel (if not) pointed at the OLV frontend port; either yields a valid ts.net cert so mobile grants mic + camera with no warning.
- Because Funnel is locked to 443/8443/10000, map OLV's port to one of those (e.g. tailscale funnel 443 -> local OLV).
- Goal flow: z opens https://l3e7.tail33ae98.ts.net on his phone -> browser trusts the cert -> mic/camera prompt appears -> three-vrm Rem renders -> barge-in voice chat (entry 08). Add a web manifest so "Add to Home Screen" launches her fullscreen.
- Prefer Serve over Funnel when possible (private to the tailnet); use Funnel only if z's phone can't join the tailnet.

## Sources
- [S1] MediaDevices: getUserMedia() — https://developer.mozilla.org/en-US/docs/Web/API/MediaDevices/getUserMedia
- [S2] Tailscale Funnel — https://tailscale.com/docs/features/tailscale-funnel

## Status notes
Verified by WebFetch on 2026-06-27. Cert/port facts quoted directly from Tailscale docs and MDN.

## Related
[[rem/facetime_companion_knowledge_db/sources/09-serving-olv-frontend-to-phone]] [[11-shipped-facetime-tailscale-serve-camera-flip]] [[12-mobile-usable-wss-fullscreen-tapstart]] [[rem/facetime_companion_knowledge_db/entries/05-getusermedia-camera-control-mobile]] [[13-firefox-ptt-tts-selfview-fix]] [[rem/facetime_companion_knowledge_db/sources/02-webrtc-fundamentals-ai-call]] [[rem/facetime_companion_knowledge_db/sources/05-getusermedia-camera-control-mobile]] [[11-olv-proactive-speak-and-ev-trigger]]
