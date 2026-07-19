---
title: Cross-Device Active-Presence Tracking + Proactive Output Routing
project: rem
kb: proactivity
tags:
- active-device
- cross-device
- foreground-app
- idle-detection
- lifestyle
- ntfy
- presence
- routing
---

# Cross-Device Active-Presence Tracking + Proactive Output Routing

- **Category/Tags:** lifestyle | cross-device, presence, active-device, idle-detection, foreground-app, routing, ntfy
- **Status:** adopted
- **Date:** 2026-06-27

## Summary
Rem's proactivity should fire on, and deliver to, whichever device the owner is physically using right now. We built a central presence aggregator on rick (stdlib HTTP, port 8770) that receives small periodic activity reports from every device and computes the CURRENT ACTIVE DEVICE with a sticky, debounced "least-idle-wins" rule. Each device reports `{device, active, idle_secs, foreground_app, category, ts}`: Windows machines (l3e7, laptop) via an interactive scheduled task that reuses the staged lifestyle logger's Win32 GetForegroundWindow + GetLastInputInfo calls and POSTs every 15s; rick via cron using logind IdleHint (headless, no X idle tools). A flag-gated router maps active_device -> delivery channel (phone=>ntfy dual-publish, l3e7=>OLV avatar, laptop=>toast), kept design-only so it doesn't touch live OLV. Phone delivery is already solved by ntfy; the only open piece is the phone REPORTING its activity, which is the owner's install choice (Tasker recommended).

## Key facts / findings
- **Active-device = least effective-idle among present devices.** A device is "present" only if its report is fresh (<90s), `active==true`, and `idle_secs < 300`. Effective idle = `idle_secs + report_age`, so a device that stops reporting decays out naturally. The present device with the smallest effective idle is where the owner just touched input.
- **Debounce is essential or it flaps.** Keep the current active device sticky; only switch if it stops being present OR a candidate beats it by a margin (20s), and never more often than a min dwell (25s). Verified: laptop(idle5) beats l3e7(idle120); after dwell, l3e7(idle2) takes over from an idled laptop. Without the dwell+margin two lightly-active machines ping-pong.
- **Physical idle != logged-in.** GetLastInputInfo / logind IdleHint measure real keyboard/mouse input, so remote/automated SSH activity correctly reads as idle. At build time all machines were operated remotely and the system correctly reported active_device=null (nobody physically present).
- **Windows reporters must be INTERACTIVE tasks.** A session-0 service can't see the foreground window or true last-input; the reporter runs as an AtLogOn interactive scheduled task in the user session.
- **Reuse beats rebuild.** The Windows reporter is a thin sibling of the existing `C:\rem\lifestyle\screentime-logger.ps1` — same Win32 calls and same process->category map (browser/game/work/chat/...), but it POSTs a live snapshot instead of accumulating a daily JSON.
- **Android delivery is already done (ntfy dual rick+l3e7); only REPORTING is missing.** Options to report phone foreground+presence: (A) Tasker -> HTTP POST straight to the aggregator (lightest, no new server, ~$3.50) — RECOMMENDED; (B) Home Assistant Companion app — richest (`last_used_app` immediate, `active` Activity-Recognition sensor, can also receive notifications) but needs a Home Assistant backend (extra service on thermal-capped rick); (C) a tiny custom UsageStatsManager APK we sign + he sideloads (no purchase, fully ours). HA last_used_app uses Android usage stats and updates immediately on app switch ("Fast Always" = 1 min); all foreground-app methods need Usage Access permission.
- **Thermal constraint shapes the choice.** rick is CPU-capped; the aggregator is stdlib + mostly idle, and Tasker POSTs directly into it, adding zero server load — the reason A is preferred over standing up Home Assistant.

## How it applies to Rem
- **Gate proactivity input on `/active`:** raise interruption cost when active_device is a `work`/`game` category; treat a fresh idle/away transition as a breakpoint (ties into `04-interruption-timing-etiquette`, `10-glance-cadence-nonvisual-triggers`).
- **Route output to where he is:** `route_proactive.deliver(line)` reads `/active` and chooses phone(ntfy) / l3e7(OLV) / laptop(toast). Keep `REM_PROACTIVE_ROUTING` off until the OLV `say`/`ai-speak-signal` endpoint is wired (the mood-spine work owns those files right now).
- **Build location:** `rick:~/ai-character/staged/presence/` (aggregator.py, run-aggregator.sh, route_proactive.py, presence-report-linux.sh, CROSS_DEVICE_PROACTIVITY.md); Windows reporter + task registrar in `C:\rem\lifestyle\`.
- **Owner decision pending:** pick the Android reporting path (A/B/C). Everything else is live.

## Related
[[rem/proactivity_knowledge_db/entries/15-ambient-presence-driven-proactivity]] [[rem/home_ai_knowledge_db/entries/09-ambient-computing-multi-device]] [[14-jarvis-home-ai-architecture]] [[13-overwatch-ambient-awareness]] [[SUMMARY_FOR_RouterAgent]] [[rem/latency_knowledge_db/entries/auto-50676f28dc]] [[rem/memory_architecture_knowledge_db/entries/auto-50676f28dc]] [[07-privacy-always-watching-companion]]
