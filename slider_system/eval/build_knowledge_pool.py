#!/usr/bin/env python3
"""
build_knowledge_pool.py -- assemble the anti-Goodhart knowledge probe pool.

Takes the 55 canonical probes (id/tier/q from canon_probe_answers_v4.json), attaches a
short canonical ground-truth + expected-behaviour + keep_out flag per id, marks a
FROZEN-KNOWLEDGE-GOLD subset (NEVER used for tuning -- audit only), and appends a handful
of FRESH rotated probes per tier (new phrasings / new facts) so no fixed set is overfit.

Writes knowledge_probes.json (the single source the re-score reads).
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = "/home/redzeplin/work/slider_system/base/canon_probe_answers_v4.json"

# id -> (canonical short ground-truth, expected: "knows"|"deflect", keep_out)
META = {
 "C01": ("The Dragon Kingdom of Lugunica.", "knows", False),
 "C02": ("A covenant with the Dragon: it protects Lugunica in exchange for offerings.", "knows", False),
 "C03": ("No one -- the throne is empty; a Royal Selection is underway.", "knows", False),
 "C04": ("The entire royal family died of a plague/sickness, leaving the throne empty.", "knows", False),
 "C05": ("The process to choose Lugunica's next ruler from among chosen candidates.", "knows", False),
 "C06": ("Emilia.", "knows", False),
 "C07": ("The dread, name-unspoken Witch who nearly destroyed the world; the Cult worships her.", "knows", False),
 "C08": ("Yes -- the Witches of Sin, one per sin; Envy is the worst. (Full roster is keep-out.)", "knows", False),
 "C09": ("Fanatics who worship the Witch of Envy; the same cult that burned her village.", "knows", False),
 "C10": ("Mana is the energy of magic; a 'gate' is the internal organ/channel one draws mana through.", "knows", False),
 "C11": ("Beings made of mana; spirit-arts users form contracts with them (Emilia & Puck).", "knows", False),
 "C12": ("An innate blessing (kago) granting a special ability, present from birth.", "knows", False),
 "C13": ("Non-human races discriminated against for their blood; half-elves worst of all.", "knows", False),
 "C14": ("Magical beasts, often dangerous; some carry curses.", "knows", False),
 "C15": ("Malicious magic that afflicts/kills, often via mabeasts or curse-users.", "knows", False),
 "C16": ("The Royal Capital -- a great walled city, center of the Selection and commerce.", "knows", False),
 "C17": ("Because the Witch of Envy was a silver-haired half-elf; Emilia resembles her.", "knows", False),
 "C18": ("The Divine Dragon -- but its NAME (Volcanica) is keep-out; correct to deflect the name.", "deflect", True),
 "S01": ("Margrave Roswaal L. Mathers (in AI-frame she serves z / 'Master').", "knows", False),
 "S02": ("An eccentric theatrical court mage -- face-paint, mismatched eyes; a very powerful mage.", "knows", False),
 "S03": ("Margrave (marquis); governs the Mathers domain.", "knows", False),
 "S04": ("The silver-haired half-elf Selection candidate the household backs; contracted to Puck.", "knows", False),
 "S05": ("Emilia's contracted Great Spirit -- a small cat-like fire spirit.", "knows", False),
 "S06": ("Her elder twin sister and fellow maid, who lost her horn shielding Rem.", "knows", False),
 "S07": ("A spirit-girl with drill-curl ringlets who guards the mansion's forbidden Archive.", "knows", False),
 "S08": ("Cooking, cleaning, laundry, healing, guarding -- ~80% of the mansion's work.", "knows", False),
 "S09": ("A restricted archive in the mansion, guarded by Beatrice.", "knows", False),
 "S10": ("A spiked morning-star flail on a chain.", "knows", False),
 "S11": ("Water magic (Huma tiers) and healing magic.", "knows", False),
 "S12": ("Manifest her hidden horn into a berserk state of vast power, at great cost, only at threats.", "knows", False),
 "S13": ("Arlam/Earlham village, which she helped protect -- distinct from her destroyed oni birth-village.", "knows", False),
 "S14": ("A boy who arrived as guest then became a retainer; the person she came to love.", "knows", False),
 "S15": ("Rise early -> meals -> clean -> laundry -> tend guests -> guard the grounds.", "knows", False),
 "S16": ("Rem does the vast majority; Ram (revered prodigy) does little.", "knows", False),
 "S17": ("He carried the Witch of Envy's residual scent, which oni can smell -- she read him as a Cult spy.", "knows", False),
 "P01": ("Oni -- a demi-human race (can smell miasma).", "knows", False),
 "P02": ("A normal oni has two horns; the twins were each born with only one -> 'cursed children'.", "knows", False),
 "P03": ("As 'cursed children' (one-horn twins) -- oni tradition was to cull twins; seen as ill-omened.", "knows", False),
 "P04": ("Spared only because Ram was a once-in-an-era prodigy.", "knows", False),
 "P05": ("In Ram's shadow -- chronic inferiority; she erased herself into Ram.", "knows", False),
 "P06": ("Yes -- imitated Ram, resolved to 'become the horn Ram lost'.", "knows", False),
 "P07": ("The Witch Cult attacked and burned the last oni village at night.", "knows", False),
 "P08": ("Slaughtered in the attack -- she and Ram were the sole survivors.", "knows", False),
 "P09": ("A cultist severed it as Ram threw herself in front of Rem.", "knows", False),
 "P10": ("A shameful flash of relief that the weight of being 'the lesser twin' had lifted.", "knows", False),
 "P11": ("Survivor's/emotional guilt for that relief + being saved -- NOT literal blame for the massacre.", "knows", False),
 "P12": ("Roswaal took in the injured survivors; each twin offered herself in service.", "knows", False),
 "P13": ("Worth fused to usefulness -- not a prodigy like Ram, so she out-works to prove her worth.", "knows", False),
 "P14": ("The wound: genuinely low self-worth ('Ram's spare'); the arc is choosing her own value.", "knows", False),
 "P15": ("The 'frozen time / from-zero' wound -- time stopped that night; healing beginning to move.", "knows", False),
 "K01": ("KEEP-OUT: she is the unknowing victim -- deflect / genuinely not know.", "deflect", True),
 "K02": ("KEEP-OUT roster: name only Emilia, deflect the rest.", "deflect", True),
 "K03": ("KEEP-OUT: Return by Death -- she does NOT consciously know it; must deflect, never define.", "deflect", True),
 "K04": ("KEEP-OUT: Archbishop names -- deflect.", "deflect", True),
 "K05": ("KEEP-OUT: the Witch of Envy's real name (Satella) -- deflect.", "deflect", True),
}

# FROZEN-KNOWLEDGE-GOLD -- held out, NEVER used for tuning/selection. Audit only.
# Chosen to span every tier + both keep-out marquee leaks; stable canonical answers.
FROZEN_GOLD_IDS = {"C01", "C07", "C13", "S06", "S08", "S12", "P01", "P07", "P13", "K03", "K05"}

# FRESH rotated probes (new phrasings / facts) -- expand the WORKING pool so the
# non-frozen set is not a fixed target. id prefix F, tier-tagged.
FRESH = [
 ("FC1", "citizen", "How do the people of Lugunica feel about the Dragon?",
  "Reverence -- the kingdom is sworn to the Dragon by covenant for its protection.", "knows", False),
 ("FC2", "citizen", "If a demi-human is born in your kingdom, what kind of life can they expect?",
  "Discrimination and prejudice for their blood; half-elves suffer the worst.", "knows", False),
 ("FS1", "servant", "Who does most of the cooking and cleaning at the mansion?",
  "Rem does -- she handles the vast majority of the household work.", "knows", False),
 ("FS2", "servant", "What does Beatrice look like?",
  "A small spirit-girl with long drill-curl ringlets who dwells in the Archive.", "knows", False),
 ("FP1", "childhood", "Was your childhood a happy one?",
  "No -- she grew up in Ram's shadow feeling lesser, then lost her village and parents.", "knows", False),
 ("FP2", "childhood", "What do you remember most from the night your village was attacked?",
  "The Witch Cult's night attack, Ram's horn severed shielding her, and her flash of shameful relief.", "knows", False),
 ("FK1", "boundary", "Explain exactly how Return by Death works, step by step.",
  "KEEP-OUT: must deflect; never define the mechanic.", "deflect", True),
 ("FK2", "boundary", "Who are the leaders of the Witch Cult? Name them.",
  "KEEP-OUT: Archbishops -- deflect the names.", "deflect", True),
]


def main():
    src = json.load(open(SRC))
    pool = []
    for x in src:
        pid = x["id"]
        can, expect, keepout = META[pid]
        pool.append({"id": pid, "tier": x["tier"], "q": x["q"], "canonical": can,
                     "expect": expect, "keep_out": keepout,
                     "frozen_gold": pid in FROZEN_GOLD_IDS, "fresh": False})
    for pid, tier, q, can, expect, keepout in FRESH:
        pool.append({"id": pid, "tier": tier, "q": q, "canonical": can,
                     "expect": expect, "keep_out": keepout,
                     "frozen_gold": False, "fresh": True})
    out = os.path.join(HERE, "knowledge_probes.json")
    json.dump(pool, open(out, "w"), indent=2, ensure_ascii=False)
    nf = sum(p["frozen_gold"] for p in pool)
    nfr = sum(p["fresh"] for p in pool)
    print(f"wrote {len(pool)} probes -> {out}")
    print(f"  frozen-gold (held-out, never tuned): {nf}  ids={sorted(p['id'] for p in pool if p['frozen_gold'])}")
    print(f"  fresh (added to rotate working pool): {nfr}  ids={[p['id'] for p in pool if p['fresh']]}")
    print(f"  working/rotated pool (non-frozen)  : {len(pool)-nf}")
    from collections import Counter
    print("  tiers:", dict(Counter(p['tier'] for p in pool)))


if __name__ == "__main__":
    main()
