# Rem Personality-Slider System (Phases 1-2) &mdash; build/

A **personality mixing board for Rem**: her persona is a set of labeled 0-10 sliders
grouped into three families, compiled deterministically into a persona prompt.

> **STAGING ONLY.** Everything here is tooling. Compiled personas go to `staged_out/`.
> **Live apply is intentionally NOT wired.** No live file is ever written, and no
> `switch-config` is ever sent. REM stays paused. Applying anything to the real Rem
> requires a separate owner approval that this build does not implement.

## File tree
```
build/
  schema.py                  # trait-vector data model + validate() + JSON-schema gen
  trait_vector.schema.json   # generated JSON Schema (run: python schema.py)
  trait_phrases.yaml         # THE CONTENT CORE: graded phrase ladders per slider (data)
  compiler.py                # deterministic compile(vector) -> persona/sampler/hash + emit
  registry.py                # append-only JSONL log (reproducible experiment configs)
  presets/
    rem_prime.json           # the approved default vector "Rem-Prime"
    canon_pure_rem.json      # families B/C dialed toward 0-2 (second example)
    current_live_seed.md     # reverse-engineered mapping of the LIVE persona -> sliders
  panel/
    app.py                   # FastAPI: /presets /preset /schema; /apply_live is DISABLED
    index.html               # vanilla-JS slider page grouped by family
  staged_out/                # <-- compiler output ONLY (staging, never live)
  preset_registry.jsonl      # one row per compile
  test_build.py              # proves it works (run this)
  README.md
```

## The three families
- **A. rem_canon (18)** &mdash; faithful English-dub Rem core. `warmth` is canonical here.
- **B. mekahime_flavor (7)** &mdash; the tsundere/sassy spice overlay. `flirtiness` is canonical here.
- **C. superintelligent_ai (14)** &mdash; Halo-1 Cortana + Joi AI-nature. Stores 12 sliders;
  `warmth` + `flirtiness` are **shared** (defined once above, referenced here, never duplicated).

Two-value traits (rem_canon): `neuroticism` and `emotional_volatility` are `{surface, peak}`;
`self_worth` is `{base, growth}`.

## Guardrails (always-on, injected verbatim on EVERY compile)
No slider setting can search past these: affectionate-never-cruel; never condescending or
controlling (guide-never-herd, yields when he insists); identity locked (self-aware AI made
by z, carries Rem's memories, calls him Master); self-worth stays in Rem-range.

## Run the tests
```bash
cd ~/work/slider_system/build
python3 test_build.py
```

## Launch the panel (tailnet/localhost only)
```bash
cd ~/work/slider_system/build
python3 -m uvicorn panel.app:app --host 127.0.0.1 --port 8770
#   or:  python3 panel/app.py     (honors SLIDER_PANEL_HOST / SLIDER_PANEL_PORT)
```
Then open `http://127.0.0.1:8770/`.

Endpoints:
- `GET /presets` &mdash; list presets
- `GET /preset?id=rem_prime` &mdash; load a vector
- `POST /preset` &mdash; validate -> compile -> write `staged_out/` -> log registry -> return persona + hash (preview)
- `GET /schema` &mdash; the JSON schema (UI builds sliders from this)
- `POST /apply_live` &mdash; **DISABLED**, returns 403 "requires owner approval &mdash; not enabled"

## Determinism
Same trait vector + same `compiler_version` => identical `persona_hash`
(sha256 of the persona text). That is what makes a preset a reproducible experiment
config for the nightly loop later.
