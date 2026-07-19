---
title: DFIR Training-Lab — Quality & Sourcing Review
project: rem
kb: dfir_training
---

# DFIR Training-Lab — Quality & Sourcing Review

**Scope:** read-only review of `zepedara/dfir-training-lab` (snapshot of `origin/main`, commit `a933d95`, exported to `/tmp/labsnap`). 15 modules (01-12, 14, 15, 16; **no module-13** — intentionally reserved) + capstone (module-11), plus `README.md`, `COURSE.md`, `GLOSSARY.md`, `ANSWER-KEY.md`.
**Method:** each module rated on (1) commands sensible & showcase the tool, (2) investigation coherent within the Case-001/coreupdater arc, (3) sourcing present/reputable/accurate (2-3 claims spot-checked per module, several against external sources). No repo files were modified.

**Headline:** This is an unusually strong, carefully written lab. Tool syntax is correct and version-aware throughout, event IDs / logon types / hive paths / hash types are accurate (the classic traps are *taught*, not fallen into), and every module has a real, reputable Sources section. External spot-checks (DFIR-Madness Case 001 coreupdater SHA1/size/timeline, the InCTFi memory image, the real `9sEoCawv` Run-key persistence) all verified TRUE. The real problems are a handful of **course-level consistency/honesty issues**, not technical errors.

---

## Per-module table

| Module | Commands sensible? | Investigation coherent? | Sourcing solid? | Top issue |
|---|---|---|---|---|
| 01 Prefetch / PECmd | Good | Good | Good | "Existence proves execution" stated a bit absolutely; hands-on tool is actually libscca `prefetch`/`sccainfo`, not PECmd (disclosed in glossary) |
| 02 ShimCache / AppCompatCacheParser | Good | Good | Good | Claim that an entry is created by *merely browsing* a file in Explorer is outdated for Win10/11 and contradicts the module's own Step-4 mechanism note |
| 03 Amcache / AmcacheParser | Good | Good | Good | None material (SHA1 + 4-zero-pad detail verified) |
| 04 Scaling / AppCompatProcessor | Good | Good | Good | Count=3 "noise band" is an artifact of synthetic peers seeded with the real host's SHA1s — disclosed, but instructors should know it's constructed |
| 05 Event logs / EvtxECmd | Good | Good* | Good | No tie to the Case-001/coreupdater arc — standalone desktopimgdownldr story |
| 06 Sigma / Chainsaw + Hayabusa | Good | Good* | Good | Illustrative detection counts may differ across rule-set versions ("your numbers may vary" caveat warranted) |
| 07 Identity / credential theft | Good | **Adequate** | Good | Marquee dump→abnormal-logon chain is **narrated, not demonstrable** on shipped data (unrelated captures, different hosts); baseline reuses M05's Type-2 logon sample |
| 08 Lateral movement | Good | Good* | Good | Citation nit: "7045" cited under the MS-Learn **4697** URL (7045 is a System-log SCM event with no MS-Learn page); body text is correct |
| 09 PowerShell tradecraft | Good | Good* | Good | None material |
| 10 Sysmon + WEF | Good | Good* | Good | None material (full Sysmon ID map + WEF design verified correct) |
| 11 Capstone | Good | Good | Good | Composite case: initial-access shown (desktopimgdownldr → a.uguu.se) is a technique sample, not real Case-001 entry (RDP brute-force + IE download from 194.61.24.102). Disclosed, but mistakable for ground truth |
| 12 Memory / Volatility 3 | Good | Good | Good | None material — flawless v3 syntax, explicitly teaches "no `--profile`"; uses a different (insider-CTF) image by design |
| 14 Malicious documents | Good | Good* | Good | None material — version-specific quirks (oledump stdin, Didier tools no `.py`) show it was run for real |
| 15 Filesystem & timelines | Good | Good | Good | None material — textbook `$SI` vs `$FN` timestomp teaching; synthetic image clearly labeled |
| 16 Registry / RegRipper | Good | Good | Good | DC service-install time `03:27:49Z` vs public writeups' `02:27:49` (known ~1-hr Case-001 timezone offset) — faithful to the raw hive, worth a student note |

\* internally coherent, but does **not** reference coreupdater/Case-001 — see course-level finding #1.

---

## Course-level assessment

**Order & progression:** sound. Part A (1-4, the execution Triad: ran → seen → identity → scale) → Part B (5-10, intrusion hunting across the logs) → capstone (11) → advanced add-ons (12 memory, 14 maldocs, 15 disk/timeline, 16 registry). Difficulty ramps sensibly; the advanced modules (12/14/15/16, 345-414 lines) are the deepest and correctly placed after the capstone. No real redundancy — the few deliberate overlaps (LSASS dump seen via Sysmon 10 in M07/M10 and via 4104 in M09) are intentional "two-sensor" lessons.

**The biggest issues are consistency/honesty, not correctness:**

1. **The "single narrative threads every module" claim is overstated.** `coreupdater`/Case-001 appears in modules 01-04, 11, 12 (by explicit contrast), 15, 16 — but **never in 05-10 or 14**, which use generic public technique captures (EVTX-ATTACK-SAMPLES / hayabusa-sample-evtx on hosts like MSEDGEWIN10/IEWIN7). The arc is *assembled* at the capstone via "Pivot" sections, not carried by the Part B evidence. This is defensible (you can't make real public captures feature a fictional binary) and the data READMEs are transparent — but README/COURSE oversell continuity. **Recommend softening the wording** to say Part B teaches techniques on standalone public samples that the capstone then fuses.

2. **Native-vs-container contradiction across the repo.** Module bodies + COURSE.md say tools are "installed natively and already on your PATH — no container, no Docker." But multiple `data/README.md` files (incl. the capstone) say analysis runs **inside the `dfir-aio:v2` container** via `docker run -it --rm --network none -v "$PWD":/data dfir-aio:v2`. The lab can't be both "no Docker" and "run the container." **Reconcile the delivery story** (e.g., "available both natively on the lab VM and in the dfir-aio container").

3. **COURSE.md §4 formatting bug.** The Module 15 and Module 16 headers are run together; the description block under "16" actually describes **Module 15** (filesystem / `$SI` vs `$FN` / timestomping), leaving **Module 15 with no description** and **Module 16 (Registry) mis-described**.

4. **Stale "advanced track = 12 → 14 → 15" text.** COURSE.md and README repeat this in several places (suggested path, study plan, the ASCII map note) and **omit Module 16**, even though 16 now exists and is in the curriculum table. Update to "12 → 14 → 15 → 16".

**What's genuinely good:** COURSE.md's plain-language DFIR intro, the Triad framing table, and the "absence isn't innocence" theme are excellent pedagogy. GLOSSARY is accurate and sourced (every event ID, logon type, GrantedAccess mask, and the DCSync/4662 logic check out). ANSWER-KEY is grounded in real values from the bundled data and is internally consistent with the modules.

---

## Prioritized fixes (most important first)

1. **(High) Reconcile native-vs-container wording** across all module bodies, COURSE.md, and the `data/README.md` files — it is actively contradictory and will confuse students about how to run *anything*.
2. **(High) Soften the "single narrative" overclaim** in README/COURSE; state explicitly that modules 05-10 and 14 use standalone public technique samples and the Case-001 arc is fused at the capstone.
3. **(Medium) Fix COURSE.md §4** merged Module 15/16 headers — Module 15 currently has no description and Module 16 carries Module 15's text.
4. **(Medium) Update "12 → 14 → 15" to include Module 16** everywhere it appears in COURSE.md/README.
5. **(Medium) Module 02:** soften the "an entry is created by merely *browsing* a file in Explorer" mechanism claim — outdated for Win10/11 and in tension with the module's own Step-4 explanation. (Conclusion "existence, not execution" is correct; only the mechanism is over-stated.)
6. **(Medium) Module 07:** add a worked, time-correlated dump→logon example, or flag more clearly that the chain is illustrative because the shipped samples are unrelated captures — it's the one place the headline lesson can't be exercised on the data.
7. **(Low) Module 11:** add a line clarifying the desktopimgdownldr initial-access is a stand-in technique sample, not the real Case-001 entry vector (RDP brute-force + IE download from 194.61.24.102).
8. **(Low) Module 16:** one-line note on the ~1-hour Case-001 timezone offset (`03:27:49` vs public `02:27:49`).
9. **(Low) Module 01:** soften "the file's mere existence is proof it executed at least once" with the standard caveat (planted/copied `.pf`). **Module 08:** fix the 7045-under-4697 citation. **Module 04:** instructor note that the Count=3 baseline is partly manufactured by the synthetic peers.

---

## Verdict

15 of 15 modules are technically sound and well-sourced; 14 rate Good on all three axes, with Module 07 dropping to Adequate on coherence only because its central correlation can't be demonstrated on the bundled data. Spot-checks against external sources all confirmed. There are **no wrong event IDs, no wrong hive paths/hash types, no version-mismatched commands, and no invented sources** anywhere in the lab. The fixes worth making are about the *course wrapper* (continuity overclaim, native-vs-container story, the COURSE §4 header bug, the stale 12→14→15 numbering) plus two small per-module accuracy softenings (M02 ShimCache mechanism, M07 narrated-not-shown chain). Fix those and this is an excellent, defensible training lab.

*Review generated read-only against snapshot `origin/main@a933d95`. No repository files were edited.*

## Related
[[rem/dfir_training_knowledge_db/INDEX]] [[LAB-ADDITIONS-RESEARCH]] [[enrich-validation-ca7807bbfb91]] [[enrich-validation-73bfc8a8fc34]] [[V3-BUILD-AND-PROVE-PLAN]] [[enrich-samples-791607d24df8]] [[enrich-validation-22ec763ffbda]] [[enrich-validation-a2a32afc7fe4]]
