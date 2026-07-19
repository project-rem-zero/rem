---
title: Rem FaceTime Companion Knowledge DB — INDEX
project: rem
kb: facetime_companion
---

# Rem FaceTime Companion Knowledge DB — INDEX

Persistent knowledge base on a **real-time audio+video companion on a phone** for Rem (the MekaHime FaceTime feel): the AI-video-call UX, WebRTC, LiveKit/Pipecat, mobile camera control, streaming video understanding, real-time STT->LLM->TTS, barge-in, serving the OLV frontend to a phone over Tailscale, and 3090 feasibility budgets.

- **Host of record:** `ricksanchez` (headless Linux). DB lives at `~/work/facetime_companion_knowledge_db/`.
- **Browse copy (OneDrive):** `C:\Users\m808b\OneDrive\Desktop\Rem_Review\docs\facetime_companion_knowledge_db\`.
- **Queryable:** Qdrant collection `facetime_companion_kb` on rick (:6333), embedded with `nomic-embed-text` on l3e7. See `QUERY.md` to search / re-ingest.
- **Family:** part of Rem's per-component knowledge DBs (`emotion_knowledge_db`, `brain_testing_knowledge_db`, `vision_knowledge_db`, `memory_architecture_knowledge_db`, `persona_knowledge_db`, `conversation_knowledge_db`, `proactivity_knowledge_db`, `methodology_knowledge_db`, `home_ai_knowledge_db`, plus `voice_training_db` / `motion_research_db`).
- **Last updated:** 2026-06-27 (16 entries — relocated 11 into list, +14b firefox TTS-glitch fix, +15 avatar-framing).


---

## Entries

01 [realtime/verified] The "Video Call with an AI" UX pattern — what makes a character call feel like FaceTime: a synchronized sub-second loop + barge-in + two-way presence; ~200ms human turn gap, "broken" past ~1s. OLV already has barge-in.
02 [webrtc/verified] WebRTC fundamentals for an AI call — getUserMedia/RTCPeerConnection/DataChannel + ICE/STUN/TURN; UDP media beats WebSocket/TCP for sub-second audio; need a TURN server for mobile NAT.
03 [realtime/evaluate] LiveKit + LiveKit Agents — production WebRTC SFU + server avatar workers; candidate as Rem's mobile transport only, NOT orchestration; their server-rendered avatar conflicts with Rem's client three-vrm.
04 [realtime/evaluate] Pipecat — Python realtime pipeline + Smart Turn (8MB, ~12ms CPU EOU); keep OLV, but Smart Turn is a clean drop-in turn-detector upgrade; ~1s V2V demoed co-located.
05 [mobile/verified] getUserMedia camera control on mobile — facingMode user/environment, replaceTrack to switch live, stop-before-switch on iOS; playsinline+muted+user-gesture or iOS Safari breaks. Default selfie so Rem sees the user.
06 [vlm-stream/verified] Streaming video understanding for a live VLM — sample ~1 fps, downscale (max_pixels) to cut tokens linearly, motion-trigger extra frames; two-stage image->text decouples vision GPU. Exactly Rem's qwen2.5vl path.
07 [latency/verified] Real-time STT->LLM->TTS over a call — sub-800ms ceiling, ~250ms instantaneous; cascaded floor ~500-800ms; stream every stage, Kokoro-class ~45ms first-chunk TTS is the cheapest win. Rem's Chatterbox = ~472ms first chunk.
08 [barge-in/verified] Barge-in / interruption on a call — full-duplex + low-latency VAD + AEC; keep echoCancellation/noiseSuppression/autoGainControl on; loudspeaker defeats AEC (prefer earbuds). OLV native barge-in covers Rem.
09 [frontend/verified] Serving the OLV frontend to a phone — getUserMedia needs a trusted secure context; Tailscale Serve/Funnel gives a valid *.ts.net cert (443/8443/10000) so mobile grants mic+camera. l3e7 already at https://l3e7.tail33ae98.ts.net.
10 [latency/evaluate] Latency budget on a single RTX 3090 (24GB) — STT+VLM+TTS+7B LLM fit comfortably (~16GB); 14B is the tight case; bottleneck is SM contention not VRAM. Rem sidesteps it: 14B brain on rick's 4090, all live-call work on l3e7's 3090; avatar renders client-side.
11 [project/adopted] SHIPPED — Rem FaceTime is live on Android: OLV avatar served over a real Let's Encrypt ts.net cert via `tailscale serve` (https://ricksanchez.tail33ae98.ts.net:8443, tailnet-only, ntfy Funnel on 443 untouched) so mobile Chrome grants camera+mic; +a ~45-line frontend flip button (facingMode user/environment, stop-then-reacquire) in main-remfix2.js. Reversible; backups kept.

12 [project/adopted] SHIPPED — Rem FaceTime now actually works on the phone: fixed the blank-avatar/no-voice/dead-UI bug (OLV built an insecure `ws://` socket that https phones block -> pre-bundle shim upgrades ws->wss), full-screen 3D avatar with correct z-order, mobile bottom control bar, and a 'Tap to start' gesture that unlocks her TTS audio. Frontend-only, desktop untouched, reversible.

13 [project/adopted] SHIPPED — Firefox-Android voice-in + TTS + self-view fixed: always-on VAD (silero/AudioWorklet/onnx-WASM) is unreliable on Firefox-Android, so added a HOLD-to-talk button that records, resamples to 16k, and sends the same mic-audio-data/end frames over the app socket (+barge-in); hardened HTMLAudio (preload/playsinline/load) + AudioContext keep-alive for clean TTS; rebuilt the lost self-view as our own bottom-left <video> PiP (mirrored, follows flip). Frontend-only, desktop untouched, reversible.

14 [frontend/adopted] DOWNLOADED Re:Zero backdrops (9 curated) — owner called the generated bg "hot garbage"; pulled genuine Re:Zero mansion/courtyard/garden art from the Fandom wiki (curl + browser UA + /revision/latest for originals) + high-res sakura/forest from Wallhaven, Real-ESRGAN x4 anime-upscaled on l3e7's idle 3090, delivered to rick scene/ + /bg/ picker. Top pick: bg_courtyard_dl (symmetric path to mansion). Full: docs/BACKGROUNDS_RESEARCH.md.
14b [frontend/adopted] SHIPPED - Firefox-Android TTS "constant weird glitch" fixed: data: URI -> Blob URL playback + dropped forced load(); client-only, reversible. (file: entries/14-firefox-tts-glitch-blob-url-fix.md)
15 [frontend/adopted] Avatar on-screen framing matched to MekaHime (measured study + applied): confirmed the OLV client renders Rem via Live2D/Cubism (not 3D-VRM); tuned Live2D framing levers for mobile + desktop; reversible. (file: entries/15-avatar-framing-mekahime-match.md)

---

## How this DB is structured / how to add
See `SCHEMA.md` for the entry template and full add procedure. In short: new topic -> new `entries/<slug>.md` from the template -> note important citations in `sources/` -> add a line above -> add an object to `MANIFEST.json` -> re-ingest (`QUERY.md`) -> refresh the OneDrive copy.

## Open questions / next research
1. Benchmark Rem's actual end-to-end call latency (VAD endpoint -> first audio) over Tailscale from a phone on cellular — is it inside the ~800ms band?
2. Is OLV's current audio transport WebSocket-based, and what's the effort/payoff of moving mic/camera media to WebRTC (jitter buffer, UDP)?
3. Tailscale Serve vs Funnel for the phone client + a PWA manifest for fullscreen "call" mode; map OLV to 443/8443/10000.
4. Wire the phone front camera into qwen2.5vl:7b at ~1 fps + scene-change gate so Rem "sees" z on the call without flooding the 3090.
5. Decide on Smart Turn v3.1 as a drop-in EOU model for OLV vs OLV's existing VAD-only turn logic; measure false-interruption rate.
6. Loudspeaker AEC: is server-side echo handling worth it, or is "use earbuds" the accepted constraint for Rem's calls?

## Related
[[rem/vision_knowledge_db/INDEX]] [[rem/home_ai_knowledge_db/INDEX]] [[rem/conversation_knowledge_db/INDEX]] [[rem/latency_knowledge_db/INDEX]] [[rem/facetime_companion_knowledge_db/QUERY]] [[rem/emotion_knowledge_db/INDEX]] [[rem/facetime_companion_knowledge_db/SCHEMA]] [[rem/persona_knowledge_db/INDEX]]
