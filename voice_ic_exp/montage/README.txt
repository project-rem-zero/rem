A/B montage: IndexTTS2 vs Chatterbox (Rem voice) — 2026-06-27
File: indextts2_vs_chatterbox.mp3  (~49s, mono 48k)
Same Rem reference (emotion_bank_bd/neutral.wav) and same lines for both models.

Per emotion the order is:  IndexTTS2  ->  (0.5s gap)  ->  Chatterbox  ->  (1.0s gap)  ->  next emotion.
Chatterbox track uses: med (exag 0.6) for neutral/sad/soft; hi (exag 0.8) for happy/angry/roast.

Sequence (first = IndexTTS2, second = Chatterbox):
 1. neutral  "The mansion is quiet this morning, Master."
 2. happy    "You're finally home! I missed you so much today!"
 3. angry    "How DARE you keep me waiting like that. Unforgivable."
 4. sad      "I thought... I thought you weren't coming back this time."
 5. roast    "Oh, you call THAT an effort? How adorable of you to try."
 6. soft     "I mean it, you know. I'm glad you're here with me."

Listen for: IndexTTS2 happy = off-timbre (fidelity floor); IndexTTS2 soft = very expressive;
Chatterbox = steadier identity throughout, slightly calmer on the strong emotions.
