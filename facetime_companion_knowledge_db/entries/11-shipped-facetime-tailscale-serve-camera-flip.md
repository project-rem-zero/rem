---
title: 'SHIPPED: Rem FaceTime live on Android — Tailscale Serve cert + camera front/back
  flip'
project: rem
kb: facetime_companion
tags:
- facingmode
- getusermedia
- olv
- project
- secure-context
- shipped
- tailscale-serve
---

# SHIPPED: Rem FaceTime live on Android — Tailscale Serve cert + camera front/back flip

- **Category/Tags:** project | tailscale-serve, secure-context, getusermedia, facingmode, olv, shipped
- **Status:** adopted
- **Date:** 2026-06-27

## Summary
The phone-FaceTime path from JARVIS_VISION Piece 4 is now LIVE. The OLV avatar (rick `run_server.py` on :12393) is exposed over a real Let's Encrypt `*.ts.net` certificate via `tailscale serve` (tailnet-only, private), so mobile Chrome treats it as a secure context and grants camera+mic for getUserMedia. A ~45-line self-contained frontend patch adds a visible "Front/Back Cam" button that flips `facingMode` between `user` and `environment` by stopping the live video track and re-acquiring. This is FaceTime-with-Rem from z's Android over Tailscale, today, at near-zero cost — no WebRTC/LiveKit needed.

## Key facts / findings
- URL (tailnet-only): `https://ricksanchez.tail33ae98.ts.net:8443` -> proxy `http://127.0.0.1:12393` (the OLV web client). Set with `tailscale serve --bg --https=8443 http://127.0.0.1:12393`.
- Port 8443 chosen because 443-root is already the ntfy Funnel (`/ -> 127.0.0.1:8080`); serve on 8443 is additive and left ntfy untouched. 8443 is a Funnel-eligible port too if public reach is ever wanted.
- Cert verified valid off-box: `ssl_verify=0`, HTTP 200, issuer `Let's Encrypt YE2`, CN `ricksanchez.tail33ae98.ts.net`, valid 2026-06-27..2026-09-25. Secure context depends on scheme+valid cert, not the port — 8443 is fine.
- WebSocket (chat/voice/avatar) works through the serve proxy over HTTP/1.1 (the browser's WS transport): `wss://...:8443/client-ws` returns 101 + the Rem model config stream. (A curl test over HTTP/2 returns 404 — an h2-vs-manual-upgrade artifact, not a real failure; browsers use HTTP/1.1 Upgrade for WS.)
- Camera flip cannot mutate a live track's facing; you must stop the track and re-`getUserMedia`. The patch uses the plain `facingMode:"user"|"environment"` form (never `{exact:...}`, which throws OverconstrainedError).
- Frame capture in the OLV bundle reads the DOM `<video>` element (`drawImage(video,...).toDataURL`), so swapping the video element's `srcObject` to the flipped stream is picked up automatically by the VLM/screenshot path.
- The patch also monkeypatches `navigator.mediaDevices.getUserMedia` to inject the current facing into camera requests (skipping screen-capture/`chromeMediaSource` constraints), so the app's own camera-start honors the toggle too.

## How it applies to Rem
- Implementation (reversible, follows the prior `main-remfix*.js` append pattern):
  - Frontend: `~/ai-character/avatar/Open-LLM-VTuber/frontend/`. Built `assets/main-remfix2.js` = `main-remfix1.js` + appended flip IIFE (guard `window.__remCamFlip`, state `window.__remFacing`). `index.html` repointed `main-remfix1.js` -> `main-remfix2.js`. Served live from disk; no `run_server.py` restart needed.
  - Backups: `frontend/.facetime_backup_<ts>/` holds the original `index.html` + `main-remfix1.js`; `main-remfix1.js` left pristine.
- Owner steps: on Android (Tailscale on), open `https://ricksanchez.tail33ae98.ts.net:8443`, allow camera+mic when prompted, talk to Rem; tap "Front/Back Cam" (bottom-right) to flip cameras.
- Revert: `tailscale serve --https=8443 off`; restore `index.html` from the backup (or repoint to `main-remfix1.js`) and delete `main-remfix2.js`.
- Coexists with the ntfy Funnel on 443 and does not add heavy load (config + a static-asset edit only).

## Sources
- [S1] JARVIS_VISION.md Piece 4 (FaceTime design + cert finding) — rick:~/ai-character/staged/jarvis/JARVIS_VISION.md
- [S2] Tailscale Serve/Funnel (valid ts.net Let's Encrypt cert) — https://tailscale.com/docs/features/tailscale-funnel
- [S3] MediaDevices.getUserMedia / facingMode (secure context, stop-then-reacquire) — https://developer.mozilla.org/en-US/docs/Web/API/MediaDevices/getUserMedia

## Status notes
Adopted/live 2026-06-27. Verified: valid cert + HTTP 200 + WS 101 off-box; flip patch syntactically validated (bracket-balanced). Not yet exercised on the physical phone — the remaining check is the real camera/mic permission grant on z's Android. Next options: PWA manifest for fullscreen "call" mode; Capacitor wrapper for persistent permissions (JARVIS_VISION Piece 4 option c).

## Related
[[12-mobile-usable-wss-fullscreen-tapstart]] [[13-firefox-ptt-tts-selfview-fix]] [[rem/facetime_companion_knowledge_db/entries/09-serving-olv-frontend-to-phone]] [[14-firefox-tts-glitch-blob-url-fix]] [[rem/facetime_companion_knowledge_db/INDEX]] [[rem/facetime_companion_knowledge_db/sources/09-serving-olv-frontend-to-phone]] [[15-avatar-framing-mekahime-match]] [[rem/vision_knowledge_db/entries/12-live-call-frame-cadence-vlm]]
