# Emotion Pipeline — End-to-End Audit & Research Program (2026-07-12)

Owner directive: her emotions must be correctly mapped across dialogue → 2D avatar →
voice → persona, with heavy research at every link and into what triggers the sequence.

## The as-built pipeline (verified from code tonight)

```
 dialogue stream (35B brain)
   └─ emits [tag] inline; told to use the avatar map's 39 keywords (live2d_expression_prompt)
        └─ sentence divider attaches each [tag] to the NEXT text chunk
             ├─ AVATAR: live2d_model maps tag → 1 of 16 expressions + motion (model_dict emotionMap, 39 aliases)
             ├─ VOICE:  chatterbox_tts EMOTION_NORM (~50 aliases) → 9 buckets → reference wav + intensity
             │            └─ mood spine (VAD state) nudges intensity ±exaggeration only
             └─ DISPLAY: tag stripped from caption
 persona (base + overlay) shapes WHICH emotions the dialogue reaches for; mood spine
 carries state across turns; lore/canon injection shapes content that provokes emotion.
```

## Findings (each is measured, not speculative)

### F1 — 64% of her sentences have NO emotion → neutral voice (THE tone-jump bug)
116/182 TTS calls tonight had an empty emotion. The brain tags only some sentences;
untagged ones fall to the neutral reference. Within one reply her voice flips
emotional → neutral → emotional. This is (a) the "voice jumps to another tone"
report, (b) most of the 119 slot switches, and therefore (c) a big share of the TTS
latency drift. **Staged fix: carry the reply's active emotion forward across untagged
sentences (reset per turn).** Must be A/B'd: does carry-forward ever hold an emotion
too long (e.g. a [teary] opener carrying into a factual close)?

### F2 — The avatar table and the voice table are two separately-maintained maps that disagree
| brain tag | avatar shows | voice gets | verdict |
|---|---|---|---|
| shy / embarrassed | shy (7) | **neutral** | her signature flustered register is VOICELESS |
| annoyed | pout (8) | **anger→roast strong** | cute pout face + harsh roast voice |
| pout | pout (8) | **disgust→roast medium** | same problem |
| softly | relaxed (4) | soft ref | face and voice diverge |
| serious / determined | serious (11) | neutral | resolve register flattened |
| troubled | troubled (10) | sadness | debatable; needs ear test |
**Fix direction: ONE canonical emotion taxonomy file that generates BOTH maps** (and the
prompt keyword list), so drift is structurally impossible. Every mapping decision gets an
ear/eye test against dub-Rem references before it lands.

### F3 — Tag→chunk attachment misfires
[annoyed] appeared in her stored replies but NO emotion=annoyed TTS call exists: the tag
attaches to the next chunk, and when the divider splits off a "..." fragment first, the
tag rides the fragment and the real sentence loses it. Ties into the ellipsis/punct-chunk
work — tags must re-attach to the next chunk containing words.

### F4 — Voice bank coverage vs taxonomy
9 buckets exist but 3 share one reference (roast serves smirk/disgust/anger at different
intensities), and shy/flustered has NO slot despite being canon-defining. The 593-clip
catalog has flustered/shy source material — a shy slot is buildable. Bank v3 should be
derived from the canonical taxonomy, one genuine reference per register that canon-Rem
actually uses, each ECAPA-identity-gated.

### F5 — Dialogue↔emotion agreement is unmeasured (the brain link)
Nobody checks whether the TAG matches the CONTENT ("some dialogue clearly shouldn't have
certain emotions" — owner). Build the probe: classify each stored sentence's sentiment
(text model or the 35B itself as judge) vs the emitted tag; produce an agreement score
and a mismatch gallery. Then attack mismatches via persona/prompt (the register
controller already defines when each emotion is allowed — enforce it).

### F6 — Mood spine only reaches the voice
Mood (VAD state) nudges voice intensity but the avatar never sees mood, and idle
behavior doesn't reflect it. Cross-channel coherence research: should a low-valence
mood bias expression choice and idle posture? (MekaHime register-driven motion study
says yes — motion follows the emotion register, not audio loudness.)

## Research program (per link, queued to the loop)
- L1 brain: dialogue↔tag agreement probe + register-controller conformance test set
- L2 attachment: tag propagation timing through divider (F3) + carry-forward A/B (F1)
- L3 avatar: alias coverage vs observed 35B vocabulary; motion appropriateness per register
- L4 voice: canonical-taxonomy bank v3 design incl. shy slot (F4); annoyed/pout re-map ear test
- L5 mood: mood→avatar coherence study (F6)
- L6 tie-together: canonical taxonomy file + generated maps + an end-to-end trigger test
  (scripted dialogues with known expected emotion at every hop, run headless against the
  pipeline, diffed at each link)
