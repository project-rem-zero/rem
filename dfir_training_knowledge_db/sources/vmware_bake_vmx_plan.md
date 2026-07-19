---
title: 'DFIR VM v2 — VMware-Tools bake + stability (.vmx) plan (Packer: dfir-lab-vm/packer/dfir-win.pkr.hcl)'
project: rem
kb: dfir_training
---

# DFIR VM v2 — VMware-Tools bake + stability (.vmx) plan (Packer: dfir-lab-vm/packer/dfir-win.pkr.hcl)

## Current build (v1)
guest_os_type=windows9-64 (Win10 retail), firmware="bios", disk_adapter_type="lsisas1068", autounattend.xml via cd_files, powershell provisioners + windows-restart. Expects a retail Win10 x64 ISO.

## Root causes of the user's two pain points
- **BSOD (blue screens):** #1 cause is HOST Hyper-V/VBS/Memory-Integrity seizing VT-x → VMware drops to ULM. Secondary: virtual NVMe disk. (Research Q3.)
- **VMware Tools "never persists":** a half-finished install — Tools drivers need a reboot; if the post-install reboot is skipped, it re-prompts every boot. (Research Q4.) v1 Packer must install Tools then reboot in-build.

## v2 Packer changes
### 1. Base → Win11 Enterprise LTSC 2024 (once user supplies the ISO)
```hcl
iso_url = var.iso_url            # LTSC 2024 eval (user provides / DFIR_ISO_URL)
guest_os_type = "windows11-64"
```
Update `http/autounattend.xml` for Win11 LTSC (edition index, product-key-less eval). Win11 needs UEFI+SecureBoot+TPM.

### 2. Firmware + TPM (Win11 requirement)
```hcl
vmx_data = {
  "firmware"                 = "efi"
  "uefi.secureBoot.enabled"  = "TRUE"
  "managedvm.autoAddVTPM"    = "software"   # requires VM encryption for vTPM
  "mem.hotadd"               = "FALSE"      # hot-add off (Win11 client + VBS issues)
  "vcpu.hotadd"              = "FALSE"
  # optional if any residual instability: "ulm.disableMitigations" = "TRUE"
}
```

### 3. Disk controller
Keep `lsisas1068` (most compatible) or switch to `pvscsi` (fastest). **Do NOT use virtual NVMe** (stornvme BSODs). Current lsisas1068 is fine.

### 4. BAKE VMware Tools (the persistence fix)
In the `source "vmware-iso"` block:
```hcl
tools_upload_flavor = "windows"   # Packer uploads the Tools ISO to C:\Windows\Temp\ (or mounts it)
```
Add a provisioner AFTER the base setup, BEFORE final sysprep/shutdown:
```hcl
provisioner "powershell" {   # silent install VMware Tools
  inline = [
    "$iso = 'D:\\setup64.exe'; if (!(Test-Path $iso)) { $iso = 'C:\\Windows\\Temp\\setup64.exe' }",
    "Start-Process -FilePath $iso -ArgumentList '/S /v\"/qn REBOOT=R ADDLOCAL=ALL\"' -Wait"
  ]
}
provisioner "windows-restart" { }   # <-- THE reboot that makes Tools persist (v1 was missing/mis-ordered this)
provisioner "powershell" {          # verify
  inline = ["sc query VMTools | findstr RUNNING", "sc query VGAuthService | findstr RUNNING"]
}
```
(DFIR trim optional: add `REMOVE=Hgfs,FileIntrospection,NetworkIntrospection,SaltMinion`.)

### 5. Sizing
`cpus` even, <= host physical cores; `memory` 8-16GB, no host overcommit. (vars already exist.)

## Host-side checklist (NOT Packer — the user runs on his VMware host; the real BSOD fix)
1. Elevated: `bcdedit /set hypervisorlaunchtype off` -> reboot.
2. Windows Security -> Core Isolation -> Memory Integrity OFF.
3. Uncheck Windows Features: Hyper-V, Windows Hypervisor Platform, Virtual Machine Platform, WSL, Sandbox.
4. Verify: after starting the VM, `vmware.log` shows `Monitor Mode: CPL0` (good) not `ULM` (bad).
5. Keep VMware Workstation + Tools on matching builds.

## Deliverables staged
This plan + the exact .pkr.hcl edits. Do NOT rebuild until the user supplies the LTSC ISO + approves. Audit `dfir-lab-vm/scripts/` for any existing (broken) Tools install to remove/replace.

## Related
[[DFIR_VM_v2_research_2026-07-01]] [[benign_malware_rebuild_plan]] [[V3-BUILD-AND-PROVE-PLAN]] [[dfir_aio_v2_container_plan]] [[VALIDATION_LOG]] [[enrich-tooling-9668f807e716]] [[rem/dfir_training_knowledge_db/INDEX]] [[enrich-tooling-15e1ff5e154c]]
