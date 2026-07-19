---
title: 06 — Godot-C# prototype track + autonomous build loop (2026-07-17)
project: rem
kb: game_dev
---

# 06 — Godot-C# prototype track + autonomous build loop (2026-07-17)

**Engine pivot (2026-07-17):** building Emergence directly in Unreal is too slow for the LLM-assisted loop (Blueprint/binary `.uasset`/compile times), and the 10x10km world is the time-sink Claude can't help with. PLAN: build a scaled-down version of ALL mechanics FIRST in **Godot 4.7-mono + C#** on gray-box arenas (no world needed to tune mechanics), then MIGRATE the proven logic to Unreal (keeps the world + AAA feel). What migrates = design/rules/tuning/code-structure, NOT engine code. Repo `zepedara/emergence-proto` (PRIVATE). Layout: `/core` = engine-agnostic C# (ZERO Godot/Unreal refs -> ports to UE C++), `/adapters/godot` = gray-box visual, `/tests` = xUnit deterministic. Split: laptop = interactive dev + Godot-watch; rick = heavy compute (loop + tests, .NET 8 SDK at ~/.dotnet).

**Autonomous build loop (LIVE, rick):** `~/work/projects/emergence-proto/emerge_builder_proto.py`, reworked C#-native from the UE emerge-builder. Cycle: golden xUnit spec (Claude-authored = the 26/26 trusted-spec lever) -> Opus implements `/core` -> `dotnet test` FULL-suite gate (emerge_validate.py) -> commit+push origin/main ONLY on all-green (never regresses) -> retry-with-real-feedback -> clean-baseline on give-up. Guardrails: writes ONLY `core/*.cs` (can't edit the test = can't cheat the gate). systemd `emerge-proto-builder.service`, EMERGE_DAILY_USD_CAP=$10, model claude-opus-4-8. Ops: features.jsonl = queue, specs/ = golden tests, spend ~/.config/emerge/spend_proto_*.json.

**Systems built in the Godot /core (deterministic; fidelity per [[01-genre-systems]]):**
- #1 chase-AI: perception -> influence-grid -> detect/chase/search/giveup FSM (hand-built).
- #2 survival: blood/hydration/energy/temperature/infection + severity-hysteresis; PZ rates (hunger 4.32%/hr, thirst 2.875%/hr, hypo<36.5/hyper>37.5) (hand-built).
- #3 damage: Tarkov limb HP (head35/thorax85/stomach70/arms60/legs65 = entry-01 #2), bone->limb, armor pen/wear, vital-limb death (AUTONOMOUS loop, ~$0.93, 4 attempts, 17/17 green).
- #5 weapon: RPM accumulator fire loop, heat->spread, recoil (AUTONOMOUS loop).
- #7 raid: phase machine (Insert->Active->ExtractsOpen->Complete), hold-to-extract, Tarkov death-settlement (secure-container kept) (AUTONOMOUS loop).
- #4 injury (leg->speed/arm->sway/stagger): BLOCKED then FIXED the loop (emerge_validate.py returned a vague compile note -> now surfaces real `error CS` lines); re-queued.
26 tests green; loop ~$1/system.

**Query-records-first lesson:** entry 01 already held the Tarkov/PZ per-limb + genre fidelity numbers, yet a fresh PZ research agent re-derived them (waste). Going forward the golden specs draw fidelity from THIS DB (entries 01-05 kernels) — do not re-research what is already here.

## Related
[[HOW_TO_PROCEED]] [[emergence-ue5-integration]] [[IMPROVEMENT_ROADMAP]] [[GODOT_PRACTICES]] [[TELEMETRY_DOCTRINE]] [[OVERVIEW]] [[CHUNK_ASSEMBLY_DOCTRINE]] [[emergence-proto-status]]
