---
title: 05 — Build/test pipeline optimization (verified 2026-07-08, incl. two live
  TESTED-FAILED results)
project: rem
kb: game_dev
---

# 05 — Build/test pipeline optimization (verified 2026-07-08, incl. two live TESTED-FAILED results)
MEASURED BASELINE: trusted-spec cycle 45s (planner skipped for trusted, sleep 8s); l3e7 validate ~90s/attempt (build 30-40s + editor-boot test 30-50s).
TESTED-FAILED (same day, rolled back — do not retry blindly):
- RAD linker (bAllowRadLinker): radlink.exe exit 9006 on ALS plugin DLLs on l3e7. Also mutually exclusive with Live Coding (UE-230373). Env-gated EMERGE_RAD_LINKER survives for future retry after ALS/RAD updates.
- Boot-flag bundle (-nosound -NoShaderCompile -NoAssetRegistryCacheWrite -NoLiveCoding): broke Automation discovery => tests=0/0 verdicts. Re-add ONE at a time with measurement.
RANKED REMAINING:
1. LLT/Catch2 explicit test target = STRUCTURAL WIN (kills editor boot AND editor link; our tests - static UFUNCTIONs + NewObject components - are exactly the supported case via InitAll() + bMockEngineDefaults). COST: needs SOURCE-BUILT engine (launcher engines can't add LLT targets) + Catch2 port of ~90 specs. 2-4 days.
2. Parallel worktree lanes on l3e7 (2-3 on 8 cores): pre-started zenserver + -NoZenAutoLaunch=localhost:8558 (fixes autolaunch race), -WaitMutex serialized builds, per-lane -abslog/-ReportExportPath. Production-proven (7 editors/agent). 2-3x throughput.
3. Zen shared DDC (Windows host = production path; Linux beta): port 8558 HTTP no-auth; DeactivateAt=60ms; nightly warmer UnrealEditor-Cmd -run=DerivedDataCache -fill. MANDATORY when Megascans/GASP land.
4. Adaptive unity already optimal for 2-file diffs (git-status-driven de-unify); DON'T touch .Build.cs/BuildConfiguration.xml/inis mid-loop (full UBT-pass tax); bDeterministic off; profile /Bt+ d2cgsummary.
5. UBA/Horde distribution: worthless for small diffs (UBT skips remote help by design); only for clean rebuilds. Linux 48-core CAN be Win64 helper via Wine but Horde-coupled. UBA cache: cross-machine needs VFS + identical MSVC.
6. Live Coding doctrine: function-bodies ONLY; reinstancing OFF (corrupts BP assets, delayed symptoms, UE-103849); bAllowHotReloadFromIDE=false; restart after any structural change; external builds fail vs live-coding editor (mutex).

## Related
[[14-nightly-loop-v2-honest-rebuild-2026-07-07]] [[02-ue-architecture]] [[rem/methodology_knowledge_db/entries/08-reproducibility-experiment-tracking]] [[IMPROVEMENT_ROADMAP]] [[HOW_TO_PROCEED]] [[06-godot-proto-loop]] [[02_what_worked_what_failed]] [[rem/methodology_knowledge_db/entries/10-speculative-eval-first-rejected]]
