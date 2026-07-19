---
title: 03 — Templates & samples reuse (verified 2026-07-08)
project: rem
kb: game_dev
---

# 03 — Templates & samples reuse (verified 2026-07-08)
- GASP (Game Animation Sample): free, UE-only, 5.8-documented. Default CBP_SandboxCharacter = CMC-based (5.7 added a Mover variant - ignore, experimental). ~500-900 anims, motion matching. Integration: enable PoseSearch/Chooser/MotionWarping/AnimationWarping/MotionTrajectory/AnimationLocomotionLibrary; copy its DefaultGameplayTags.ini FIRST (missing tags = #1 migration error); Migrate CBP_SandboxCharacter; REPARENT to our C++ ACharacter; don't stomp CMC tuning in C++ ctor. NO weapon anims, no hit-reacts (plan from TP Combat variant + Lyra).
- Stumble/stagger anim mechanisms (escalating): slot montages over Default Slot -> layered-blend-per-bone additives -> NEW PoseSearch DB + Chooser rows keyed on C++ state (how GASP does crouch) -> knockdown: ragdoll->pose snapshot->get-up blend (Epic tutorial Mar 2026). TP Combat variant has getting-hit + death anims on UE5 skeleton.
- 5.8 mannequin content pack (Templates/TemplateResources/High/Characters): Rifle/Pistol/Unarmed anim sets incl AIM, HitReact, Death — copied into project, WORKING (this is our current character anim source).
- Lyra: weapon meshes + 300+ anims (aim offsets, fire/reload montages) on standard UE5 skeleton, no retarget; take SEQUENCES not AnimBPs; weapon system itself not worth porting. UI: CommonGame plugin (UPrimaryGameLayout 4 stack layers) copy into Plugins/. 5.8 unified CommonUI+EnhancedInput.
- Integration mechanics: 5.7+ launcher no longer bundles .upacks (copy from 5.6 install if needed); Migrate = editor-only, plugin content + inis DON'T migrate; template content copies cleanly by folder when paths preserved (proven: mannequins).
- ALS-Refactored (Sixze): MIT, master already tagged 5.8.0/4.18 — VENDORED into Plugins/ALS, character reparented. ALS-Community (dyanikoglu) abandoned. GASP-on-ALS hybrids: PolygonHive/GASPALS reference.

## ALS-Refactored character setup gotchas (learned 2026-07-08, 3-layer bug)
Reparenting a C++ ACharacter onto AAlsCharacter is NOT enough to animate. Three things bite in order:
1. MESH: must use ALS own SKM_Als + AB_Als (NOT SKM_Manny_Simple — different skeleton => silent bind-pose freeze). Mesh RelativeLocation Z=-92, Yaw=-90 (copy B_Als_Character CharacterMesh0).
2. SETTINGS (the killer): AAlsCharacter guards its anim refresh on IsValid(Settings) (AlsCharacter.cpp ~L271) and EARLY-RETURNS if null => capsule slides but pose never blends ("moves but legs dont animate"). ALS ships NO defaults; B_Als_Character sets them in BP. FIX in C++ ctor: ConstructorHelpers assign Settings=/ALS/ALS/Data/Character/CS_Als_Default, MovementSettings=/ALS/ALS/Data/Character/Movement/MS_Als_Normal. (BlueprintReadOnly => MCP set_properties CANNOT set them; details panel or C++ only.)
3. Same skeleton gotcha applies to retargeting zombies onto ALS anims later.
INFRA LESSON: the laptop editor source tree had DRIFTED behind master (EmergeCore.Build.cs missing the ALS dep) so it silently ran a half-ALS build — the settings fix couldn plus take until a FULL source sync (git checkout github/master -- Source/ Config/) + rebuild. RULE: before diagnosing laptop build/runtime weirdness, sync Source/+Config/ to master first; content stays local. Consider an emerge-pull-laptop helper.

## Related
[[FEATURE_STATUS]] [[07_new_research_animation_principles_idle]] [[15-avatar-framing-mekahime-match]] [[04-free-assets-tools]] [[enrich-samples-d54365e5790e]] [[techniques]] [[GUNPLAY_FEEL]] [[09_model_ingestion_20260626]]
