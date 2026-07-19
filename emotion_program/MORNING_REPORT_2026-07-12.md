# Overnight Report — 2026-07-12 (night shift, ~01:00–05:30 PT)

Everything still RUNNING per your order (nothing stops until you say stop):
voice optimizer (~3,000 scored renders and counting), research loop (armed),
all watchers. Live Rem remains DOWN in maintenance, encodes frozen.

## 1. Voice-emotion program (the centerpiece)

**~3,000 scored renders** across 9 registers; every render graded on dub-Rem
voice-identity + emotion-prosody vs her real Blu-ray clips. Best per register
(as % of what REAL clips score on the same scorer — the honest scale):

| register | score | % of real-clip ceiling |
|---|---|---|
| neutral | 0.870 | 104% |
| shy (NEW — no live slot today) | 0.828 | 107% |
| happy | 0.829 | 96% |
| fearful | 0.813 | 104% |
| angry | 0.763 | 104% |
| emotional | 0.756 | 107% |
| surprised | 0.736 | 98% |
| sad | 0.765 | 94% |
| soft | 0.662 | 86% |

→ **EAR CHECK (your decision):** `Desktop\Rem_Review\audio\overnight_v3\` — top
render per register + the 5 stutter treatments (M-M-Master kept identity best at
0.731; the current M-Master form scored WORST 0.597, confirming your ear).
Winners you approve go into voice bank v4 (incl. the brand-new shy slot).

Soft register: refs, params, and concat-blends all plateaued ~86% — then scorer
validation showed real soft clips only score 0.55–0.76 themselves (narrow hushed
register compresses the scale). Lesson recorded: compare per-register vs real-clip
ceiling, never raw across registers.

## 2. Applied while she was down (all reversible, all backed up)
1. **ASR canon lexicon** — A/B: 5/11 → 10/11 canon names correct. Whisper now
   seeded with the Re:Zero vocabulary.
2. **Canon retrieval 12/12** — added mishear aliases (Roswell/Locunica) + royal-
   selection keys; lore-gate vocabulary extended; sidecar HARDENED after I broke
   (and repaired) card keys mid-fix.
3. **Motion batch (23 changes)** — mouth-strip completed on ALL emotion motions
   (stuck-mouth class eliminated); 11 stranded gestures unlocked as variety
   ("from zero" on sad, real tears on teary, sulk on pout, sigh on relaxed);
   8 dropped tags now reach the avatar (blushing, warmly, proud...).
4. **Tag calibration block** — A/B: tag-appropriateness 44% → 83%, invented tags
   5 → 1. Applied to the expression prompt layer (NOT your tripwire-hashed persona
   base). One-line rollback: restore the .bak.
5. From earlier tonight: whisper→CPU (mic CUDA errors dead), caption spacing,
   CAPS de-spell, telemetry route.

## 3. Experiments concluded (13; all in EXPERIMENT_REGISTRY.csv)
- **Emotion-tag agreement (2 passes):** her tags mismatch content heavily;
  [happy] on tender lines 0/27. → the applied calibration block.
- **Canon adherence (48 replays):** she NEVER contradicts a card that's present —
  tonight's "Felix the alchemist" error = grounding ABSENT on a mic-chopped
  fragment turn. **VAD fix is now canon-critical**, not just comfort. NULL bonus:
  a STRONGER facts directive made her hedge more — keep current wording.
- **KV-cache matrix:** live q8+flash-attention config caches fine (0.8s repeat);
  the "broken cache" scares were the loop's 30B harvester evicting the 35B.
  Standing rule: harvest model NEVER shares a GPU with a serving 35B.
- **Prompt-cache placement (S vs U):** inconclusive offline — settle with live
  telemetry next session (prompt_eval per turn is already logged).
- Plus: soft triple-probe, scorer validation, per-register ceilings, ASR vocab,
  stutter set, tag calibration, retrieval diagnosis.

## 4. Avatar motion assessment (your 04:00 request)
Full doc: `Rem_Review\docs\AVATAR_MOTION_ASSESSMENT.md`. Headlines: only ~16% of
her 122 motions were reachable; now ~35% with correct emotion matching; R1–R5
program designed for the rest (layered mood overlays, nod/think micro-motions —
she'll visibly "think" while the brain works — blush layer, fit pass, mood-biased
idles). Past mistakes ledger honored throughout (no curve re-authoring, ever).

## 5. Research loop — honest accounting
- Harvester was RE-FINDING old sources (zero new entries despite "149 findings") —
  fixed with rotating fresh queries → **56 genuinely-new KB entries** tonight.
- Fixed two crashes (my interlock typo; relevance-gate variable).
- Its experiment adapters still can't produce scoreable verdicts (no
  baseline_compare) → every WIN downgrades to MARGINAL. Queued as the loop's own
  top repair item. Until then, scoreable experiments run through my harness.

## 6. Decisions waiting on you
1. Ear-check the register winners → approve voice bank v4 (+ new shy slot).
2. Pick the stutter treatment (audio staged; measurement favors M-M-Master).
3. Fear-register + TTS-temperature ear decisions (staged earlier, still open).
4. VAD endpointing fix — elevated priority (canon + comprehension impact).
5. Persona tag-calibration is applied at the prompt layer — bless or revert.

## 7. Session-tracking gap (unchanged, needs your live session)
Desktop video capture + client telemetry still produce nothing — mobile-gated;
debugging needs a real browser session with you present.

---
## ADDENDUM (06:50) — generalization check result
The register scores in section 1 were measured on each winner's own 2 tuning lines.
A 36-render check on UNSEEN lines showed big drops on 7/8 registers (fearful -0.31,
shy -0.30, sad -0.22; only soft held). The winners were line-overfit. The optimizer
now scores every candidate over 6 lines per register on a fresh scoreboard - new
numbers will read lower and mean more. The ear-check audio is unchanged; trust your
ear over the section-1 percentages.
