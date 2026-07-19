---
title: 'SHIPPED: Firefox-Android TTS "constant weird glitch" fixed — data: URI ->
  Blob URL, drop forced load()'
project: rem
kb: facetime_companion
---

# SHIPPED: Firefox-Android TTS "constant weird glitch" fixed — data: URI -> Blob URL, drop forced load()

**Status:** adopted (live 2026-06-27, reversible). Client-only; no backend restart.

## Symptom
On the FaceTime client (owner: Pixel 9 Pro / Firefox) Rem's voice had a *constant weird glitch*.
The conversational PAUSING was already solved separately (brain ~0.38s after the persona
eval was paused). This entry is only the TTS AUDIO glitching during playback.

## How the audio pipeline actually works (verified)
- TTS server = Rem Chatterbox, `server.py` on rick, `POST /tts` (port 9890). It returns a
  WHOLE `audio/wav` clip per request (NOT chunked/streamed). `GET /tts` 404s; only POST /tts
  and GET /health exist. SR = 24000 Hz, mono, 16-bit.
- OLV backend (`tts/chatterbox_tts.py`) calls it once PER SENTENCE, writes a cache wav,
  base64-encodes it, and ships it to the browser over the client websocket.
- Frontend (`main-remfix2.js`) plays each sentence as its OWN element:
  `new Audio("data:audio/wav;base64,...")`, gated on `canplaythrough`, then `.play()`.
  Lip-sync is a SEPARATE path: Live2D `_wavFileHandler.start(dataURL)` which only reads PCM
  and computes RMS for the mouth (no `createBufferSource` / no `createMediaElementSource`
  anywhere) -> it is analysis-only and does NOT output audio. So there is NO double-playback
  / echo, and only ONE audible decode per clip.

## Root cause (diagnosed)
1. **Source is clean.** Generated clips through the REAL endpoint and inspected the waveform:
   no clipping (strong-tier "surprise" had only 8 clipped samples of ~123k -> inaudible),
   no clicks/discontinuities (sample-to-sample big-jumps = 0), sane RMS/peak. So the glitch
   is **client-side playback**, not the model.
2. **Firefox plays large base64 `data:` audio URIs choppily.** The whole base64 string is
   re-parsed by the media stack as it plays; on Firefox-Android this is the classic source of
   stutter/warble in `<audio>` playback.
3. **A redundant forced `load()`** in the earlier mobile shim (`rem-mobile-pre.js`) wrapped
   `window.Audio` to set `preload=auto` AND call `a.load()` on every clip. The app bundle
   ALSO calls `.load()` on its element -> a second `load()` on a data/blob URL can abort and
   restart the in-flight decode (a stutter/restart suspect).

## Fix (client-only, in `rem-mobile-pre.js`, section 4)
- **Convert `data:audio/...;base64,...` -> a Blob object URL** (`URL.createObjectURL`) inside
  the `window.Audio` wrapper. A blob: URL is a real byte source and plays cleanly on Firefox.
  Revoke the URL on `ended`/`error` (+120s fallback) to avoid leaks.
- **Stop forcing the extra `load()`** in the shim. Keep `preload=auto` + `playsinline` so the
  bundle's `canplaythrough` still fires reliably (that was the original silent-voice fix); the
  bundle's own `.load()` drives the load.
- Lip-sync keeps its own `data:` URL, so mouth-sync is unchanged.

## Why this is safe / desktop-intact
- Blob URLs play identically (or better) on every browser; desktop behavior is unchanged.
- Pure asset edit, served live (OLV static frontend) — no backend/model restart.
- `index.html` got a `?v=glitchfix1` cache-bust on the two mobile shims so the reload fetches
  the new file instead of a cached copy.

## Files touched + revert
- Edited: `frontend/assets/rem-mobile-pre.js` (section 4 rewritten), `frontend/index.html`
  (cache-bust query only).
- Backups: `rem-mobile-pre.js.bak.glitchfix-20260627-145312`,
  `index.html.bak.glitchfix-20260627-145403` (same assets dir / frontend dir).
- **Revert:** `cp frontend/assets/rem-mobile-pre.js.bak.glitchfix-20260627-145312 frontend/assets/rem-mobile-pre.js`
  and `cp frontend/index.html.bak.glitchfix-20260627-145403 frontend/index.html`, then reload.

## Honesty / open item
Without the physical phone we cannot 100% confirm which of (2)/(3) dominated; both are real
Firefox-Android audio hazards and both are now removed. If a glitch remains, the owner should
describe it precisely: a STUTTER (repeats/chops), a CUT-OFF (clipped start/end), a ROBOTIC
WARBLE (then it is the neural model, not playback), or a GAP between sentences (then it is the
per-sentence clip boundaries, fixable by trimming the ~100ms lead / ~150ms trail silence or
crossfading). That detail picks the next lever.

## Related
[[13-firefox-ptt-tts-selfview-fix]] [[12-mobile-usable-wss-fullscreen-tapstart]] [[11-shipped-facetime-tailscale-serve-camera-flip]] [[rem/conversation_knowledge_db/sources/10-rem-live-conversation-stack]] [[model_comparison]] [[04-emotion-controllable-local-tts]] [[rem/conversation_knowledge_db/sources/07-streaming-tts-first-chunk-chatterbox]] [[rem/conversation_knowledge_db/entries/01-barge-in-interruption-aec]]
