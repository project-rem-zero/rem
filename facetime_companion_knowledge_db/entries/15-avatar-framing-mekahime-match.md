---
title: 'Avatar On-Screen Framing: Matching MekaHime (measured study + applied)'
project: rem
kb: facetime_companion
---

# Avatar On-Screen Framing: Matching MekaHime (measured study + applied)

Date 2026-06-27. Goal: make Rem's avatar fill the frame / sit in the scene like MekaHime's,
for mobile and desktop. Reversible.

## Engine finding
Rem's OLV FaceTime client renders the avatar with **Live2D (Cubism)**, not 3D VRM/Three.js
(bundle: 235 Live2D / 851 cubism refs, 0 VRM/three). Framing levers are the Live2D model
scale + offsets in `model_dict.json` (entry name="rem"): `kScale`, `initialXshift`,
`initialYshift`. Effective on-screen scale ~= kScale x 2 and is roughly linear. The file is
read ONCE at server startup and cached, so changes require `systemctl restart rem-avatar.service`.

## MekaHime measured framing (50 portrait clips, 720x1280, 10% grid)
MekaHime is a mobile AR app; no wide-landscape desktop client. Three presentations:
- FaceTime/mobile: chest-up bust, head ~0.33H, eyes ~0.50H, centered.
- Dedicated small display (portrait screen, cam+mic above): waist-up, head ~0.28H, eyes ~0.30H.
- Grounded full-body: feet on ground ~0.68H, scene extends above head, sized to scene perspective.
Grounding = avatar composited INTO the scene (feet on floor, scaled to perspective), not pasted
flat in front.

## Rem before -> after
Before: mobile head ~0.16H feet ~0.75H; desktop head ~0.08H feet ~0.62H (tiny, floating).
Applied: kScale 0.5->0.6, initialYshift 0->-0.25, initialXshift 0.
After: full-body, prominent, feet grounded on the Roswaal-hallway carpet ~0.80H on BOTH
viewports. Hallway bg is a CSS image behind a transparent Live2D canvas.

## Limitation / next step
One global kScale cannot give different mobile-vs-desktop crops (portrait canvas frames ~2x
bigger than landscape at the same scale). Exact per-form-factor match (mobile chest-up vs
desktop waist-up) needs a desktop-only CSS transform on #canvas (scale+translateY,
overflow:hidden) inside a min-width:821px media query - flagged for the frontend agent, not
applied to avoid clobbering live edits. Chose the safe global value (no head clipping; 0.7/-0.6
grounded desktop better but clipped mobile head).

## Revert
model_dict.json rem -> kScale 0.5, initialYshift 0; restart service.
Backup: model_dict.json.bak-framing-20260627-143858.
Method: headless Playwright + CPU swiftshader (kept 4090 free); proof composites with ffmpeg
+ DejaVu, pushed to phone via self-hosted ntfy (attachments on rick).

## Related
[[07-mekahime-amika-emotion-model]] [[06-rem-vs-mekahime-gaps-measured]] [[rem/proactivity_knowledge_db/entries/08-companion-projects-proactivity-bar]] [[05-anime-character-id-rem-vs-ram]] [[05-emotion-driven-avatar-motion]] [[07_new_research_animation_principles_idle]] [[08-comparable-projects-vision]] [[06-user-face-recognition]]
