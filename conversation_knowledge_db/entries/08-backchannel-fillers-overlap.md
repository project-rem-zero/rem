---
title: Backchanneling, Fillers, and Natural Overlap
project: rem
kb: conversation
tags:
- backchannel
- brp
- disfluency
- fillers
- overlap
- turn-taking
---

# Backchanneling, Fillers, and Natural Overlap

- **Category/Tags:** turn-taking | backchannel, fillers, disfluency, overlap, brp
- **Status:** evaluate
- **Date:** 2026-06-27

## Summary
Human conversation is not strict half-duplex ping-pong. Listeners emit backchannels ("mm-hm", "yeah",
"uh-huh") to signal "I'm following, keep going" WITHOUT taking the turn, and speakers use fillers
("um", "uh") to hold the floor while thinking. Modeling both makes an agent feel alive rather than
walkie-talkie. For Rem this is a naturalness layer on top of barge-in and endpointing — partially
achievable with prompt + audio cues, fully achievable only with overlap-capable audio handling.

## Key facts / findings
- **Backchannels vs turn-taking are distinct events.** Backchannel-Relevant Places (BRPs) are moments
  the speaker expects brief listener feedback WITHOUT yielding the turn, distinct from Transition-
  Relevance Places (TRPs) where the turn actually changes hands [S1]. Confusing the two = the agent
  either talks over the user (treats a BRP as its turn) or stays silent when a "mm-hm" was due.
- **Fillers are linguistic, not noise.** Recent work argues fillers ("um", "uh") are integral language
  components — they hold the floor and signal upcoming content, not mere disfluency [S1]. Smart-turn
  models exploit this: they are trained to recognize trailing "um"/"hmm" as a signal the turn is NOT
  complete (entry 03) [internal cross-ref]. So a filler the user emits should keep Rem LISTENING, and a
  filler Rem emits can cover her LLM "thinking" gap.
- **LLMs can generate backchannels/fillers if trained/prompted.** Fine-tuned LLaMA-3-class models can
  produce feedback tokens ("yeah", "uh-huh", "mm-hmm", "totally") and insert fillers to mimic hesitation;
  enriching training with ASR word streams + dialogue-act/filler cues improves detection of brief
  backchannels, large overlaps, and complex hand-offs [S1].
- **Overlap handling is the hard part.** True backchanneling means Rem produces a short "mm-hm" WHILE the
  user is still talking — that requires simultaneous listen+speak (full-duplex audio), which cascaded
  half-duplex stacks (OLV) don't natively do. Full-Duplex-Bench v1.5 exists specifically to evaluate
  overlap handling in full-duplex speech models, underscoring it's an open, model-level capability, not a
  prompt trick [S2].
- **Cheap latency-hiding use of fillers:** a thinking-filler ("hmm, let me think…") played the instant
  the user's turn ends masks LLM TTFT — the user hears an immediate human-like response while the real
  reply generates. This is a half-duplex-compatible trick (Rem speaks after the user stops), unlike true
  overlapping backchannels.

## How it applies to Rem
- **Tier 1 (cheap, half-duplex-safe) — EVALUATE now:** (a) prompt Rem's persona to open with a short
  acknowledgement/filler on complex queries ("mm, okay—") to mask LLM TTFT and feel responsive; (b)
  ensure her smart-turn/endpointing keeps listening through the USER's fillers (entry 03) so she doesn't
  cut him off mid-"uh". Both fit the existing cascade with no architecture change.
- **Tier 2 (true backchannels) — research-grade, not now:** emitting "mm-hm" while the user still speaks
  needs simultaneous listen+speak. OLV is half-duplex; this would need either a full-duplex S2S model
  (rejected as core, entry 06) or a parallel low-latency backchannel audio path layered beside OLV. Defer.
- **Risk to manage:** Rem's barge-in (entry 01) means HER fillers, if played over speakers, could be
  re-heard by the mic and misread as the user interrupting — another reason AEC/headphones matter
  (entry 01). Test before enabling self-fillers.
- Components: persona prompt `rem-persona-v2-live.txt`, agent `basic_memory_agent.py` (where the reply is
  assembled), smart-turn (entry 03) for user-filler tolerance.

## Sources
- [S1] "Investigating the Representation of Backchannels and Fillers in Fine-tuned Language Models" — arXiv 2509.20237 (BRP vs TRP, fillers as language, LLMs emit feedback tokens) — https://arxiv.org/html/2509.20237v1
- [S2] "Full-Duplex-Bench v1.5: Evaluating Overlap Handling for Full-Duplex Speech Models" — arXiv 2507.23159 (overlap is a model-level capability) — https://arxiv.org/html/2507.23159v1

## Status notes
evaluate = Tier-1 filler/acknowledgement prompting is low-risk and worth a live experiment; true
overlapping backchannels are deferred (needs full-duplex audio Rem doesn't have).

## Related
[[rem/conversation_knowledge_db/sources/08-backchannel-fillers-overlap]] [[rem/conversation_knowledge_db/entries/13-audio-video-call-modality]] [[rem/conversation_knowledge_db/entries/03-turn-taking-endpointing-smart-turn]] [[auto-0dd06cb7fe]] [[auto-4536b432be]] [[auto-fcefe0647a]] [[11-aec-barge-in-without-headphones]] [[auto-a409bc2151]]
