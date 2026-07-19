---
title: DFIR Training Lab — Additions Research (Tools, Modules, Datasets)
project: rem
kb: dfir_training
---

# DFIR Training Lab — Additions Research (Tools, Modules, Datasets)

**Scope:** What a *comprehensive* Windows DFIR training lab should add beyond what
`zepedara/dfir-training-lab` already covers. Research-only; nothing in the lab/VM/container was modified.
**Date:** 2026-06-29 · **Author:** research agent on `rick`
**Already covered (baseline):** Prefetch/PECmd, ShimCache/AppCompatCacheParser, Amcache, AppCompatProcessor,
EvtxECmd, Sigma+Chainsaw+Hayabusa, credential theft, lateral movement, PowerShell, Sysmon/WEF; plus (per
project memory, in-flight) Volatility3, Sleuth Kit+MFTECmd, RegRipper, EZ tools, capa/FLOSS/YARA/oletools,
Didier Stevens suite, Plaso/log2timeline (container v3). Modules 12/14/15/16 staged.

---

## TL;DR — Ranked top-10 additions

| # | Addition | Type | Maps to | Bundle? | Effort | Impact |
|---|----------|------|---------|---------|--------|--------|
| 1 | **KAPE** targeted triage collection | Tool+module | NEW "Triage & targeted collection" | **No — runtime fetch only (EULA)** | M | **Very High** |
| 2 | **Browser forensics** (Hindsight) | Tool+module | NEW "Browser & web artifacts" | **Yes (Apache-2.0)** | L–M | **Very High** |
| 3 | **User-activity "2nd triad"**: WxTCmd, SrumECmd, JLECmd, LECmd, RBCmd, SBECmd | Tools+module | NEW "User activity & shell artifacts" | **Yes (EZ suite, MIT)** | **L** | **High** |
| 4 | **Super-timeline** teaching module (Plaso → Timeline Explorer) | Module | NEW (uses tool already in container) | Yes (Apache-2.0) | M | **High** |
| 5 | **Velociraptor** (offline collector + VQL hunting) | Tool+module | NEW / fold into triage | **Yes (AGPL-3.0)** | M | **High** |
| 6 | **Filesystem timelining + VSS + BitLocker**: $MFT/$J/$LogFile, libvshadow, libbde | Tools+module | EXTEND mod-15 | **Yes (LGPL/GPL)** | M | **High** |
| 7 | **Memory expansion**: MemProcFS + bulk_extractor | Tools | EXTEND mod-12 | **Yes (GPL/AGPL+Elastic; open)** | M | Med–High |
| 8 | **Network/PCAP** module: tshark + Zeek + NetworkMiner(free) | Tools+module | NEW "Network forensics" | tshark/Zeek **yes**; NetworkMiner runtime | M | **High** |
| 9 | **Detection-engineering authoring**: Sigma write→convert→validate (+ATT&CK Navigator, Zircolite) | Module | NEW (builds on mod-06) | **Yes** | M | Med–High |
| 10 | **Dataset expansion / capstone**: Szechuan Sauce, Digital Corpora (Lone Wolf/M57), CyberDefenders | Datasets+module | NEW capstone | Mostly **yes / link-at-runtime** | L–M | **High** |

> The single biggest gap is **triage collection (KAPE/Velociraptor)** and **the second half of the
> user-artifact picture (browser + shell/activity artifacts + super-timeline)**. Those four turn the lab
> from "evidence-of-execution + log hunting" into a full FOR500/FOR508-shaped curriculum.

---

# A. TOOLS

### 1. KAPE — Kroll Artifact Parser and Extractor  (top gap)
- **What:** The de-facto DFIR triage tool. `Targets` collect forensic artifacts from a live/mounted system
  in minutes; `Modules` run parsers (many wrap EZ tools) over the collection. Taught in SANS FOR500/FOR508.
- **Why it adds value:** Every working Windows examiner uses KAPE for first-response collection. Teaches
  *what to collect and why* (Target/Compound-target design) — a skill the lab currently never touches.
- **License / bundling:** **NOT redistributable.** Kroll EULA forbids copy/redistribute/derivative works
  without written consent; requires accepting EULA + email to download; needs enterprise license for paid
  engagements. **-> Fetch at runtime** (user downloads from Kroll), or teach the *concepts + KAPE Targets/
  Modules definitions* (the .tkape/.mkape files are community-licensed on GitHub `EricZimmerman/KapeFiles`,
  MIT) without shipping the binary. KAPE is also Windows-only (.NET).
- **Module:** NEW "Triage & targeted collection." **Effort M / Impact Very High.**

### 2. Hindsight — browser forensics (Chromium + Firefox)
- **What:** Ryan Benson's open-source parser for Chrome/Edge/Brave/Opera/Vivaldi + Firefox: history,
  downloads, cookies, Local Storage, IndexedDB, autofill, login-data metadata, cache, sessions; normalizes
  WebKit timestamps to UTC; outputs CSV/JSONL/XLSX. **Actively maintained** (v2026.04, v2026.01 releases).
- **Why:** Browser activity is a top-tier source of user-intent evidence and is *completely absent* from the
  lab. FOR500 has expanded browser/Chromium-Electron coverage heavily — this is core 2025 curriculum.
- **License:** **Apache-2.0 — freely bundleable**, runs in the Linux container (Python).
- **Optional companions (runtime, Windows GUI):** NirSoft BrowsingHistoryView/ChromeCacheView (freeware,
  *no-redistribution* terms -> link at runtime only).
- **Module:** NEW "Browser & web artifacts." **Effort L–M / Impact Very High.**

### 3. The "second triad" — EZ user-activity & shell tools
All are part of Eric Zimmerman's suite (MIT-style, **bundleable**; confirmed present in EZ download set):
- **SrumECmd** — SRUDB.dat (SRUM): per-app network bytes, process/app usage, energy — *answers "how much
  data did this process send?"* (exfil sizing). **Yes, it IS an EZ tool.**
- **WxTCmd** — Windows Timeline / ActivitiesCache.db (user activity, app focus).
- **JLECmd** — Jump Lists (file/app access, even after deletion).
- **LECmd** — LNK shortcut parsing (opened files, source volumes, MACs).
- **RBCmd** — Recycle Bin ($I / INFO2) deleted-file metadata.
- **SBECmd** — ShellBags (folder browsing, incl. deleted/removable paths).
- **Why:** These are the everyday FOR500 artifacts of *user activity* — the lab teaches execution + logs but
  not "what did the human do." Tools are tiny and already in the EZ bundle -> very low marginal cost.
- **Module:** NEW "User activity & shell artifacts." **Effort L / Impact High.**

### 4. Plaso / log2timeline — super-timeline (module, not new tool)
- **What:** `log2timeline` ingests an image/triage set into a .plaso store; `psort` filters/exports a
  CSV/JSON super-timeline; review in Timeline Explorer. Parses hundreds of Windows artifact types.
- **Why:** Super-timelining is the FOR508 capstone skill that *unifies every other artifact* on one
  timeline. Plaso is **already in container v3** but has no teaching module — pure curriculum gap.
- **License:** **Apache-2.0, bundleable** (already shipped). **Effort M / Impact High.**

### 5. Velociraptor — endpoint triage + VQL hunting
- **What:** Open-source IR platform; its **Offline Collector** builds a standalone exe that collects a
  chosen artifact set into one encrypted archive (no server). VQL lets you hunt at scale.
- **Why:** The modern open-source alternative/complement to KAPE — and unlike KAPE it is freely
  redistributable. Teaches scalable collection + query-based hunting (great pairing with module 4 scaling).
- **License:** **AGPL-3.0 — bundleable** (note AGPL terms). Cross-platform.
- **Module:** NEW or fold into "Triage & collection." **Effort M / Impact High.**

### 6. Filesystem timelining + encrypted/shadowed volumes (extend mod-15)
- **MFTECmd** (EZ, bundled) — parse **$MFT, $J (UsnJrnl), $LogFile, $Boot, $SDS**. $J + $LogFile give
  rename/create/delete history that survives anti-forensics. *This is the highest-value filesystem add.*
- **libvshadow** (`vshadowinfo`/`vshadowmount`) — mount **Volume Shadow Copies** from an image on Linux to
  recover earlier file versions. **LGPL, bundleable.**
- **libbde** (`bdemount`) — mount **BitLocker** volumes (with key/recovery password) for analysis. **LGPL.**
- (libfvde/libluksde/libvsgpt round out the libyal set.)
- **Why:** VSS and BitLocker are routine real-world blockers; $J/$LogFile timelining is a signature
  FOR508 technique. None are in the lab today.
- **Module:** EXTEND mod-15 (Filesystem). **Effort M / Impact High.**

### 7. Memory expansion (extend mod-12 Volatility3)
- **MemProcFS** (Ulf Frisk) — mounts a memory image as a **virtual filesystem**; fast, interactive,
  complements Volatility3. Core is open (GPL/AGPL); advanced YARA "forensic mode" gated behind an
  **Elastic-License-2.0** acceptance flag. **Bundleable** (mind the Elastic-2.0 feature flag).
  Pair with **MemProcFS-Analyzer** (LETHAL-FORENSICS) for automated reporting.
- **bulk_extractor** (v2.1+, simson) — byte-level carving of emails, URLs, CCNs, JPEGs, **network packets
  from RAM**, base64/compressed blobs — without parsing the filesystem. Great triage/"find PII & artifacts
  fast." **Open-source, bundleable.**
- **Why:** Gives a second memory methodology + non-FS carving the lab lacks. **Effort M / Impact Med–High.**

### 8. Network / PCAP analysis (NEW module)
- **tshark / Wireshark** (GPL, bundleable; CLI tshark for the container) — packet-level analysis.
- **Zeek** (BSD, bundleable) — turns PCAP into rich connection/protocol logs (conn, dns, http, ssl, files).
- **NetworkMiner free** (open-source core; Pro features paid) — artifact/file/credential extraction from
  PCAP; Windows .NET GUI -> **link at runtime**, or use the open core.
- **Why:** Intrusions cross the wire (C2, exfil, lateral movement) and the lab has zero network coverage.
  Pairs perfectly with the Szechuan Sauce PCAP (below). **Effort M / Impact High.**

### 9. Detection-engineering authoring (NEW module; builds on mod-06)
- **Sigma** authoring with **sigma-cli / pySigma** — write a rule once, convert to Splunk SPL / Sentinel KQL
  / Elastic DSL. SigmaHQ ships 3,000+ ATT&CK-mapped community rules to study.
- **Zircolite** — fast, standalone SQLite-based Sigma engine over EVTX/JSON (lighter than a SIEM; ideal for
  a container lab). **MITRE ATT&CK Navigator** for coverage mapping. Optionally **Atomic Red Team** to
  *generate* technique telemetry to write detections against.
- **Why:** Module 06 *consumes* Sigma; this teaches students to *author and validate* detections — the
  detection-engineering half of modern blue-team work. All **open-source/bundleable.**
- **Effort M / Impact Med–High.**

### 10. Persistence / autostart (enhance mod-16 Registry, note the live/offline split)
- **Offline (fits the container):** RegRipper + **RECmd** (EZ) with autostart/Run-key/Services/Tasks
  plugins; parse **Scheduled Tasks XML** (`C:\Windows\System32\Tasks`) and **WMI persistence**
  (`OBJECTS.DATA`, e.g. with `PyWMIPersistenceFinder`/`python-cim`).
- **Live-only note:** Sysinternals **Autoruns/autorunsc** is a *live-Windows* tool (reads the running
  registry) and a Windows EXE — useful on the lab VM but **not** in the offline Linux container, and the
  Sysinternals license restricts commercial redistribution/rebranding (**fetch at runtime / EulaAccepted
  reg key**). Recommend teaching offline-registry persistence with EZ/RegRipper, and demoing autorunsc
  live on the VM. **Effort L–M / Impact Medium.**

### Honorable-mention tools (low effort, nice-to-have)
- **DeepBlueCLI** (PowerShell) — quick EVTX triage heuristics; good "first look" teaching aid (MIT).
- **Chainsaw** already does $MFT/shimcache/SRUM hunts — surface those modes in the relevant modules.
- **Arsenal Image Mounter / ewfmount (libewf)** — mount E01/raw images read-only for the libvshadow/libbde
  and KAPE-module exercises (libewf bundleable; AIM has a free edition, Windows).
- **iisGeoLocate / SumECmd (EZ)** — IIS log geo + User Access Logging (server-side intrusions).

---

# B. MODULES / TOPICS / DATASETS

### New modules to add (summary)
1. **Triage & targeted collection** — KAPE (concepts + community Targets/Modules) and/or Velociraptor
   Offline Collector. *Front-loads the whole "how evidence is collected" story the lab currently skips.*
2. **Browser & web artifacts** — Hindsight over a Chrome/Edge profile; Chromium-Electron app data.
3. **User activity & shell artifacts** — SRUM/Timeline/JumpLists/LNK/RecycleBin/ShellBags.
4. **Super-timeline analysis** — Plaso -> psort -> Timeline Explorer; pivoting and reduction.
5. **Filesystem deep-dive (extend)** — $MFT/$J/$LogFile timelining, VSS, BitLocker.
6. **Network forensics** — tshark/Zeek/NetworkMiner over a real intrusion PCAP.
7. **Detection engineering** — author & validate Sigma; ATT&CK Navigator coverage.
8. **Capstone (multi-evidence)** — disk + memory + PCAP + logs, correlate to one timeline & narrative.

### Topic gaps worth a lesson (even if not a full module)
- **USB device forensics depth** (USBSTOR/SetupAPI/EventLog 20001, first/last/removal times, drive letters).
- **Email/PST** — `libpff` (`pffexport`) to parse Outlook PST/OST (libyal, bundleable).
- **Windows 11 specifics** — Notifications DB (`wpndatabase.db`), and **Windows Recall** (`ukg.db` +
  screenshots) emerging as a 2025-2026 artifact goldmine — flag as forward-looking content.
- **Anti-forensics & timestomping** — detect via $STANDARD_INFORMATION vs $FILE_NAME MACB divergence
  (MFTECmd) and $LogFile/$J corroboration.
- **MITRE ATT&CK mapping discipline** — thread ATT&CK technique IDs through every module's "what to find."

### Datasets to add (all free; check redistribution stance below)
| Dataset | Contents | Why | Redistribution |
|---|---|---|---|
| **Stolen Szechuan Sauce** (DFIR Madness Case 001) | DC + workstation **disk images, memory, PCAP**, documented intrusion w/ answers | Already the source of mod-01–04 data — reuse the *full* package for a true multi-evidence capstone (disk+mem+net) | Free, author-published; **link-at-runtime** (large) |
| **CyberDefenders** Blue-team labs (Szechuan, HawkEye, etc.) | Curated DFIR challenges w/ guided questions | Ready-made graded exercises; HawkEye = malware/PCAP intrusion | **Link-at-runtime** (their ToS; don't rebundle) |
| **Digital Corpora** (Lone Wolf 2018, M57-Patents, M57-Jean, Nitroba) | Disk/mem/PCAP scenarios | Explicitly **"freely available, may be used without prior authorization"** -> safe to script-fetch or mirror | **Free, redistributable** (AWS Open Data) |
| **EVTX-ATTACK-SAMPLES / hayabusa-sample-evtx** | (already used) | keep | Free |
| **Magnet User Summit (MUS) / Magnet Weekly CTF** images | Annual practice images | Fresh scenarios; good for rotating capstones | Per-event terms; **link-at-runtime** |
| **AboutDFIR "Test Images & CTFs"** index | curated pointers | Use as the canonical "where to get more data" list | Index/links |

> **Dataset legal rule of thumb:** Digital Corpora = freely redistributable (mirror OK). DFIR Madness /
> CyberDefenders / MUS = free to *use* but **fetch at runtime / link**, don't re-host, to respect authors'
> terms. Keep the lab's existing `get-data.sh` per-module pattern.

---

# C. Legal / bundling cheat-sheet

| Tool | License | Bundle in container? |
|---|---|---|
| Hindsight | Apache-2.0 | **Yes** |
| EZ tools (PECmd, MFTECmd, SrumECmd, WxTCmd, JLECmd, LECmd, RBCmd, SBECmd, RECmd, Timeline Explorer…) | MIT-style | **Yes** (Windows .NET; run via the EZ build / dotnet) |
| Plaso, Zeek, tshark/Wireshark, bulk_extractor | Apache/BSD/GPL | **Yes** |
| Velociraptor | AGPL-3.0 | **Yes** (note AGPL) |
| libvshadow / libbde / libpff / libewf (libyal) | LGPL-3.0 | **Yes** |
| MemProcFS | GPL/AGPL core; **Elastic-2.0** for forensic-YARA mode | **Yes** (gate the Elastic-2.0 feature) |
| Zircolite, sigma-cli/pySigma, Sigma rules, KapeFiles (.tkape/.mkape) | MIT/Apache/DRL | **Yes** |
| **KAPE binary** | Kroll EULA — no redistribution/derivatives | **No -> runtime fetch / teach concepts only** |
| **Sysinternals Autoruns/autorunsc** | MS Sysinternals EULA — no commercial redistribution/rebrand | **No -> runtime fetch; live-VM only (Windows)** |
| **NirSoft** browser tools | Freeware, no-redistribution | **No -> runtime fetch (Windows GUI)** |
| NetworkMiner (free) | Open core; Pro paid | Open core yes; **GUI link-at-runtime** |

---

# Sources
- SANS FOR500 Windows Forensic Analysis (course + "What's New" updates): https://www.sans.org/cyber-security-courses/windows-forensic-analysis · https://www.sans.org/blog/whats-new-in-for500-windows-forensic-analysis
- Eric Zimmerman's Tools (full list incl. SrumECmd/WxTCmd/JLECmd/LECmd/RBCmd/SBECmd): https://ericzimmerman.github.io/ · https://www.sans.org/tools/ez-tools
- KAPE EULA (no redistribution): https://www.kroll.com/en/kape-license-agreement · KAPE overview: https://www.kroll.com/en/services/cyber/incident-response-recovery/kroll-artifact-parser-and-extractor-kape · AboutDFIR KAPE: https://aboutdfir.com/toolsandartifacts/windows/kape/ · KapeFiles repo: https://github.com/EricZimmerman/KapeFiles
- Hindsight (Apache-2.0, 2026 releases): https://github.com/RyanDFIR/hindsight · https://dfir.blog/announcing-hindsight-free-chrome-forensics-tool/
- Velociraptor (AGPL, Offline Collector): https://github.com/Velocidex/velociraptor · https://www.rapid7.com/products/velociraptor/
- Plaso / log2timeline: https://github.com/log2timeline/plaso
- libyal (libvshadow/libbde/libpff/libewf): https://github.com/libyal/libyal/wiki/Overview · https://github.com/libyal/libvshadow · https://github.com/libyal/libbde/wiki/Mounting
- MemProcFS (Ulf Frisk; Elastic-2.0 forensic mode): https://github.com/ufrisk/MemProcFS · Analyzer: https://github.com/LETHAL-FORENSICS/MemProcFS-Analyzer
- bulk_extractor v2.1: https://github.com/simsong/bulk_extractor
- NetworkMiner: https://www.netresec.com/?page=NetworkMiner · Zeek (BSD): https://zeek.org
- Sigma / SigmaHQ (3,000+ ATT&CK-mapped rules), sigma-cli: https://github.com/SigmaHQ/sigma · https://sigmahq.io/docs/basics/rules.html
- Sysinternals license terms: https://learn.microsoft.com/en-us/sysinternals/license-terms · Autoruns: https://learn.microsoft.com/en-us/sysinternals/downloads/autoruns
- Datasets: DFIR Madness "Stolen Szechuan Sauce": https://dfirmadness.com/the-stolen-szechuan-sauce/ · CyberDefenders: https://cyberdefenders.org/blueteam-ctf-challenges/szechuan-sauce/ · Digital Corpora (freely usable): https://digitalcorpora.org/ · AboutDFIR test images: https://aboutdfir.com/ · dfir.training images: https://www.dfir.training/downloads/test-images

## Related
[[rem/dfir_training_knowledge_db/INDEX]] [[LAB-QUALITY-REVIEW]] [[enrich-tooling-dc82515d0e88]] [[enrich-tooling-15e1ff5e154c]] [[DFIR_VM_v2_research_2026-07-01]] [[enrich-tooling-66b59686055f]] [[enrich-tooling-d97a0817e798]] [[enrich-tooling-3e5241dfc36e]]
