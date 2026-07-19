---
title: 'OVERWATCH: Cross-Device + Office Ambient Awareness, Surfaced Only In-Session'
project: rem
kb: proactivity
tags:
- active-session-gate
- ambient-awareness
- multi-device
- privacy
- proactivity
- screen-capture
- vlm
- webcam
---

# OVERWATCH: Cross-Device + Office Ambient Awareness, Surfaced Only In-Session

- **Category/Tags:** proactivity | ambient-awareness, multi-device, vlm, screen-capture, webcam, privacy, active-session-gate, thermal-aware
- **Status:** built-live
- **Date:** 2026-06-27

## Summary
OVERWATCH gives Rem standing awareness of what is happening across z's machines and his office: a light beacon on each Windows machine captures a SCREENSHOT (all monitors) and, on the office machine, a WEBCAM frame every 5 minutes, POSTs them to a central store on l3e7, and a local VLM (qwen2.5vl:7b on l3e7's 3090) writes a concise factual description of each. The descriptions are the queryable awareness layer. Rem surfaces this awareness ONLY while z is actively talking to her through a connected voice client — it is injected into her system prompt at the start of a chat turn, never streamed continuously. This is the "AI watching over your devices" capability, built privacy-first and thermal-safe.

## Key facts / findings
- **Architecture = beacon -> central store+VLM -> awareness API -> in-session injection.** Capture is decoupled from describe: beacons are pure I/O (.NET screen grab + ffmpeg dshow webcam frame), all heavy work (VLM describe + storage + retention) is centralized on one host.
- **Thermal-aware placement is load-bearing.** rick's 4090 overheated/crashed twice on 2026-06-27, so EVERY heavy step runs on l3e7's 3090 (qwen2.5vl @ 127.0.0.1:11434) and disk; rick's only involvement is a ~4s read of the already-computed presence JSON. Decoupling capture from describe is what lets you pin the GPU work to a specific card.
- **Two-stage sight->text mirrors the live OLV vision pattern:** a VLM converts each frame to a factual, low-temp, non-identifying description; the text (not the image) is what the text brain consumes. Same method as Rem's active screen-share vision, but autonomous and multi-source.
- **Active-session gating is the core etiquette rule.** Ambient surveillance text is pulled into context ONLY inside the chat turn (= a client is connected and z is speaking), double-gated by an env flag (REM_OVERWATCH_ENABLED, default off). Awareness is always being *collected* but only *surfaced* when relevant, avoiding a creepy always-on narration.
- **Privacy controls are first-class, not bolted on:** 100% local (no cloud), bounded retention (24h default) + size cap (10GB) with an automatic purge thread, a one-file global PAUSE switch (delete ENABLED -> every beacon stops capturing on its next poll), a manual purge endpoint, and a webcam prompt that forbids guessing identities.
- **Reuses the cross-device presence spine (entry 12):** the awareness summary merges per-source VLM descriptions with the presence aggregator's active-device, so Rem knows both *what* is on each screen/in the office AND *which* device he is actually using right now.
- **Verified end-to-end 2026-06-27:** l3e7 screen capture described accurately ("terminal running a script that POSTs webcam data every 300s via ffmpeg... RTX 3090 system monitor"); webcam described non-identifyingly ("a person in a hooded sweatshirt sits in an office chair looking at their phone... shelves, a clear plastic cup, a partially open door").

## How it applies to Rem
- LIVE: store + VLM describe (SYSTEM task OverwatchStore on l3e7 :8771) and the l3e7 screen+webcam beacon (interactive task). Laptop screen beacon is registered but OFF pending z's call (laptop = strict C2). rick is headless (no screen beacon).
- The OLV surfacing hook is STAGED (rick:~/ai-character/staged/overwatch/olv_overwatch_hook.py), not applied live, to avoid colliding with the freshly-shipped OLV mood spine. It augments self._system with GET :8771/summary at turn start, exactly like the mem0/mood blocks, behind REM_OVERWATCH_ENABLED.
- Natural next step: feed the OVERWATCH summary into the glance loop (entry 02/10) so Rem can make a timely in-character remark about something she "noticed" on a screen — but keep it strictly gated to avoid the surveillance-firehose failure mode (entry 09).
- Awareness API: GET http://192.168.50.85:8771/status (JSON) and /summary (text); pause via deleting E:\rem\overwatch\ENABLED; purge via POST /purge?all=1.

## Sources
- [internal] OVERWATCH.md — architecture, privacy/retention/purge, decisions (l3e7:C:\rem\overwatch\OVERWATCH.md; rick:~/ai-character/staged/overwatch/; Desktop\Rem_Review\docs\)
- [internal] cross-device presence aggregator + active-device routing — proactivity_kb entry 12; rick:~/ai-character/staged/presence/
- [internal] live OLV active vision (sight->text two-stage, qwen2.5vl on 3090) — MEMORY/mekahime-tech-stack
- [internal] thermal constraint — rick 4090 overheat incidents 2026-06-27; machine-hardware-inventory (l3e7 3090 = secondary GPU for offloaded work)

## Related
[[14-overwatch-recognizers-implemented-staged]] [[14-jarvis-home-ai-architecture]] [[13-recognition-framework-extensibility]] [[rem/home_ai_knowledge_db/entries/09-ambient-computing-multi-device]] [[rem/proactivity_knowledge_db/entries/15-ambient-presence-driven-proactivity]] [[07-privacy-always-watching-companion]] [[03-proactive-glance-loop]] [[12-cross-device-active-presence-routing]]
