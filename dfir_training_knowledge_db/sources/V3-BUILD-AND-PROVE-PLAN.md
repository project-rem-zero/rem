---
title: DFIR Lab VM — V3 Build-and-Prove Plan
project: rem
kb: dfir_training
---

# DFIR Lab VM — V3 Build-and-Prove Plan

**Date:** 2026-07-14 · **Status:** ready-to-execute · **Repo:** `~/dfir/dfir-lab-vm`
**Premise (from V3_LESSONS.md):** v2 shipped the correct **native-first** lab CONTENT but almost none of the native TOOLS the content needs. Tonight that gap was closed by hand and the lab now validates **14 pass / 0 fail** via `tools/validate_lab.sh`. The proven tool recipe is committed at `scripts/35-native-forensic-tools.ps1`.

The V3 job is to **turn tonight's hand-fix into a repeatable, gated build**: provisioning installs the proven tool set, the guest self-validates every module command over SSH, and packaging is **refused** unless validation passes and SSH answers at first boot. Everything is native Git-Bash — **no container / no WSL2 / no nested-virt** on the primary path.

---

## 1. Definition of Done for V3 (hard gate)

V3 is DONE only when every box is checked, **in this order** (later steps must not start until earlier ones pass):

- [ ] **Provision completes** cleanly: native tool chain `05 → 30 → 34 → 35 → 36 → 40` runs with no fatal errors (see §2), container scripts `00/10/20` are removed from the primary build (or gated behind a preflight — see §6).
- [ ] **All referenced data resident** (§3): every hive/image/log/evtx a module command touches exists under that module's `data/` on disk; no runtime fetch. `40-clone-lab.ps1` has run every `get-data.sh` at build time.
- [ ] **Chainsaw rules canonical** (§3): `/opt/chainsaw/{sigma,repo/mappings}` exists in-guest and every module references that one path identically; zero placeholder paths remain.
- [ ] **Self-contained commands** (§3): every prereq (`mkdir -p dump`, etc.) is a literal line inside the ```bash block, not prose.
- [ ] **Validation gate PASSES in-guest**: Packer runs `tools/validate_lab.sh` inside the guest over the build communicator **after** all provisioning and **before** shutdown. Build **fails hard** unless the harness prints `PASS` for every non-stub module — i.e. **`validate_lab.sh returns 14/14 (or N/N)`** (module-04 is a legitimate `SKIP` overview stub, not a failure).
- [ ] **SSH reachable at first boot**: sshd is installed, auto-starts, and answers on a **freshly booted** guest (not just the still-running provision session). Verified by a post-restart WinRM/SSH probe before capture.
- [ ] **Capture only now**: the `.vmx`/artifact is captured **only after** validation passed AND SSH answered on a clean boot, from a stable powered-off desktop (OOBE complete, no half-provisioned state — the v2 mid-provision capture bug).
- [ ] **Offline proof**: `60-verify-offline.ps1` confirms nothing reaches the network at runtime.
- [ ] **Docs reconciled** (§5): native-vs-container wording fixed everywhere so students aren't told both "no Docker" and "run the container."

> **Milestone ordering rule (the whole point of V3):** `provision → validate (14/14) → SSH-clean-boot probe → capture`. Never capture on hope. The gate turns "we think it works" into "it demonstrably ran end-to-end in the guest."

---

## 2. Ordered build stages (map proven recipe → provision scripts)

Rewrite the Packer provisioner list (currently `00-wsl2 → restart → 10-docker → 20-dfir-aio → 30 → 40 → 50 → 55 → 60`) to the **native-first** chain. Container stages `00/10/20` come out of the primary path.

| Order | Script | Installs / does | Depends on |
|---|---|---|---|
| 1 | `05-native-toolbox.ps1` | Git-for-Windows (portable) → bash + GNU coreutils; Miller (`mlr`); csvkit; creates `C:\dfir\tools\native-shim`; puts everything on **machine PATH** | fresh guest |
| 2 | `30-windows-tools.ps1` | EZ tools (PECmd/EvtxECmd/AmcacheParser/AppCompatCacheParser…) | 05 |
| 3 | `34-native-tools.ps1` | chainsaw + sigma rules + mappings, hayabusa (the evtx/sigma engines) | 05 |
| 4 | **`35-native-forensic-tools.ps1`** (the proven single-source-of-truth) | Python 3.12 + `pip volatility3 oletools`; Didier Stevens (`oledump/zipdump/pdfid/pdf-parser` + `plugin_http_heuristics.py`); RegRipper3.0 + Perl `Parse::Win32Registry` (from CPAN — Git's Perl omits it); Sleuth Kit `mactime`; **all bash shims**; **materializes `/opt/chainsaw/{sigma,repo/mappings}`** | 05, 30, 34 |
| 5 | `36-shim.ps1` | finalize/verify extensionless shims (`prefetch→PECmd`, `vol`, `chainsaw`, `olevba/oleid/mraptor`, `oledump`, `rip`, `mactime`, `zipdump/pdfid/pdf-parser`) resolve as bare names in Git-Bash | 35 |
| 6 | `40-clone-lab.ps1` | clone `zepedara/dfir-training-lab` → `C:\dfir\lab`; **run every `get-data.sh` at build time** so all evidence is resident (air-gap); drop the WSL/`/mnt/c` clone fallback on the native path | 05 |
| 7 | `50-shortcuts-readme.ps1` + `55-content-update.ps1` | desktop shortcuts, README, content freshening | 40 |
| 8 | **VALIDATE** (new provisioner) | run `tools/validate_lab.sh` in-guest; **non-zero / any FAIL aborts the Packer build** before shutdown | 05–40 all done |
| 9 | `60-verify-offline.ps1` | prove no runtime network dependency | validate passed |
| 10 | **SSH-clean-boot probe** (new) | `windows-restart` then re-connect + probe sshd on the freshly booted guest | validate + offline OK |

**Packer wiring notes**
- Scripts that install machine-wide / touch HKLM need `elevated_user`/`elevated_password` (as `20`/`60` already do).
- Insert a `windows-restart` after `05` if PATH/env changes need a fresh session for later scripts to see the tools.
- The VALIDATE provisioner should be a `powershell` step that shells Git-Bash: `& C:\dfir\tools\git\bin\bash.exe -lc "bash /c/dfir/validate_lab.sh /c/dfir/lab"` and returns the harness exit code so Packer aborts on failure. Copy `tools/validate_lab.sh` into the guest at `C:\dfir\validate_lab.sh` during provisioning.

**Container caveats — apply ONLY if the optional container path is kept (see §6):**
- **Store-less Windows** (build 26100 Enterprise/eval, no Microsoft Store): inbox `wsl --install` is a dead stub — install the standalone **WSL MSI** from `github.com/microsoft/WSL/releases`.
- Set **`vhv.enable="TRUE"`** in the Packer `.vmx` for nested virt.
- These caveats are **irrelevant to the primary native build** and should not gate it.

---

## 3. Data & content packaging rules (generalized from tonight's bugs)

Turn each specific v2 bug into a standing rule the build enforces:

1. **Bundle every referenced artifact.** *(module-16 shipped NTUSER/SAM/SYSTEM/UsrClass but not the SOFTWARE hive its `run`/`uninstall`/`networklist` plugins parse.)*
   → **Rule:** a module is "done" only if **every** hive/image/log/evtx/pcap its commands touch is physically in `data/`. Add a build-time check: for each module, grep the ```bash blocks for file arguments and assert each path exists under `data/`. Carry the **real evidence hives**, not `reg save` stand-ins.

2. **Setup steps live inside the bash block.** *(module-12's `vol -o dump … --dump` needs `dump/`; the `mkdir -p dump` was only in prose, so copy-paste runs failed.)*
   → **Rule:** any directory/prereq a command needs (`mkdir -p`, `cd`, unzip, chmod) must be an **actual line in the ```bash block**, never narration. The validator runs blocks verbatim, so prose prereqs = a failure.

3. **One canonical chainsaw rules path, referenced identically.** *(modules 06/07/08/09/11 pointed chainsaw at placeholder AND inconsistent paths — most `-s /opt/chainsaw/sigma --mapping /opt/chainsaw/repo/mappings/sigma-event-logs-all.yml`, capstone used `-s /sigma --mapping /chainsaw/mappings/`; chainsaw fails hard on a missing path.)*
   → **Rule:** bake `/opt/chainsaw/{sigma,repo/mappings}` at build time (script 35 already does this via `git\opt\chainsaw`) **and** rewrite every module to that single path. Zero placeholders; grep the repo for `-s ` / `--mapping` and assert one canonical string.

4. **No runtime fetch on the air-gapped path.** `40-clone-lab.ps1` runs all `get-data.sh` at build time. Redistributable datasets (Digital Corpora, EVTX-ATTACK-SAMPLES) may be mirrored; **link-only** datasets (DFIR-Madness full package, CyberDefenders, MUS) stay as documented pointers, never re-hosted (§6 legal).

5. **Bare tool names must resolve.** Every tool a module invokes by bare name needs an extensionless bash shim on PATH (Git-Bash ignores `.cmd`/`.exe` for bare names). Do **not** depend on libyal Windows binaries (`sccainfo`/libscca ship source-only, no prebuilt Win binary) — use PECmd behind the `prefetch` shim.

---

## 4. Prioritized V3 additions (offline-bundleable, pure-native, permissive)

Filtered from `LAB-ADDITIONS-RESEARCH.md` to only what is **(a) bundle-able offline with a permissive license** and **(b) pure-native (no container, no runtime EULA fetch)**. This **excludes** KAPE (Kroll EULA, no redistribution → concepts-only), NirSoft/Autoruns/NetworkMiner GUIs (no-redistribution / Windows-GUI), and anything needing a live SIEM.

| Pri | Addition | License | New module | Native install approach |
|---|---|---|---|---|
| **1** | **EZ "second triad" — user activity & shell artifacts**: SrumECmd, WxTCmd, JLECmd, LECmd, RBCmd, SBECmd (+ RECmd) | MIT (EZ suite) | NEW **"User activity & shell artifacts"** | Already the same EZ bundle as PECmd/EvtxECmd. Extend `30-windows-tools.ps1` to pull these EZ binaries into `C:\dfir\tools\EZ`; add extensionless shims (`srumecmd`, `wxtcmd`, `jlecmd`, `lecmd`, `rbcmd`, `sbecmd`) in `35`/`36`. Bundle a `data/` set: `SRUDB.dat`, `ActivitiesCache.db`, a jumplist `*.automaticDestinations-ms`, `.lnk`, `$I` recycle files, `UsrClass.dat` shellbags. **Lowest marginal cost — reuses the EZ runner already present.** |
| **2** | **Browser forensics — Hindsight** | Apache-2.0 | NEW **"Browser & web artifacts"** | Pure Python → runs on the lab's `C:\dfir\Python`. Install offline via `pip install --no-index` from a wheel vendored at build time (or `pip install pyhindsight` at build, then air-gap). Shim `hindsight` → `python -m pyhindsight` (CLI). Bundle a Chrome/Edge profile (`History`, `Cookies`, `Web Data`, `Login Data` metadata) in `data/`. |
| **3** | **Filesystem timelining depth — MFTECmd $J/$LogFile (+ libyal mount libs)** | MFTECmd MIT; libvshadow/libbde LGPL-3.0 | **EXTEND module-15** | MFTECmd is already an EZ binary — add a shim and bundle `$MFT`, `$J` (UsnJrnl), `$LogFile` samples. This is the highest-value filesystem add ($J/$LogFile survive anti-forensics; $SI-vs-$FN timestomp detection). Defer libvshadow/libbde **mounting** (needs Linux FUSE / Windows driver — awkward pure-native) to a concepts note unless a Windows CLI proves out. |
| **4** | **Detection-engineering authoring — Sigma write→convert→validate (Zircolite)** | Sigma DRL / sigma-cli Apache / Zircolite MIT | NEW **"Detection engineering"** (builds on module-06) | All Python/standalone. `pip` sigma-cli + pySigma into `C:\dfir\Python`; Zircolite is a standalone Python SQLite engine over EVTX/JSON — vendor the repo. Shims `sigma`, `zircolite`. Reuse module-06's bundled EVTX as the target to author + validate rules against. No SIEM needed. |

**Notes**
- **Plaso/super-timeline** is high-impact but Plaso was a *container* asset in v2 and is heavy to run pure-native on Windows — **defer** to a later phase or a concepts module unless a native Windows Plaso build validates.
- **Velociraptor** (AGPL, offline collector) is bundle-able and native (single exe) but AGPL terms + collector semantics make it a phase-2 "triage" module, not a day-1 add.
- Each new module ships with `data/` fully resident and its commands validated by the same `validate_lab.sh` gate → the module count in the DoD updates from 14 to 14 + additions (e.g. 17/17).

---

## 5. Quality fixes to fold in while touching modules (from LAB-QUALITY-REVIEW.md)

Correct these **as the same modules are edited** for V3 tooling/data:

- **(High) Reconcile native-vs-container wording** across all module bodies, `COURSE.md`, and every `data/README.md`. v2 is self-contradictory ("no Docker" vs `docker run … dfir-aio:v2`). V3 is native-first → state one delivery story: "tools are native on the lab VM in Git-Bash." Remove/relegate container invocations to the optional appendix (§6).
- **(High) Soften the "single narrative threads every module" overclaim.** coreupdater/Case-001 appears in 01–04, 11, 12, 15, 16 but **not 05–10 or 14** (those use public technique captures). State plainly that Part B teaches techniques on standalone public samples the capstone then fuses.
- **(Medium) module-07:** its marquee dump→abnormal-logon chain is **narrated, not demonstrable** on the shipped unrelated captures. Either add a worked, time-correlated dump→logon sample to `data/`, or explicitly flag the chain as illustrative. (This is the one place the headline lesson can't be run on the data — worth fixing since we're bundling data anyway.)
- **(Medium) `COURSE.md` §4 header bug:** Module 15/16 headers are run together — Module 15 has no description and Module 16 carries Module 15's text. Split them.
- **(Medium) Stale "12 → 14 → 15" path:** update to **"12 → 14 → 15 → 16"** everywhere (COURSE/README/ASCII map); 16 exists and is in the table.
- **(Medium) module-02:** soften "an entry is created by merely *browsing* a file in Explorer" — outdated for Win10/11 and contradicts its own Step-4 mechanism note. (Conclusion "existence ≠ execution" stays.)
- **(Low) module-01:** soften "mere existence is proof it executed" with the planted/copied-`.pf` caveat; also its hands-on tool is libscca `prefetch`, but V3 backs `prefetch` with **PECmd** — reconcile the glossary/hands-on wording to the shim.
- **(Low) module-08:** fix the 7045-cited-under-4697 MS-Learn URL. **module-16:** one-line note on the ~1-hr Case-001 timezone offset (`03:27:49Z` vs public `02:27:49`). **module-11:** note desktopimgdownldr initial-access is a technique stand-in, not the real Case-001 vector. **module-04:** instructor note that the Count=3 baseline is partly synthetic.

---

## 6. Risks & open decisions for the user

1. **Keep the optional container path at all?** The native path makes the container redundant and the container is unrunnable on Hyper-V/WSL2/VBS hosts. **Recommendation:** drop `00/10/20` from the primary build; keep the container scripts in-repo but **off the default provisioner**, behind a preflight (`if nested-virt available`), and clearly labeled optional. Decision needed: **remove entirely vs. keep as gated bonus.** (If kept: WSL-MSI + `vhv.enable` caveats from §2 apply.)
2. **Which additions are worth the build-time cost?** §4 ranks EZ-second-triad (near-zero cost, reuses EZ) and Hindsight (small Python) as clear wins; MFTECmd-$J and Sigma-authoring as strong; Plaso/Velociraptor deferred. **Decision:** confirm the day-1 set (recommend Pri 1–2, stretch to 3–4) vs. shipping V3 as tools-only parity first, additions in V3.1.
3. **SANS courseware must NEVER be uploaded/bundled.** FOR500/FOR508 material is referenced only as external course pointers. No slides, PDFs, or lab guides from SANS in the repo or the image. (Hard rule.)
4. **Link-only dataset legality:** DFIR-Madness full package, CyberDefenders, MUS images are free to *use* but **fetch-at-runtime / link**, never re-hosted. Only Digital Corpora and the already-used EVTX/hayabusa samples may be mirrored into `data/`.
5. **Validation harness fidelity:** the gate greps for real-error signatures with benign-error filtering. As new tools land, confirm their benign warnings (e.g. new EZ non-fatal map warnings) are in the filter so the gate neither false-passes nor false-fails. Keep module-04 as a recognized `SKIP` (overview stub), not a FAIL.
6. **First-boot SSH durability:** Windows kills SSH-session child processes on disconnect (`nohup`/`Start-Process` both die) — anything that must outlive provisioning uses `schtasks` (SYSTEM). Confirm sshd is a real auto-start service, verified on a *clean boot*, before capture.

---

### One-line summary
Make provisioning install the **proven native tool set (script 35)**, have the **guest self-validate every module command over SSH**, and **refuse to capture** unless `validate_lab.sh` returns N/N and SSH answers on a clean boot — then layer in the low-cost, permissively-licensed, pure-native additions (EZ second-triad, Hindsight, MFTECmd-$J, Sigma authoring) and fold in the course-wrapper honesty fixes.

## Related
[[enrich-validation-ca7807bbfb91]] [[enrich-validation-a2a32afc7fe4]] [[enrich-validation-0275f23fa874]] [[enrich-validation-73bfc8a8fc34]] [[enrich-validation-1553a9a0e127]] [[enrich-validation-36c8b388448a]] [[enrich-validation-124f41bdb270]] [[enrich-validation-61796ad96b52]]
