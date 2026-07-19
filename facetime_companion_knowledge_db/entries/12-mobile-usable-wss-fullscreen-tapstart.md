---
title: 'SHIPPED: Rem FaceTime made actually usable on the phone — wss:// upgrade,
  full-screen avatar, tap-to-start'
project: rem
kb: facetime_companion
tags:
- autoplay
- firefox-android
- mixed-content
- mobile
- olv
- project
- secure-context
- websocket
---

# SHIPPED: Rem FaceTime made actually usable on the phone — wss:// upgrade, full-screen avatar, tap-to-start

- **Category/Tags:** project | olv, mobile, firefox-android, websocket, mixed-content, secure-context, autoplay, webgl, responsive, shipped
- **Status:** adopted
- **Date:** 2026-06-27

## Summary
Entry 11 shipped the cert + flip button, but on the actual phone the client was **non-functional**: blank avatar, no voice, nothing interactive. Diagnosed (frontend-only; backend/brain were healthy) and fixed without touching the OLV bundle or backend. The decisive bug: the OLV frontend builds its socket as `"ws://"+location.host+"/client-ws"`, and **browsers refuse an insecure `ws://` socket from an `https://` page** — so the phone never connected, and since OLV loads the avatar model config *over that socket*, this one bug produced the blank avatar AND no voice AND no interactivity simultaneously. Fix = a pre-bundle shim that upgrades `ws://`→`wss://` on https pages, plus a mobile CSS/JS layer (full-screen avatar, fixed bottom control bar, tap-to-start audio unlock). Verified through the real `:8443` URL with a headless mobile-viewport harness; 3D VRM renders fine on mobile (no 2D fallback needed).

## Key facts / findings
- **Insecure-WebSocket block is the headline failure.** `DEFAULT_WS_URL="ws://"+location.host+"/client-ws"`. From `https://…:8443` the browser throws `SecurityError: An insecure WebSocket connection may not be initiated from a page loaded over HTTPS`. Entry 11's off-box curl proved the *proxy* speaks wss, but the *client* asked for ws:// — that gap is exactly what broke the phone.
- **Fix without editing the 1.9MB bundle:** a classic `<script>` in `<head>` (runs before the deferred module) wraps `window.WebSocket` to rewrite `ws://`→`wss://` when `location.protocol==='https:'`. Robust, build-agnostic. Log: `[remMobile] upgraded insecure WebSocket -> wss://ricksanchez.tail33ae98.ts.net:8443/client-ws`.
- **CSP `upgrade-insecure-requests`** meta auto-upgrades the http:// background image (mixed-content-blocked otherwise). Note: in practice rely on the WebSocket wrapper for ws→wss; UIR is for fetchable subresources.
- **Blank avatar had a second cause:** no viewport meta → 980px layout → at DPR ~2.6 the WebGL canvas backing buffer was ~1420×5715 → `CONTEXT_LOST`. Adding `width=device-width` + sizing the canvas to `100vw×100dvh` drops it to ~1081×2401. Pixel 9 Pro GPU is not the limit.
- **Z-order matters:** OLV's background `<img>` lives in the right column; naively making things full-screen painted the bg **over** the avatar. Correct stack: bg image `position:fixed; z-index:0` < avatar canvas `z-index:1` < footer/controls `z-index:50+`. Keep the right column `position:static` so it doesn't form a stacking context that traps the footer below the canvas.
- **Mobile autoplay:** TTS uses `AudioContext`/`decodeAudioData`/`new Audio()`. A "Tap to start" overlay on first gesture resumes tracked AudioContexts + plays a 1-sample silent buffer + `.play()`s media — required on Firefox/Chrome Android or her voice stays muted.
- **3D works on mobile** — once wss connects and the canvas is sane, the three-vrm avatar renders full-screen; the 2D Live2D fallback was prepared but unnecessary.
- **Real controls reused, not reimplemented:** the footer's actual `<textarea>` + mic and the existing `#rem-cam-flip` button are just repositioned by CSS (no fragile event-proxying); camera enable is surfaced as a small self-view PiP.
- **Residual:** mic VAD (AudioWorklet + onnxruntime-web WASM) couldn't be exercised headless (no mic); Firefox-Android should support it, Chrome is the fallback if voice-in misbehaves. Voice OUT + avatar + text are engine-agnostic.

## How it applies to Rem
- Files (frontend `~/ai-character/avatar/Open-LLM-VTuber/frontend/`, served live, no restart):
  - new `assets/rem-mobile-pre.js` (ws→wss + AudioContext tracking, pre-bundle),
  - new `assets/rem-mobile.css` (mobile FaceTime layer, scoped to `(max-width:820px),(pointer:coarse)` — desktop untouched),
  - new `assets/rem-mobile.js` (tap-to-start unlock, top controls, resize nudge),
  - rewritten `index.html` (viewport + CSP metas, loads the three assets). `main-remfix2.js` unchanged.
- Owner steps (Firefox/Android, Tailscale on): open `https://ricksanchez.tail33ae98.ts.net:8443` → tap "Tap to start Rem" → mic to talk, type in the box, Flip = front/back, 📷 = camera+self-view, ☰ = chat history.
- Verified @ 412×915 DPR 2.625 through the real :8443: wss 101 + "Connected", full-screen VRM, no overflow, all controls on-screen, zero page errors; desktop 1280×800 unchanged.
- Revert: restore `index.html` from `frontend/.facetime_backup_20260627-134538/` and delete the three `rem-mobile*` assets.

## Sources
- [S1] Mixed content / secure WebSocket requirement (https pages may not open ws://) — https://developer.mozilla.org/en-US/docs/Web/Security/Mixed_content
- [S2] CSP `upgrade-insecure-requests` — https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Content-Security-Policy/upgrade-insecure-requests
- [S3] Autoplay policy / AudioContext resume on gesture — https://developer.mozilla.org/en-US/docs/Web/Media/Autoplay_guide
- [S4] CSS stacking contexts (position/z-index) — https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_positioned_layout/Stacking_context
- [S5] Large-canvas WebGL context loss (MAX_RENDERBUFFER/VIEWPORT limits) — https://developer.mozilla.org/en-US/docs/Web/API/WebGL_API

## Status notes
Adopted/live 2026-06-27. Verified via headless mobile harness through the real `:8443` URL (Firefox UA): wss connects, "Connected", full-screen 3D VRM, no overflow, all controls on-screen, desktop unaffected. Not yet exercised on the physical phone for mic VAD specifically (no headless mic) — that is the one remaining real-device check; Chrome is the documented fallback.

## Related
[[13-firefox-ptt-tts-selfview-fix]] [[11-shipped-facetime-tailscale-serve-camera-flip]] [[14-firefox-tts-glitch-blob-url-fix]] [[rem/facetime_companion_knowledge_db/entries/09-serving-olv-frontend-to-phone]] [[15-avatar-framing-mekahime-match]] [[09-rejected-llama32-vision-mllama]] [[rem/conversation_knowledge_db/entries/01-barge-in-interruption-aec]] [[01-local-vlms-qwen25vl-family]]
