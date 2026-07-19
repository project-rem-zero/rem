---
title: DFIR Training VM v2 — Research Report (2026-07-01)
project: rem
kb: dfir_training
---

# DFIR Training VM v2 — Research Report (2026-07-01)

Target: lean, stable DFIR lab VM for VMware Workstation Pro 17.x on the RTX 3090 Windows host; a malware-free copy must run on a locked-down WORK machine.

## Q1 — Debloated Windows base → #1 Windows 11 Enterprise LTSC 2024 (build 26100)
- WHY: minimal by MS design (no Store/Copilot/consumer apps), and FROZEN (5-yr security-only servicing; 10-yr for IoT LTSC) so the image won't shift mid-investigation. Microsoft-signed + patched (unlike Tiny11 Core which strips WinSxS/WU/Defender).
- Get it (free 90-day eval, sign-in required): https://www.microsoft.com/en-us/evalcenter/evaluate-windows-11-enterprise (Enterprise 25H2 + LTSC 2024, x64). IoT LTSC (10-yr): https://www.microsoft.com/en-us/evalcenter/download-windows-11-iot-enterprise-ltsc-eval
- Eval = 90 days; `slmgr /rearm` ~3x (~270d). At expiry WLMS forces hourly shutdown (not bricked). LTSC/Enterprise long-term/work use needs a real VL/IoT license.
- tiny11builder SCRIPT (run against your OWN official ISO, lab only): https://github.com/ntdevlabs/tiny11builder ; WinUtil MicroWin: https://github.com/christitustech/winutil
- AVOID prebuilt Tiny11/Core ISOs for work (no chain of trust; Core unserviceable/no Defender). Verify any ISO with Get-FileHash.

## Q2 — Disk-image file recovery/carving → #1 PhotoRec (CGSecurity)
- WHY: free/open, portable native Win exe, scriptable (/cmd), reads E01/EWF + split images DIRECTLY (no mount), 300+ file types. Autopsy is best #2 teaching GUI and wraps PhotoRec ("PhotoRec Carver" ingest) — show both.
- PhotoRec/TestDisk 7.2: https://www.cgsecurity.org/wiki/TestDisk_Download (testdisk-7.2.win64.zip → photorec_win.exe, qphotorec_win.exe)
- Autopsy 4.23.1 .msi: https://www.autopsy.com/download/  | Imager: FTK Imager 4.7.x (free) https://www.exterro.com/ftk-downloads (pin 4.7.x; 8.2 Pro is paid)
- Mount E01 as raw if needed: Arsenal Image Mounter Free / Linux ewfmount.
- Workflow: FTK Imager → Create Disk Image → Physical → USB → E01 (+verify) → usb.E01. Carve: `photorec_win.exe /log /d D:\carve_out\ /cmd C:\evidence\usb.E01 partition_none,options,mode_ext2,fileopt,everything,enable,search`. Autopsy: Add Data Source → Disk Image → enable PhotoRec Carver + Process Unallocated → $CarvedFiles.

## Q3 — VMware BSOD/stability → host Hyper-V/VBS is #1 cause; virtual NVMe is #1 storage trigger
- FIX host (elevated + reboot): `bcdedit /set hypervisorlaunchtype off`; Core Isolation→Memory Integrity OFF; uncheck Hyper-V / Windows Hypervisor Platform / VM Platform / Sandbox / WSL; disable Device/Credential Guard. Verify vmware.log shows `Monitor Mode: CPL0` (good) not `ULM` (bad). Broadcom KB: bug check 0x5D under Host VBS.
- Disk: use PVSCSI or SATA, NOT virtual NVMe (stornvme.sys/WHEA/CLOCK_WATCHDOG BSOD).
- vCPU ≤ physical cores, even count, single socket; CPU/mem hot-add OFF; no RAM overcommit; 3D accel off if vm3dmp/DXGKRNL BSOD; Tools matched to build.
- Recommended .vmx:
```
firmware="efi"; uefi.secureBoot.enabled="TRUE"; managedvm.autoAddVTPM="software"
numvcpus="4"; cpuid.coresPerSocket="4"
memsize="16384"; mem.hotadd="FALSE"; vcpu.hotadd="FALSE"
ulm.disableMitigations="TRUE"; vhv.enable="FALSE"; vpmc.enable="FALSE"
scsi0.virtualDev="pvscsi"; scsi0:0.fileName="win11.vmdk"
mks.enable3d="FALSE"; virtualHW.version="20"
```

## Q4 — Bake in VMware Tools → root cause = half-completed install (pending reboot never done)
- #1 method (golden image): standalone Tools 13.1.0 (https://packages.vmware.com/tools/releases/13.1.0/windows/x64/). Silent: `setup64.exe /S /v"/qn REBOOT=R ADDLOCAL=ALL /l*v %TEMP%\vmmsi.log"` → THEN MANUALLY REBOOT ONCE (omitting this = the re-prompt-every-boot loop) → verify → shut down → snapshot/template. For cloning: build in audit mode + `sysprep /generalize /oobe /shutdown` (Tools survives sysprep).
- DFIR trim: add `REMOVE=Hgfs,FileIntrospection,NetworkIntrospection,SaltMinion`.
- Offline driver inject (if PVSCSI/VMXNET3 needed at Setup): DISM /Add-Driver /Recurse on install.wim + boot.wim (drivers only — still run the installer for daemons).
- Verify: `sc query VMTools` RUNNING; `sc query VGAuthService` RUNNING; VMwareToolboxCmd.exe -v. If gone after reboot → check %TEMP%\vmmsi.log + Windows\INF\setupapi.dev.log (pending-reboot / Secure Boot / signing).

## Q5 — Benign synthetic malware for labs (work-safe)
- 3 techniques: (1) test strings AV must flag — EICAR (68-byte, save eicar.com), GTUBE (spam); (2) benign binaries/scripts w/ inert suspicious IOCs (fake C2, Run keys, packing); (3) BEST: real-but-harmless artifacts — run a RENAMED benign exe (calc.exe→svch0st.exe) → generates byte-valid Prefetch/Amcache/ShimCache/Run-key that PECmd/AmcacheParser/AppCompatCacheParser/Autopsy parse identically to real evidence, zero harm.
- Map: AV-flag→EICAR; persistence→Atomic Red Team T1547.001 (Run key→calc) / T1053.005 (schtasks→calc); macro→AutoOpen()+Shell "calc.exe" (olevba); PDF→make-pdf /JS /OpenAction (pdfid); packing→upx -9 a COPY of notepad.exe; imports/C2/mutex→inert PE stub w/ fake strings (loopback/RFC5737 so nothing beacons); execution evidence→renamed calc.exe (PECmd/AmcacheParser).
- Reusable safe datasets (for disk/mem exercises you can't stage): DFIR Madness "Stolen Szechuan Sauce" (E01+mem+pcap), Ali Hadi/ashemery.com challenges, CyberDefenders, BTLO. APTSimulator (Nextron) stages APT-victim artifacts benignly. AVOID theZoo (live malware).

## Q6 — Modern AppCompatProcessor alternative → PENDING (agent finished before addendum; resuming)

## v2 build recipe (cross-cutting)
LTSC 2024 base → stable .vmx (Hyper-V/VBS off, PVSCSI) → silent-bake VMware Tools + reboot + verify → install PhotoRec + Autopsy + FTK Imager 4.7 + EZ Tools + oletools + UPX → snapshot. All lab "malware" = benign synthetic artifacts. Work copy on licensed Enterprise/LTSC (never Tiny11).

## Related
[[vmware_bake_vmx_plan]] [[rem/dfir_training_knowledge_db/INDEX]] [[LAB-ADDITIONS-RESEARCH]] [[benign_malware_rebuild_plan]] [[LAB-QUALITY-REVIEW]] [[enrich-tooling-66b59686055f]] [[enrich-tooling-9668f807e716]] [[enrich-tooling-15e1ff5e154c]]
