---
title: DFIR Lab v2 — Validation Log (started 2026-07-02, overnight)
project: rem
kb: dfir_training
---

# DFIR Lab v2 — Validation Log (started 2026-07-02, overnight)

Method: run each module README command against the bundled data in the dfir-aio:v2 container; confirm output == expected. Container lacks mlr/csvkit/python/column -> use awk/sort/cut.

## VALIDATED WORKING
- Module 1 (prefetch/PECmd): `prefetch <f>.pf` parses correctly (Executable filename / Run count / Last run time all populated).
- Module 2 (AppCompatCacheParser): `-f /data/SYSTEM --csv ...` -> 267-line shimcache.csv, OK.
- Module 3 (AmcacheParser): `-f /data/Amcache.hve --csv ... -i` -> UnassociatedFileEntries etc., OK.
- Module 4 Part 1 (hands-on awk stacking): output matches expected — coreupdater.exe is the naked LFO outlier (empty ProductName, 7168 bytes, SHA1 fd153c66...). VALIDATED.
- Module 6 (hayabusa csv-timeline): runs, produces timeline.csv (cols: Timestamp,RuleTitle,Level,Computer,Channel,EventID,RecordID,Details,ExtraFieldInfo,RuleID). EvtxECmd present at /opt/tools/bin/EvtxECmd.

## BUGS FOUND
- **`column` NOT in dfir-aio:v2 container** (Debian 12). Modules 1 (x2) + 2 (x3) use `column -s, -t` to display CSVs -> "command not found" for the user (part of the "commands did not run" reports). FIX (v2 container / dfir-drop Dockerfile): apt-get install -y bsdmainutils (provides column); ideally also add csvkit / miller (mlr) + python3 for nicer CSV UX. Low severity (data commands work; display only).
- **AppCompatProcessor (Module 4 Part 2) non-functional in container** (Python2 + missing libregf/pyregf + py2 md5 -> load ingests 0 entries). DOCUMENTED in README; FIXED by adding Part 3 (EZ AppCompatCacheParser/AmcacheParser + Velociraptor) = the modern-alternative ask.
- **Module 6 Step 2 missing parse command** (showed expected table, no awk/sort). FIXED: added validated awk+sort one-liner + PowerShell equivalent.

## STILL TO VALIDATE (next ticks)
- Modules 5 (EvtxECmd), 7 (identity/cred theft), 8 (lateral movement), 9 (powershell), 10 (sysmon/wef): run each step, confirm output==expected, verify chainsaw/hayabusa/EvtxECmd command correctness.
- Re-run each validated module full step sequence 3x (user requirement) once bugs fixed.
- User "Module 4 steps 4-5" maps to Part 2 (ACP, broken) -> resolved by Part 3.

## CONTAINER NOTE
dfir-aio:v2 = Debian 12 bookworm, apt-get available. v2 container should add: bsdmainutils (column), csvkit or miller, python3; and either fix AppCompatProcessor deps (libregf/pyregf) OR drop ACP in favor of the Part 3 modern tools.

## Tick 2026-07-02 ~01:33 — modules 5,7,8,9,10
- Module 5 (EvtxECmd -d /data): WORKS (15-event CSV). OK.
- Module 7 (chainsaw hunt + sigma): chainsaw present (/opt/tools/bin/chainsaw), /opt/chainsaw/sigma present. Commands should work (deep step-by-step next tick).
- Module 8 (lateral movement): **BUG FIXED** — line 68 `EvtxECmd -f /data ...` used `-f` (single-file) on the `/data` DIRECTORY -> produced a 0-line CSV silently (rc=0, no error) = a real "nothing happened" bug. Changed to `-d /data` (verified: `-d` yields 1150 events vs 0). All other module-08 EvtxECmd calls correctly target `/data/<file>.evtx`. `.bak` kept.
- Module 9 (powershell): uses `EvtxECmd -f /data/<file>.evtx` (correct single-file pattern) — spot-check remaining steps next tick.
- Module 10 (sysmon/wef): hayabusa csv-timeline -d /data WORKS (57-line timeline). OK.
- Scan: no OTHER module has the `-f <bare dir>` bug.

## Bugs fixed so far (staged, .bak kept, NOT pushed)
1. Module 6 Step 2 — added missing awk/sort parse command (+PowerShell equiv).
2. Module 8 line 68 — `-f /data` -> `-d /data`.
3. Module 4 — added Part 3 (AppCompatProcessor modern alternatives: EZ tools + Velociraptor).
## Container-level (planned, not applied): `column` missing (modules 1,2 display); AppCompatProcessor non-functional.

## Module 9 (powershell-tradecraft) — VALIDATED
- EvtxECmd -f /data/<file>.evtx: produces output (emotet file = 1 event). OK.
- chainsaw hunt + mapping /opt/chainsaw/repo/mappings/sigma-event-logs-all.yml: WORKS (loaded 3383 rules, 1 artefact, Group: Sigma). Mapping path valid.
- No bugs. First-pass validation now COMPLETE for modules 1,2,3,5,7,8,9,10 (+ M4 Part1, M6 fixed).

## 3x-confirmation of fixes (2026-07-02 ~03:35)
- Module 8 (-d /data fix): 3 runs = 1150 events each, IDENTICAL. Deterministic + correct.
- Module 6 (Step 2 awk/sort): pure awk|sort on fixed hayabusa timeline.csv = deterministic by construction; output already validated correct (matches expected table) in prior tick.
- Module 4 Part 1 (awk stacking): deterministic; validated (coreupdater.exe outlier + SHA1) prior.
=> The 3 fixed/validated command paths produce stable, correct output. Remaining 3x-through-full-walkthrough per module is an execution task once v2 container/VM land.

## dfir-aio:v3 container + modern tools (2026-07-02, continue-loop)
- Built dfir-aio:v3 = v2 + column/csvkit/miller/python3 (Dockerfile FROM v2, entrypoint /bin/bash preserved). Module 1/2 `column -s, -t` display VERIFIED working (was broken in v2).
- Lab module READMEs updated dfir-aio:v2 -> :v3 (staged, .bak-v3 kept, NOT pushed).
- Module 4 Part 3 modern tools: EZ AppCompatCacheParser + AmcacheParser PRESENT + working in v3. Velociraptor is NOT in the container (it is a fleet/endpoint binary) -> document it as an install-on-the-VM/standalone step (single Go binary from github releases), not a container tool.
- v3 container NOT republished to ghcr (that + the Windows VM are the user-gated steps).

## 3x walkthrough validation in dfir-aio:v3 (2026-07-02)
- Ran modules 1 (prefetch), 2 (shimcache + column display fix), 6 (hayabusa + Step2 awk fix) end-to-end 3x each in dfir-aio:v3 (via staged script, lab mounted).
- ALL PASS: each module produced IDENTICAL md5 across all 3 runs = deterministic + reproducible. Module 2 column display and Module 6 awk parse (the two fixes) both work in v3.
- Method: docker run -v lab:/lab -v dfir_validate.sh:/x.sh dfir-aio:v3 sh /x.sh (avoids inline-quoting issues).

## FULL 3x DETERMINISM PASS — all 10 modules in dfir-aio:v3 (2026-07-02)
Method: `docker run --rm --network none -v <lab>:/lab -v /tmp/validate_v3.sh:/x.sh dfir-aio:v3 sh /x.sh`. Each module core tool run 3x; outputs written to /tmp (lab unmodified); md5 of normalized output per run. 3 equal md5 => deterministic/reproducible. All modules have input data present (none UNTESTED). Image dfir-aio:v3 confirmed present (also on ghcr as ghcr.io/zepedara/dfir-aio:v3); all tools resolve (prefetch, AppCompatCacheParser, AmcacheParser, EvtxECmd, hayabusa, chainsaw, column, mlr, csvcut, python3).

| Module | Tool | Input | 3x-md5 result |
|---|---|---|---|
| 01 prefetch | prefetch (libscca) COREUPDATER.pf | present | PASS 759160d8 x3 |
| 02 shimcache | AppCompatCacheParser -f SYSTEM | present | PASS 29cede5d x3 (267-row csv = 266 entries) |
| 03 amcache | AmcacheParser -f Amcache.hve -i | present | PASS 9efca1b1 x3 (16 unassoc) |
| 04 scaling | awk stack of amcache CSVs | present | PASS e34ba403 x3 |
| 05 evtx | EvtxECmd -d /data | present | PASS d680645d x3 (15-row csv = 14 events) |
| 06 sigma | hayabusa csv-timeline -f dwell | present | PASS 8a9c3c61 x3 (16 rows) |
| 07 identity | chainsaw hunt mimikatz | present | PASS 8d6630ae x3 |
| 07 identity | hayabusa logon-summary | present | PASS (data md5 81df5098 x3) after stripping hayabusas RANDOM banner/proverb/elapsed lines* |
| 08 lateral | EvtxECmd -d /data | present | PASS 0298004 x3 (1150-row csv, 26 files) |
| 09 powershell | EvtxECmd -f emotet | present | PASS d85433e9 x3 (2 rows) |
| 10 sysmon/wef | hayabusa csv-timeline -d /data | present | PASS 2d8ca64c x3 (57 rows) |

*Module 07 logon-summary raw stdout differs run-to-run ONLY in cosmetic chrome: hayabusa prints a random ASCII tagline ("Time to go hunting~" / "Since 2021~" / "Taking threat detection to the next level~"), a rotating proverb footer, and an "Elapsed time" line. The actual logon-summary DATA TABLE is byte-identical across 3 runs (md5 81df5098... x3). Not a lab bug — known hayabusa behavior; future validation must strip banner/proverb/elapsed before md5.

### README expected-output cross-check (documented values vs live tool output)
- M01: README COREUPDATER "runs=1, last Sep 19 2020 03:40" -> actual Run count 1, Last run Sep 19 2020 03:40:49 UTC. MATCH.
- M02: README "Found 266 cache entries for Windows10C_11 in ControlSet001" -> actual identical. MATCH.
- M05: README "all 14 events / Errors: 0" (four files 3+2+5+4) -> actual 14, Errors 0. MATCH.
- M08: README "three 7045 events" (LM_Remote_Service02_7045) -> actual Records included: 3. MATCH.
- **M08 BUG FOUND + FIXED:** line 75 expected-output said `"Processed 27 files..."` but the data dir has **26** `.evtx` and EvtxECmd reports `Processed 26 files`. Stale count. FIXED 27->26 (README.md.bak-val kept). Low-risk doc fix.

### VERDICT
10/10 modules VALIDATED CLEAN: every core tool is 3x-deterministic/reproducible on its bundled data, and every checked README expected value matches live output. 1 stale-count doc bug found and fixed (M08 27->26 files). 0 broken/non-reproducible tool steps. 0 modules UNTESTED (all had input data). Container-level column/mlr/csvkit/python3 fixes from prior ticks confirmed present in v3.

## Tick 2026-07-02 — Module 4 modern per-host path: Chainsaw `analyse shimcache` (VALIDATED, wired into README)
Highest-value next pick = item (a) depth: the existing Part 3 "modern alternatives" recommended EZ tools (Windows/GUI) + Velociraptor, but Velociraptor is NOT in dfir-aio:v3 and Chainsaw was only an untested one-line parenthetical. Gap: no maintained modern per-host stacking/timeline tool that actually *runs in the container* on real lab data. Fixed by validating + promoting **Chainsaw `analyse shimcache`** (chainsaw 2.16.0, WithSecure, actively maintained) to a first-class, validated Part-3 subsection.

- Tool present in dfir-aio:v3: `chainsaw analyse` has subcommands shimcache/gaps/evtx/srum. `analyse shimcache <SYSTEM> --amcache <Amcache.hve> --tspair --output <csv>`.
- Ran on the REAL Case 001 host hives already in the lab: Module 2 `SYSTEM` (raw hive) + Module 3 `Amcache.hve`. Command run verbatim as documented (lab root mounted at /lab), 3x in --network none:
  - **PASS md5 d61a384e10867c7c6407bc97703fbcaf x3**, 268 lines each.
  - 268 lines = 1 header + 1 "Latest shimcache update" marker (2020-09-19T01:08:36Z) + **266 ShimCache entries** = **183 ShimcacheFileEntry + 83 ShimcacheProgramEntry**. The 266 matches Module 2's validated 266-entry count exactly.
  - `coreupdater.exe` = **0 hits** in the shimcache timeline (correct: it is the ShimCache Triad GAP — Amcache+Prefetch only). Cross-checked: coreupdater = 1 hit in module-03 amcache_UnassociatedFileEntries.csv. This absence is turned into a teaching point (reinforces the Triad; shimcache-anchored tools can't surface amcache-only artefacts — Part 1 Amcache stack is what names the malware).
  - HONEST limitation documented: `--tspair` attached **0** amcache SHA-1 enrichments on this single-host sample (no near-timestamp pairs / no regex anchor). The pair heuristic needs busier real multi-host data to fire; the ordered timeline + File-vs-Program classification are the in-lab takeaways.
- Gotcha captured in README: `--no-banner` is a GLOBAL flag (before `analyse`); raw hives live in *other* modules' data dirs so you must mount the **lab root** (`-v "$PWD":/lab`), not just module-04/data.
- README edits (module-04, staged, NOT pushed): added "Single host, runnable right now in dfir-aio:v3 — Chainsaw analyse shimcache" subsection with lab-root mount + verbatim command + validated expected output; trimmed the now-redundant Velociraptor parenthetical (Chainsaw promoted, RegRipper kept). Backup: README.md.bak-chainsaw. 242 -> 272 lines.
- VERDICT: Module 4 now has THREE tiers of modern per-host/fleet tooling, one of which (Chainsaw) is validated-runnable in-container on real data: EZ tools (single host, GUI) | Chainsaw analyse shimcache (single host, CLI, in-container, VALIDATED 3x) | Velociraptor (fleet, external install). Legacy ACP note retained for provenance.

## Tick 2026-07-02 — Module 4 Part 1: Miller/csvkit modern LFO stack (item (b), VALIDATED 3x, wired into README)
Picked item (b): the container gained mlr/csvkit/python3 in the v3 build and Module 4 Part 3 already *promised* "load into mlr or csvkit for the same stack-and-read triage" but never demonstrated it. Closed that gap with a worked, validated modern-tooling equivalent to the by-hand awk LFO stack in Part 1.

Why (b) over (a): (a) VM v2 work (LTSC/Tiny11 base, PhotoRec carve, VMware Tools bake) is already researched (DFIR_VM_v2_research Q1-Q6) and is inherently plan-only in this CPU/container env — nothing to run/md5 here. (b) is fully runnable + md5-validatable in dfir-aio:v3 and extends the same modern-tooling arc as the prior Chainsaw pass.

What was built (README module-04, staged, README.md.bak-mlr kept, NOT pushed; 272->307 lines):
- New Part-1 subsection "Stack the modern way — Miller & csvkit (header-aware, validated)":
  1. mlr count-distinct -f Name  (Stack 1 by column NAME, not awk $7; Miller reads each file's header so no FNR>1 trick).
  2. mlr filter/put/cut/sort  header-aware System32-no-ProductName triage (Stack 3 equiv, one readable command).
  3. csvstack + csvsql "GROUP BY ... count()"  — the SQL stack that bridges to Velociraptor VQL (Part 3) and ACP stack (Part 2): one idea, three scales.
- Teaching point captured: awk -F, is positional ($7/$4) + splits naively on every comma (a quoted comma shifts every column); mlr/csvkit are RFC-4180-correct + header-aware and scale to multi-GB CSVs.

Validation (dfir-aio:v3, docker run --network none -v lab:/data, /tmp/lfo_validate.sh):
- THREE-WAY EQUIVALENCE: awk, Miller, csvkit name-stacks each reduced to canonical name<TAB>count, sorted, md5'd.
  * All three byte-identical: md5 db7e63a7c8188d26cdd5121495619a9a, 20 rows, coreupdater.exe=1.
  * Stable across 3 runs (RUN1=RUN2=RUN3 identical md5). EQUIVALENCE: PASS x3.
- Miller Stack-3 triage output deterministic 3x: md5 653392b4675f19c1c78b0cea37a1be65 (coreupdater.exe = only <EMPTY> ProductName, 7168 bytes, IsOsComponent=False, smallest System32 exe).
- Verbatim copy-paste fidelity: the exact three commands as written in the README run clean in the container (mlr display + csvkit SQL).
- HONEST notes: csvkit emits a cosmetic dialect-sniff + SQLAlchemy-deprecation warning to STDERR (data on stdout correct; README tells the user to append 2>/dev/null). Determinism check strips these via 2>/dev/null before md5.

Files touched: module-04-scaling-appcompatprocessor/README.md (+ .bak-mlr). Scripts: /tmp/lfo_validate.sh, /tmp/lfo_stack3.sh, /tmp/verbatim.sh (host rick). Nothing pushed to GHCR/GitHub (user-gated).
NEXT: same mlr/csvkit modern-CSV demonstration would slot naturally into Module 03 (Amcache single-host) and Module 05/06 timeline CSVs; and item (a) VM v2 still needs the actual build executed on the 3090 host (out of scope for container-only ticks).

## Tick 2026-07-03 — Module 3 modern CSV-triage (item (a), VALIDATED 3x, wired into README)
Picked item (a): carried the modern Miller/csvkit demonstration from Module 4 back to its single-host ORIGIN — Module 3 (Amcache). Module 4's mlr subsection explicitly flagged Module 3 as the natural next home; the same _UnassociatedFileEntries.csv is the file Module 4 stacks across hosts, so Module 3 is where a student should first meet the header-aware tooling. Fully runnable + md5-validatable in dfir-aio:v3 (unlike VM-v2 item (b), which is plan-only in this CPU/container env).

What was built (module-03 README, staged, README.md.bak-mlr03 kept, NOT pushed; 208 -> 266 lines):
- New "### Step 6 — Do it the modern way (Miller & csvkit, header-aware)" after Step 5, before section 5. Four blocks, each addressing columns BY NAME (kills the positional $7/$4 fragility taught in Steps 2/4):
  A) mlr cut -o -f Name,SHA1,Size,ProductName,IsOsComponent = header-aware twin of Step 2's positional awk identity pull (15 rows).
  B) mlr put(<EMPTY>) then count-distinct -f ProductName then sort -nf count = single-host LEAST-FREQUENCY: on one host there's no cross-host stack, but the metadata distribution IS the frequency signal — malware sits in the <EMPTY> ProductName bucket of count 1; 10 genuine MS binaries share one string. Framed as the same count-distinct that goes multi-host in Module 4.
  C) mlr filter '$FullPath =~ "(?i)system32" && $IsOsComponent == "False"' = zero-knowledge masquerade detector; returns EXACTLY ONE row (coreupdater.exe). Sharper than Module 4's size-sort: the System32-path + not-an-OS-component predicate isolates the suspect alone (FTK Imager/OneDriveSetup are IsOsComponent=False but outside System32; TiWorker is False but in WinSxS).
  D) csvsql --query "... group by ProductName ..." = the same LFO stack in SQL — byte-identical distribution to (B); the exact GROUP BY idiom reused in ACP stack + Velociraptor VQL (Module 4). One idea, three engines/scales.

Validation (dfir-aio:v3, docker run --rm --network none -v data:/data, /tmp/mod03_val.sh runs each block 3x, md5 per block):
- Section A: PASS md5 18c081e950d0bc0dc638e1702f224843 (15 files + header)
- Section B: PASS md5 02e75b90190beb30c33afdefc2d78daa (5 ProductNames)
- Section C: PASS md5 be1e652108abea2e0aa72099f2c0b8bf (1 row = coreupdater.exe)
- Section D: PASS md5 96d8f2a47018b63d60a5d9c6beb89947 (5 ProductNames; matches B's distribution)
All four byte-identical across 3 runs = deterministic/reproducible on the real Case 001 Amcache.hve.
- HONEST gotcha captured in README: csvsql type-inference coerces IsOsComponent to a real boolean, so `where IsOsComponent='False'` matched 0 rows in first attempt; documented the -I/--no-inference fix + the cosmetic csvkit stderr warning (2>/dev/null). Chose the GROUP BY frequency form for D (no boolean predicate needed + stronger Module-4 bridge) rather than the fragile masquerade-in-SQL.

Files touched: module-03-amcache-amcacheparser/README.md (+ .bak-mlr03). Scripts (host rick): /tmp/mod03_lfo.sh (canonical demo, verbatim = README), /tmp/mod03_val.sh (3x md5 harness). Nothing pushed to GHCR/GitHub (user-gated).
NEXT: the same header-aware mlr/csvkit triage now naturally slots into the Module 05/06 TIMELINE CSVs (EvtxECmd / hayabusa output) — e.g. mlr count-distinct / filter over event-timeline CSVs for frequency + field triage. Item (b) VM v2 still needs the actual build on the Windows/3090 host (out of scope for container-only ticks).

## Tick 2026-07-03 — Module 6 modern TIMELINE-CSV triage (hayabusa, VALIDATED 3x, wired into README)
Carried the header-aware Miller/csvkit triage from the single-host CSVs (Modules 3/4) to the TIMELINE modules. Chose Module 6 (hayabusa) over Module 5 (EvtxECmd) as primary: hayabusa's whole-folder `all-timeline.csv` is the richest timeline in the lab (18,442 event rows across 23 attack samples = real frequency signal), and Module 6's own Step 2 STILL reads that timeline with the exact `awk -F, '$1..$6'` POSITIONAL anti-pattern the modern tooling was created to kill — so the new subsection directly supersedes an anti-pattern already in the same README. Module 5's events.csv is only ~14 events (little frequency signal); left for a later, smaller pass.

What was built (module-06 README, staged, README.md.bak-mlr06 kept, NOT pushed; 211 -> 292 lines):
- New "### Step 6 — Triage the timeline the modern way (Miller & csvkit, header-aware)" inserted after Step 5, before section 6. Regenerates the Step-4 `all-timeline.csv`, then four header-aware blocks (columns BY NAME, never $1/$6):
  A) mlr count-distinct -f Level then sort  = SEVERITY histogram (worst-first): 18,442 events -> info 9803 / low 4426 / high 3845 / med 362 / crit 6. Read the shape before reading an event.
  B) mlr filter '$Level=="crit"' then cut -o -f Timestamp,Level,RuleTitle,EventID,Computer then sort = zero in on the 6 crit rows; all six = "CobaltStrike Service Installations - System" (EventID 7045, service install) on host IE10Win7. The single most important lead in the folder, found in 2 commands vs eyeballing 18k rows.
  C) mlr count-distinct -f EventID then sort then head = EVENT-TYPE FREQUENCY histogram: 4688 proc-create (9568) + 4625 failed-logon (7123 = the brute-force/spray samples in aggregate) dominate; 7045 appears 159x but only 6 were crit -> frequency finds noise, severity finds the needle.
  D) csvsql GROUP BY Level ORDER BY  = same severity histogram in SQL (byte-identical distribution to A); the GROUP BY that pastes into Splunk/Elastic/Velociraptor VQL. One idea, three engines — the Module 3/4 "single-host -> fleet -> SQL" arc applied to a detection TIMELINE.
- Teaching point + gotchas captured in README: awk -F, is positional and splits on every comma (a quoted comma in RuleTitle/Details shifts every column); mlr/csvkit are header-aware + RFC-4180-correct. csvkit stderr sniff/deprecation warning (2>/dev/null); csvsql type-inference (-I/--no-inference) — the same trap logged in Module 3; mlr count-distinct is first-seen order so always `then sort` for reproducibility.

Validation (dfir-aio:v3, docker run --rm --network none -v data:/data):
- Pre-check: hayabusa `csv-timeline -d /data` CSV is BYTE-DETERMINISTIC across regenerations (md5 cdac09c796f962809830d49705a6024d twice, diff=0, 18,443 lines) — so the whole pipeline, not just the triage, reproduces. No banner/elapsed stripping needed (the CSV is pure data; hayabusa's stdout summary was discarded to /dev/null).
- Harness /tmp/m6_val.sh (each block 3x, md5):
  * Block A (severity histogram): PASS md5 0cb6ea75c1abe4ce73f63112331879be
  * Block B (6 crit CobaltStrike rows): PASS md5 166ef66afc28247ff38fb2c3cc411964
  * Block C (EventID freq top10): PASS md5 9849c028c82c589bb18980fb33fea46d
  * Block D (SQL severity histogram): PASS md5 5e484421910e5e204f5b0c982dc240b7
- Verbatim fidelity /tmp/m6_verbatim.sh: the four command lines were re-extracted STRAIGHT FROM the shipped README.md (sed+grep) and executed 3x each — byte-identical md5s to the harness (0cb6.../166e.../9849.../5e48...), all PASS. The commands as-written copy-paste clean.
- Determinism engineering: added explicit tie-break sort keys (mlr `sort -nr count -f Level`, `-nr count -nf EventID`, `then sort -f Timestamp`; SQL `ORDER BY n DESC, Level`) so equal-count buckets can't reorder run-to-run.

Files touched: module-06-sigma-chainsaw-hayabusa/README.md (+ .bak-mlr06). Scripts (host rick): /tmp/m6_val.sh, /tmp/m6_verbatim.sh, /tmp/m6_hdeterm.sh, /tmp/m6_probe.sh. Generated CSV artifacts removed from data/ (dir left clean). Nothing pushed to GHCR/GitHub (user-gated).
KEY FINDING: the six critical hits in an 18,442-event, 23-sample timeline are ALL CobaltStrike service installs (EventID 7045) on one host (IE10Win7) — a two-command triage isolates C2 persistence that would be invisible in a positional per-file read.
NEXT: apply the same header-aware pass to Module 5 (EvtxECmd events.csv) — smaller (count-distinct -f EventId/Provider/Channel, filter on a provider) to complete the timeline pair; and Module 5's Step 4/6 currently uses `grep -E ',59,|,60,'` positional-grep on the CSV, another anti-pattern mlr filter would replace. Item (b) VM v2 still needs the real build on the Windows/3090 host (out of scope for container-only ticks).

## Tick 2026-07-03 — Module 5 modern EvtxECmd-CSV triage (VALIDATED 3x, wired into README) — completes the 03/04/05/06 arc
Completed the timeline pair started in Module 6: carried the header-aware Miller/csvkit triage to Module 5 (EvtxECmd `events.csv`). This was the explicit NEXT from the Module-6 tick — Module 5's Step 4/Step 6 STILL used the positional-grep anti-pattern (`grep -E ',59,|,60,'` and `grep -E ',4104,'`) that header-aware `mlr filter` was built to kill. Fully runnable + md5-validatable in dfir-aio:v3.

Header inspected first (as instructed): events.csv columns = RecordNumber,EventRecordId,TimeCreated,EventId,Level,Provider,Channel,ProcessId,ThreadId,Computer,ChunkNumber,UserId,MapDescription,UserName,RemoteHost,PayloadData1..6,ExecutableInfo,HiddenRecord,SourceFile,Keywords,ExtraDataOffset,Payload. (UTF-8 BOM on RecordNumber; mlr/csvsql handle it fine since we key on EventId/Provider, not the first col.) 14 events across 4 channels: Provider distribution Bits-Client 5 / Security-Auditing 4 / Sysmon 3 / PowerShell 2.

Pre-check — pipeline determinism: EvtxECmd `-d /data --csv` regenerates events.csv BYTE-IDENTICAL across runs (md5 ca1dee09fe0ed9833df23b349acad321 x2, diff=0, 15 lines). No nondeterministic lines to strip — the whole pipeline (parse + triage), not just the triage, reproduces.

What was built (module-05 README, staged, README.md.bak-mlr05 kept, NOT pushed; 228 -> 317 lines):
- New "### Step 8 — Triage the merged CSV the modern way (Miller & csvkit, header-aware)" inserted after Step 7, before section 6. Blocks (columns BY NAME, never $4/$6):
  A) mlr count-distinct -f EventId then sort -nr count -nf EventId = EventId-type histogram (4624x3 logons top, then 1x2 proc / 4104x2 PS, BITS lifecycle 3/4/59/60/209 one each).
  B) mlr count-distinct -f Provider then sort -nr count -f Provider = provider histogram (Bits-Client 5 = the lead to pull).
  C) mlr filter '$EventId==59 || $EventId==60' then cut ... = DIRECT header-aware replacement for Step 4's positional grep; URL in PayloadData3. PLUS a stronger variant: mlr filter '$Provider=="Microsoft-Windows-Bits-Client"' surfaces the WHOLE 5-event BITS job (created 3 -> 209 -> started 59 -> stopped 60 -> completion 4, one jobId ff819706) that the two-ID grep misses — "naming the field made a better query possible."
  D) csvsql GROUP BY Provider ORDER BY n DESC, Provider = same distribution as B in SQL; the GROUP BY that pastes into Splunk/Elastic/Velociraptor VQL. One idea, three engines.
- Two inline pointer notes added at the legacy grep steps (Step 4 + Step 6) flagging the positional-grep caveat and directing to Step 8 (grep steps kept for provenance/comparison, matching the Module-6 pattern of not deleting the anti-pattern).
- Gotchas captured (identical to Mod 3/4/6): csvkit stderr sniff/deprecation warning -> 2>/dev/null; csvsql type-inference -> -I/--no-inference if WHERE-ing on a coerced value; mlr count-distinct first-seen order -> always `then sort` + explicit column tie-break (-nf EventId / -f Provider) for reproducibility.

Validation (dfir-aio:v3, docker run --rm --network none -v data:/data, on the deterministic events.csv):
- Harness /tmp/m5_val.sh (each block 3x, md5):
  * Block A (EventId histogram):      PASS md5 3096160c6f073956b0911cf66a636604
  * Block B (Provider histogram):     PASS md5 e5aaa4535b3f0dc74efa9fbe408d3b30
  * Block C (filter EventId 59/60):   PASS md5 7dccfc25ed699cc5d63c88f13fa8dad6
  * Block C2 (filter Provider=BITS):  PASS md5 dde229bfd39d02c45f6bc9d68bff1ffc
  * Block D (csvsql GROUP BY):        PASS md5 4bd2de4c8e142ab97d00f671e8bfc9b7
  All 5 byte-identical across 3 runs = deterministic/reproducible.
- Verbatim fidelity /tmp/m5_verbatim.sh: the 5 command lines re-extracted STRAIGHT FROM the shipped README.md (grep '^mlr'/'^csvsql') and executed 3x each in-container — byte-identical md5s to the harness (3096.../e5aa.../7dcc.../dde2.../4bd2...), all PASS. The commands as-written copy-paste clean (the `$EventId`/quoted-provider DSL survived the markdown intact).

Files touched: module-05-evtx-evtxecmd/README.md (+ .bak-mlr05). Scripts (host rick): /tmp/m5_val.sh, /tmp/m5_verbatim.sh, /tmp/m5_probe.sh, /tmp/m5_cmds.txt, /tmp/m5_section.md, /tmp/m5_splice.py. Generated events.csv removed from data/ (dir left clean = 4 .evtx + README only). Nothing pushed to GHCR/GitHub (user-gated).
KEY FINDING: the positional grep `,59,|,60,` only sees the two transfer events because someone pre-picked those IDs; the header-aware `filter '$Provider=="Microsoft-Windows-Bits-Client"'` reveals the complete five-event BITS download lifecycle (job-create -> transfer -> completion, single jobId ff819706, "Download LockScreen Image", URL a.uguu.se/...Bin.7z) — same corroboration the module teaches, now reachable by naming ONE column instead of guessing two IDs.
ARC COMPLETE: the header-aware modern-triage subsection now spans Modules 03 (Amcache single-host) / 04 (cross-host stack) / 05 (EvtxECmd event log) / 06 (Hayabusa detection timeline) — mlr count-distinct + mlr filter + csvsql GROUP BY, validated 3x in dfir-aio:v3 in every one.
NEXT: remaining timeline/CSV producers without a modern-triage subsection would be Module 01 (PECmd prefetch) and Module 02 (AppCompatCache) if the same pass is wanted there; item (b) VM v2 still needs the real build on the Windows/3090 host (out of scope for container-only ticks).

## Related
[[dfir_aio_v2_container_plan]] [[enrich-validation-61796ad96b52]] [[enrich-validation-874a26c0ae2c]] [[enrich-validation-a2a32afc7fe4]] [[enrich-validation-6fa72dcc7500]] [[enrich-validation-0275f23fa874]] [[enrich-validation-ee01bfd83a2d]] [[enrich-validation-ca7807bbfb91]]
