---
title: Jarvis/Cortana Home-AI Architecture — Identify-Him → Read-Activity → Perk-Up
  → FaceTime
project: rem
kb: proactivity
tags:
- active-mode-state-machine
- activity-recognition
- face-id
- facetime
- home-ai
- jarvis
- phone-messaging
- proactivity
---

# Jarvis/Cortana Home-AI Architecture — Identify-Him → Read-Activity → Perk-Up → FaceTime

- **Category/Tags:** proactivity | jarvis, home-ai, face-id, activity-recognition, active-mode-state-machine, facetime, phone-messaging, curiosity-on-wake, thermal-aware
- **Status:** evaluate
- **Date:** 2026-06-27

## Summary
End-to-end architecture for Rem as a Jarvis/Cortana home-AI: mostly idle, but **perks up when a device/camera wakes** (= z is probably there), **identifies that it's z specifically**, **reads what he's doing**, converses about it MekaHime-style, and is **FaceTime-able from his phone**. Synthesizes the already-built foundation (OVERWATCH ambient awareness #13, cross-device presence/active-device routing #12, glance loop, EV proactivity gate #10/#11, owner face-ID recipe vision_kb #06/#11) into one shape and fills four real gaps: (1) wiring face-ID, (2) activity *fusion*, (3) the idle↔active state machine, (4) phone FaceTime + messaging clients. Full brief: `rick:~/ai-character/staged/jarvis/JARVIS_VISION.md` + `Desktop\Rem_Review\docs\JARVIS_VISION.md`.

## Key facts / findings
- **~70% is assembly of existing parts.** OVERWATCH (screen+webcam capture→VLM describe→awareness API, l3e7 3090), presence aggregator (active-device, rick :8770), glance loop (live), proactivity EV-gate (designed), lifestyle category logger (staged) already exist. The Jarvis build mostly *wires* them.
- **PIECE 1 — Identify HIM:** InsightFace `buffalo_l` (SCRFD + 512-d ArcFace) is the pick over antelopev2 (heavier), buffalo_s/InspireFace (CPU/edge fallback w/ liveness), and face_recognition/dlib (lower ceiling). Few-shot enroll 10-15 z photos → store mean + per-crop embeddings; score max-cosine; open-set threshold ~0.45-0.50 + **temporal voting** (N frames) + margin gate; store **embeddings only, delete raw photos**. Runs on the OVERWATCH webcam frame; verdict `z/unknown/nobody` gates active-mode + proactive speaking. **PROTOTYPE DONE 2026-06-27 on l3e7:** buffalo_l loaded + ran end-to-end (all 5 models incl. `w600k_r50.onnx` ArcFace). Ran on **CPU** — onnxruntime-gpu installed but CUDA EP not picked up (needs cuDNN DLLs on PATH); CPU is fine for the low face-ID cadence.
- **PIECE 2 — Read activity (fusion):** foreground-app category = always-on cheap classifier; VLM (qwen2.5vl on 3090) enriches *what specifically* only on the active tick; webcam VLM disambiguates body context (gaming vs watching; eating; on-a-call). Duration tracking ("3h gaming") folds in the old lifestyle-nag idea off the same continuous category stream. Persist coarse category+durations only; keep raw VLM text/frames ephemeral (24h retention/purge on l3e7).
- **PIECE 3 — Active-mode state machine:** IDLE (webcam glance ~10 min, silent) → WAKE-CHECK (one glance on a presence-detected device wake) → ACTIVE (z confirmed → webcam ~30-60s, continuous activity fusion, speaking unlocked) → back to IDLE after z absent ~10 min. PRESENT-NOT-Z = privacy hold (a non-z face → suppress comments + don't surface OVERWATCH). It's adaptive cadence on the existing beacons; reduces capture when away (privacy win).
- **PIECE 4 — FaceTime:** OLV web frontend already does HTTPS+mic+camera+screen. Camera flip = ~30-line patch (`facingMode` "user"/"environment", plain not `{exact}`, **stop track then re-getUserMedia**; enumerateDevices/deviceId fallback). **Critical:** mic/camera need a secure context — a tailnet HTTP IP fails and **self-signed on mobile Chrome is unreliable**; **Tailscale Serve/Funnel's real Let's Encrypt `*.ts.net` cert works cleanly → must move the avatar off the self-signed `:12394`.** Lightest path: open the `.ts.net` URL in mobile Chrome (zero cost); Capacitor wrapper APK if app-feel wanted (wraps any HTTPS URL, persistent native cam/mic permission). iOS: `playsinline` + tap-to-start-audio.
- **PIECE 5 — Phone messaging:** **KDE Connect** is the only truly P2P/no-cloud option doing SMS read+send+notifications, with `kdeconnect-cli`/D-Bus callable from rick (Linux). Pair with Tasker→HTTP or a custom NotificationListener APK only to backfill notification gaps. **Reject Join/Pushbullet (cloud relay).** Most sensitive capability → keep on tailnet, send confirm-gated, recommend message bodies NOT persisted to memory (in-session only).
- **PIECE 6 — Curiosity on wake:** a device wake/return is a Horvitz breakpoint → on confirmed z-wake allow **one** curious beat through the single EV/motivation gate (#10/#11): speak only if `motivation>threshold AND not in cooldown AND near breakpoint`; ~120s floor + ~3-4/hr cap, fail-safe silent (rejects the firehose #09). Route output to the active device (phone→ntfy dual / l3e7→OLV / laptop→toast, via the #12 router).
- **Thermal placement (load-bearing):** ALL camera/screen VLM + face-ID on **l3e7's 3090** (or CPU for face-ID); rick 4090 = brain/voice/memory only; rick aggregator/gate/router/KDE Connect are stdlib near-idle. No 3+ concurrent heavy rick jobs (CPU thermal cap until water-cooler).

## How it applies to Rem
- Phased build: **Phase 0** (prep, no heavy runs): face-rec prototype [done], enroll z, switch avatar to `.ts.net` Serve cert, pick Android report path. **Phase 1** face-ID gate into OVERWATCH webcam. **Phase 2** activity fusion + duration. **Phase 3** active-mode state machine + curiosity-on-wake (flip `REM_PROACTIVE_ROUTING=1`). **Phase 4** FaceTime client (cam-flip). **Phase 5** KDE Connect messaging. All flag-gated/reversible.
- Open decisions pushed to owner (recs): Android report = **Tasker**; FaceTime = **mobile Chrome on Serve cert now, Capacitor later**; messaging = **KDE Connect, send confirm-gated, no body persistence**; laptop screen beacon = his call; face threshold **~0.45-0.50 + voting**.

## Sources
- [internal] vision_kb #06, #11 (InsightFace/ArcFace owner face-ID + enrollment); proactivity_kb #03 (lifestyle/context), #09 (rejected firehose), #10 (cadence + EV gate), #11 (OLV proactive-speak internals), #12 (cross-device presence/routing), #13 (OVERWATCH).
- [S1] MDN getUserMedia / facingMode — https://developer.mozilla.org/en-US/docs/Web/API/MediaDevices/getUserMedia · https://developer.mozilla.org/en-US/docs/Web/API/MediaTrackConstraints/facingMode
- [S2] Tailscale HTTPS certs (Let's Encrypt) / Serve / Funnel — https://tailscale.com/docs/how-to/set-up-https-certificates · https://tailscale.com/docs/features/tailscale-serve · https://tailscale.com/docs/features/tailscale-funnel
- [S3] Secure context + self-signed on mobile — https://webrtchacks.com/chrome-secure-origin-https/
- [S4] Capacitor / TWA wrappers — https://capgo.app/blog/transform-pwa-to-native-app-with-capacitor/ · https://www.flex.com.ph/articles/bubblewrap-vs-capacitor-my-2-year-test-results
- [S5] KDE Connect SMS D-Bus/CLI — https://phabricator.kde.org/D3252 · https://community.kde.org/KDEConnect
- [S6] Android NotificationListenerService — https://developer.android.com/reference/android/service/notification/NotificationListenerService
- [S7] InsightFace model zoo / threshold guidance — https://github.com/deepinsight/insightface · https://www.insightface.ai/guides/choose-face-recognition-model-and-evaluate

## Status notes
Evaluate — architecture synthesis + decision brief; awaiting owner decisions (see brief §10). Confidence high on the build path (most parts already live/staged) and on the web findings (cited). Light face-rec prototype confirms the face-ID stack. Open: enroll z + pick T_accept on a real z-vs-others set; switch avatar to the Serve cert before any mobile-camera test; owner's Android-report + messaging choices.

## Related
[[rem/home_ai_knowledge_db/entries/01-jarvis-cortana-ambient-pattern]] [[rem/proactivity_knowledge_db/entries/15-ambient-presence-driven-proactivity]] [[rem/home_ai_knowledge_db/sources/01-jarvis-cortana-ambient-pattern]] [[13-overwatch-ambient-awareness]] [[rem/home_ai_knowledge_db/entries/10-proactive-not-annoying-design]] [[rem/home_ai_knowledge_db/INDEX]] [[03-proactive-glance-loop]] [[rem/facetime_companion_knowledge_db/sources/01-ai-video-call-ux-pattern]]
