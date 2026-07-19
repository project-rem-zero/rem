# Rem Voice — IndexTTS2 vs Chatterbox (focused head-to-head)
Run: rick (RTX 4090), 2026-06-27. Live :9880/qwen3 untouched; IndexTTS2 ran with the
w2v-bert CPU-offload patch to share the 4090 with qwen3's ~14 GB; Chatterbox is small.

**Fair-test controls:** identical Rem reference (`emotion_bank_bd/neutral.wav`, clean BD-dub
timbre) and identical 6 lines for BOTH models. IndexTTS2 driven by an 8-float emo_vector per
emotion (moderate intensity); Chatterbox driven by exaggeration knob: med=0.6 (cfg 0.5) for all,
plus hi=0.8 (cfg 0.3) for the 3 strong emotions (happy/angry/roast).

**Scoring** (all vs the real English-dub-Rem GE2E centroid, n=50 BD clips):
- FIDELITY = GE2E (resemblyzer) cosine vs centroid. This run's anchors: same-speaker ceiling **0.869**, diff-speaker floor (Amika) **0.732**.
- EXPRESSIVENESS = f0 range in semitones (p5-p95), parselmouth; CV = f0 std/mean.
- CLARITY = WER from faster-whisper transcribe-back.

## Per-emotion scorecard
Chatterbox column shows **med** (and **hi** in parens for the 3 strong emotions).

| emotion | IndexTTS2 fid / ST / WER | Chatterbox fid / ST / WER | per-axis note |
|---|---|---|---|
| neutral | 0.882 / 6.5 / .00 | 0.829 / 5.9 / .00 | IDX higher fid + range |
| happy   | **0.733** / 6.8 / .00 | 0.869 / 7.5 / .00  (hi 0.878 / 9.6 / .00) | IDX timbre COLLAPSE (=floor); CB wins both |
| angry   | 0.826 / 7.5 / .00 | 0.847 / 5.5 / .00  (hi 0.880 / 8.0 / .00) | CB-hi wins both; CB-med flattens anger |
| sad     | 0.780 / 4.7 / .00 | 0.882 / 7.5 / .00 | CB wins both (IDX sad vector flattened) |
| roast   | 0.823 / 8.6 / .00 | 0.865 / 8.7 / .00  (hi 0.882 / 10.2 / .08) | ~tie range; CB higher fid |
| soft    | 0.822 / **13.9** / .00* | 0.884 / 7.1 / .00 | IDX huge range; CB higher fid |
| **MEAN (med)** | **0.811 / 8.0 / ~.00** | **0.863 / 7.0 / .00** | |
| **MEAN (CB best=hi-on-strong)** | 0.811 / 8.0 | **0.873 / 8.1 / .01** | CB matches IDX range AND wins fid |

\* IndexTTS2 soft printed WER .36 in raw JSON — this is a Whisper contraction-expansion artifact
("I'm"->"I am", "you're"->"you are"); the audio is correct/intelligible, true WER ~0. IndexTTS2 true WER is ~0 on all 6.

## Winner per axis
- **FIDELITY -> Chatterbox.** 0.86-0.87 mean vs IDX 0.811; CB holds 0.83-0.88 on EVERY line, while IDX swings 0.73-0.88 and drops to the diff-speaker floor on happy.
- **EXPRESSIVENESS -> tie / slight IndexTTS2 ceiling.** IDX has the single highest result (13.9 ST soft) and a higher per-line ceiling, but is erratic (sad only 4.7). Chatterbox-hi matches the MEAN (8.1 vs 8.0) far more consistently. Pick IDX for peak range, CB for reliable range.
- **CLARITY -> Chatterbox (marginal).** CB med = perfect 0.0 WER on all 6, fully deterministic. IDX also ~0 true WER but produced the one transcription oddity. Both fully intelligible.
- **OVERALL -> Chatterbox.** Wins fidelity + clarity + stability + (with hi on strong lines) matches expressiveness; MIT-licensed, fast (~RTF<<1), tiny VRAM. IndexTTS2's only clear edge is peak expressive ceiling + true per-emotion disentanglement.

## Failure modes (honest)
**IndexTTS2**
- Timbre **collapse on strong "happy"**: fid 0.733 == diff-speaker floor (0.732) -> sounds off-identity. Confirms prior note; keep happy intensity low or add an emo-ref with low emo_alpha.
- "sad" emo_vector **flattened pitch** (4.7 ST) and lowered fid (0.78) -> under-expressive sad.
- Fidelity **inconsistent across emotions** (0.73-0.88 spread) - the emotion vector perturbs timbre.
- (Non-issue) soft transcribed with expanded contractions -> inflated WER metric only.

**Chatterbox**
- **Lower expressive ceiling** (max 10.2 ST vs IDX 13.9) and **single global "exaggeration" knob** - no per-emotion targeting, only overall intensity.
- At med(0.6) it **under-drives strong emotion** (angry 5.5 ST) -> must raise to hi(0.8) for anger/excitement, which then also *improves* fidelity on those lines.
- Embeds an inaudible **Perth neural watermark** in every output; benign "Reference mel length" warnings.
- Slightly **de-emphasizes exclamation** (renders happy/angry calmer than IndexTTS).

## Recommendation
**Adopt Chatterbox as Rem's primary voice** — exaggeration 0.6 default, bump to ~0.8 for strong
emotions (happy/angry/excited) where it gains BOTH fidelity and range. Steadier identity, perfect
intelligibility, MIT license, fast, tiny VRAM. **Use IndexTTS2 selectively** when a line needs a
specific disentangled emotion or maximum tenderness/range (e.g. very soft/sincere lines where
13+ ST sells it) — but avoid pushing its "happy" vector hard (timbre dips to the floor).

> Note vs prior unified scoreboard: there IDX led on expressiveness (10.8 ST) and was near CB on
> fidelity. On THIS set + neutral-only ref, IDX's fidelity fell (happy collapse + flat sad), so the
> per-emotion picture favors Chatterbox more decisively for everyday use.

## Artifacts
- A/B montage: `audio/indextts2_vs_chatterbox.mp3` (49s, 0.28 MB). Per emotion: IndexTTS2 -> 0.5s gap -> Chatterbox -> 1s gap. Order: neutral, happy, angry, sad, roast, soft. Chatterbox track = med for neutral/sad/soft, hi for happy/angry/roast.
- Raw JSON: `eval_ic_results.json`. Repro: `~/work/voice_ic_exp/` (testlines.json, eval_ic.py), gen: `~/work/index-tts/gen_rem_ic.py`, `~/work/chatterbox_exp/gen_rem_ic.py`.
