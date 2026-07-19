#!/usr/bin/env python3
"""ASR canon-vocab A/B (backlog asr_rezero_vocab, lever 1): does seeding faster-whisper
with the Re:Zero lexicon fix the canon-name mishears? Test audio = HER TTS speaking
sentences with the hard names (synthetic-voice proxy for his mic; indicative, noted as
such). Transcribe each with prompt="" vs prompt=<lexicon>; score name accuracy."""
import sys, json, os, re, tempfile
sys.path.insert(0, "/home/redzeplin/ai-character/voice_lab")
from overnight_v3 import synth, push_ref, drop_ref

LEX = ("Rem, Ram, Roswaal, Emilia, Subaru, Beatrice, Puck, Lugunica, Petelgeuse, "
       "Crusch, Felix, Wilhelm, Otto, Petra, Arlam, oni, mabeast, mabeasts, "
       "Witch of Envy, Witch Cult, Re:Zero")
SENTS = [
    ("Tell me about Roswaal and the mansion.", ["roswaal"]),
    ("What do you know about Lugunica?", ["lugunica"]),
    ("Have you fought many mabeasts?", ["mabeast"]),
    ("Tell me about Petelgeuse and the Witch Cult.", ["petelgeuse", "witch cult"]),
    ("Do you miss Ram and Emilia?", ["ram", "emilia"]),
    ("What happened in Arlam village?", ["arlam"]),
    ("Can you tell me about Crusch and Wilhelm?", ["crusch", "wilhelm"]),
    ("Is Beatrice still in the library?", ["beatrice"]),
]

# render test audio through her voice (neutral winner ref)
REF = "/home/redzeplin/rezero_sub/clips_final/rem_0394_neutral_Subaru_10.9s.wav"
base = "__asr_ref.wav"
assert push_ref(REF, base)
wavs = []
for i, (s, names) in enumerate(SENTS):
    o = f"/tmp/asr_test_{i}.wav"
    if synth(base, s, (0.48, 0.48, 0.7), o):
        wavs.append((o, s, names))
drop_ref(base)
print(f"rendered {len(wavs)} test sentences", flush=True)

from faster_whisper import WhisperModel
model = WhisperModel("small", device="cpu", compute_type="int8",
                     download_root="/home/redzeplin/ai-character/avatar/Open-LLM-VTuber/models/whisper")

def hits(prompt_text):
    ok, tot, misses = 0, 0, []
    for o, s, names in wavs:
        segs, _ = model.transcribe(o, language="en", initial_prompt=prompt_text or None)
        txt = " ".join(sg.text for sg in segs).lower()
        for n in names:
            tot += 1
            if n in txt:
                ok += 1
            else:
                misses.append((n, txt[:90]))
    return ok, tot, misses

b_ok, b_tot, b_miss = hits("")
p_ok, p_tot, p_miss = hits(LEX)
print(f"baseline: {b_ok}/{b_tot} names correct", flush=True)
for n, t in b_miss: print(f"  miss[{n}]: {t!r}", flush=True)
print(f"with-lexicon: {p_ok}/{p_tot} names correct", flush=True)
for n, t in p_miss: print(f"  miss[{n}]: {t!r}", flush=True)
json.dump({"baseline": [b_ok, b_tot], "lexicon": [p_ok, p_tot],
           "baseline_misses": b_miss, "lexicon_misses": p_miss,
           "note": "synthetic-voice proxy (her TTS), indicative not final"},
          open("/home/redzeplin/work/emotion_program/asr_vocab_ab.json", "w"), indent=1)
print("ASR_VOCAB_AB done", flush=True)
