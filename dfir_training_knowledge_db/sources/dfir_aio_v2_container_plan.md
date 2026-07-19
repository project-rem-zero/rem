---
title: dfir-aio v2 container — fix plan (dfir-drop Dockerfile)
project: rem
kb: dfir_training
---

# dfir-aio v2 container — fix plan (dfir-drop Dockerfile)

Base confirmed: Debian 12 (bookworm), apt-get available. EZ tools at /opt/tools/bin (EvtxECmd, chainsaw, AppCompatCacheParser, AmcacheParser, PECmd/prefetch), hayabusa, sigma at /opt/chainsaw/sigma.

## Add (fixes validated lab bugs + nicer UX)
```dockerfile
RUN apt-get update && apt-get install -y --no-install-recommends \
      bsdmainutils \      # provides `column` (modules 1,2 display steps) -- CONFIRMED MISSING
      csvkit \            # csvcut/csvlook/csvsort for clean CSV viewing (optional but nice)
      miller \            # `mlr` header-aware CSV (optional)
      python3 python3-pip \  # general scripting; also needed if reviving AppCompatProcessor
    && rm -rf /var/lib/apt/lists/*
```

## AppCompatProcessor (module 4 Part 2) — pick one for v2
- Option A (revive): install Python2 + libregf/pyregf + a working py2 hashlib.md5 so ACP `load` ingests entries. Heavy/legacy; Python2 EOL. NOT recommended.
- **Option B (recommended): DROP ACP as the primary at-scale tool; keep it only as a "legacy, here is how it looked" mention, and make Part 3 (EZ AppCompatCacheParser/AmcacheParser + Velociraptor) the real workflow** — already added to module-04 README. Add Velociraptor binary to the container/VM for the fleet demo.

## Verify after rebuild
- `docker run --rm dfir-aio:v2 sh -c "command -v column csvlook mlr python3"` all resolve.
- Re-run module 1/2 display steps (`column -s, -t`) -> aligned tables (matches README expected).

## Note
This is the CONTAINER (dfir-drop repo / ghcr.io/zepedara). Do NOT rebuild tonight without user OK (it is a multi-part published image). Plan staged; apply on user go.

## Related
[[VALIDATION_LOG]] [[vmware_bake_vmx_plan]] [[benign_malware_rebuild_plan]] [[DFIR_VM_v2_research_2026-07-01]] [[enrich-validation-d48fc56892ce]] [[V3-BUILD-AND-PROVE-PLAN]] [[LAB-ADDITIONS-RESEARCH]] [[enrich-tooling-afb4f5c1b3fb]]
