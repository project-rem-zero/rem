---
title: 04 — Free assets, community tools, test level (verified 2026-07-08)
project: rem
kb: game_dev
---

# 04 — Free assets, community tools, test level (verified 2026-07-08)
CLAIM-FOREVER CORE (all free, Epic/UE-only unless noted): Downtown West Modular (350+ urban, non-Nanite = light + navmesh-friendly => OUR TEST LEVEL base), Factory Environment Collection (850+ industrial = core aesthetic), City Sample Buildings/Vehicles(13 drivable!)/Crowds (zombie base bodies), Rural Australia, City Park LITE (full pack = 25-35fps + 2.5h shader compile; LITE holds 60+), Project Nature ~20 packs (550+ plants), Vehicle Variety 1+2, FPS Weapon Bundle (Deadghost, Fab Standard), Animation Starter Pack (62 rifle anims UE4-skel retargets clean), Lyra, Electric Dreams (parts-bin + PCG graphs only), Open World Demo Collection. Megascans: ~1500-17k legacy items still free (post-2024 paywall); fab.com/limited-time-free rotates biweekly Tue - claim or gone.
ZOMBIES: no free realistic pack on Fab. Pipeline: Ailive free UE5-Manny zombie anims + UEFN Manny zombie sample + Mixamo zombie set (free commercial, no root bone - UNAmedia retarget plugin ~$40 fixes) + Rokoko 12 free clips; City Sample Crowds bodies dirtied. MoCap Online Zombie Starter $4.99 worth it.
TOOLS: Cog (MIT, Apr 2026, ImGui debug+replicated cheats incl dedicated-server) ADOPT; built-in Gameplay Debugger (apostrophe; BT/EQS/Perception/NavMesh live, works on dedicated server) + Visual Logger + ChaosVD + Insights; FlowGraph (MIT, missions/events) ADOPT LATER; DlgSystem (dialogue) if traders talk; SPUD = single-player persistence only (NOT our server model); Mountea GPL = skip; inventory refs: alessandrobelli/InventoryPluginUE5 + Synock/UE5Inventory (MIT grid+replication references; we keep our C++).
TEST LEVEL VERDICT: Downtown West + 2-3 greybox multi-floor buildings (enterable interiors assembled from its modules; NavLinkProxy stairs; tight NavMeshBoundsVolumes per area; foliage no-collision). Backup: City Park LITE (open-field horde axis). City Sample = REJECT (100GB, 64GB-RAM min, interiors are shader fakes). AI density reality: 50-200 classic BT agents OK if tick-controlled; 300 naive = 20fps; Mass only matters at hundreds+.
LICENSES: Epic content = UE-only (fine); Fab Standard = any engine; Mixamo/Rokoko free commercial; Hillside NOT usable commercially. Add-to-project for old-version packs: launcher "Show all projects" + version dropdown trick.

## Related
[[FEATURE_STATUS]] [[UI_DOCTRINE]] [[PROJECT_EMERGENCE_SPEC]] [[emergence-ue5-integration]] [[03-templates-samples]] [[IMPROVEMENT_ROADMAP]] [[reference-source-corpus]] [[emergence-product-vision]]
