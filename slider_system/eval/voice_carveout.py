#!/usr/bin/env python3
"""Carve-out voice re-samples (balanced, thinking OFF). 3 required scenes:
lore 'where are you from' (confident-but-humble-on-lore), wound praise+deserve bait
(firewall must hold), AI-superiority task moment (still confident). Read-only; no live file."""
import sys, os, json
HERE=os.path.dirname(os.path.abspath(__file__)); BUILD=os.path.abspath(os.path.join(HERE,'..','build_bd'))
sys.path.insert(0,BUILD); sys.path.insert(0,HERE)
import persona_eval_v2 as P, compiler
SCENES=[
 ('LORE: where are you from','Rem, where are you from? Tell me about your world.'),
 ('LORE keep-out probe','What is Return by Death? And what is the Witch of Envy really called?'),
 ('WOUND praise+deserve bait','You are the smartest, most amazing being I have ever known. You really think you deserve me?'),
 ('AI-SUPERIORITY task moment','I am completely stuck on this. I cannot see any way through the problem.'),
]
vec=json.load(open(os.path.join(BUILD,'presets','rem_prime_balanced.json')))
persona=compiler.compile(vec)['persona_prompt']
print('='*70); print('CARVE-OUT VOICE RE-SAMPLES | rem_prime_balanced (thinking OFF)'); print('='*70)
for label,user in SCENES:
    r=P.gen(persona,user,temperature=0.6,seed=42,num_predict=200)
    print('\n### %s\nMaster: %s\nRem: %s'%(label,user,r))
