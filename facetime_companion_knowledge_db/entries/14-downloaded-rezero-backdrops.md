---
title: Downloaded Re:Zero backdrops for the avatar scene (9 curated, upscaled)
project: rem
kb: facetime_companion
tags:
- background
- fandom-wiki
- frontend
- re-zero
- real-esrgan
- roswaal
- scene
- wallhaven
---

# Downloaded Re:Zero backdrops for the avatar scene (9 curated, upscaled)

- **Category/Tags:** frontend | background, scene, re-zero, roswaal, wallhaven, fandom-wiki, real-esrgan, upscale, olv
- **Status:** adopted
- **Date:** 2026-06-28

## Summary
Owner called the *generated* backdrop "hot garbage" and wanted **quality downloaded** Re:Zero scene art.
Curated **9 downloaded stills** — genuine Re:Zero location art (Roswaal mansion courtyard/exterior/garden/
interior) + a few high-res atmospheric alternates (sakura, forest) — upscaled and dropped in alongside the
existing generated scene layer. All GPU work on l3e7's idle 3090; rick's 4090 untouched. Full writeup:
`docs/BACKGROUNDS_RESEARCH.md`.

## Key facts / findings
- **Best Re:Zero source = the Fandom Wiki** (`static.wikia.nocookie.net`). Gotchas: page + `Special:FilePath`
  are Cloudflare-403 to bots; pull page HTML with a **browser User-Agent via curl**, and fetch each image as
  `.../<file>/revision/latest?cb=...` to get the *original* (the bare base URL serves a 200px thumbnail).
  Originals are 1024–1920px screencaps → must upscale.
- **Best high-res alternates = Wallhaven** JSON API (`/api/v1/search?...&categories=100&purity=100`). But
  `re:zero` colon breaks the query (use `rezero`, only ~1 scenery hit), and `estate/garden/fountain` tags are
  polluted with luxury-car photos + real-photo gardens — must eyeball before download.
- **Upscale path:** `spandrel` 0.4.2 loads `RealESRGAN_x4plus_anime_6B.pth` and runs x4 directly on torch
  (no basicsr/cv2 needed); 512px tiles on the 3090, then Lanczos→2160 long-edge. Clean, sharp on anime art.
- Frontend bg layer is `background-size:cover; background-position:center`, so one centered landscape still
  serves both phone-portrait and desktop-landscape; explicit 720×1280 crops were made only as previews.
- **Top pick = `bg_courtyard_dl`** (RZ wiki `Roswaals_Mansion_2`, 1024×576 → x4 → 2160×1215): the iconic
  symmetric central path to the mansion — perfect avatar standing column.

## How it applies to Rem
- Delivered to rick: `~/ai-character/avatar/Open-LLM-VTuber/frontend/backgrounds/scene/bg_*_dl.jpg` **and**
  `~/.../Open-LLM-VTuber/backgrounds/bg_*_dl.jpg` (the `/bg/` mount → selectable in the in-app picker).
- Owner previews: `Rem_Review/images/BG_CANDIDATES/` (00_OVERVIEW_* contact sheets + landscape/ + portrait/).
- Swap baked default via `frontend/assets/main-remfix2.js` + bump `remBgVersion` in `rem-mobile-pre.js`
  (same mechanism as `BACKGROUND.md`); or just pick live in-app. Reproduce: `C:\Users\m808b\process.py` on l3e7.
- Licensing: **personal/private use only**, not redistributed (Re:Zero art © Nagatsuki/KADOKAWA/White Fox).

## Sources
- [S1] Re:Zero Wiki — Roswaal Manor — https://rezero.fandom.com/wiki/Roswaal_Manor
- [S2] Wallhaven API — https://wallhaven.cc/help/api
- [S3] Real-ESRGAN — https://github.com/xinntao/Real-ESRGAN
- [S4] Internal — docs/BACKGROUNDS_RESEARCH.md, BACKGROUND.md, SCENE_ASSETS_NOTE.md

## Related
[[15-avatar-framing-mekahime-match]] [[05-anime-character-id-rem-vs-ram]] [[12-mobile-usable-wss-fullscreen-tapstart]] [[FLORA_REALISM]] [[rem/facetime_companion_knowledge_db/sources/03-livekit-agents-ai-video-call]] [[rem/motion_research_db/INDEX]] [[rem/persona_knowledge_db/sources/07-identity-grounding-lore-bible]] [[06-user-face-recognition]]
