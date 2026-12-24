"""Items: single source of truth for weapons, armor, accessories, consumables, materials, blocks and recipes."""
RAR = ['common', 'uncommon', 'rare', 'epic', 'legendary', 'mythic', 'divine', 'transcendent']
RCOL = dict(common='#c8ccd4', uncommon='#6fe07a', rare='#5aa8ff', epic='#c07aff', legendary='#ffb52e', mythic='#ff4a6a', divine='#fff2a0', transcendent='#7afff0')
RCODE = dict(common='7', uncommon='a', rare='9', epic='5', legendary='6', mythic='c', divine='e', transcendent='b')
VRAR = dict(common='common', uncommon='uncommon', rare='rare', epic='epic', legendary='epic', mythic='epic', divine='epic', transcendent='epic')
# type: display, damage mult, durability mult, technique id, crit bonus, hits needed text
WTYPES = dict(sword=('Longsword', 1., 1.), greatsword=('Greatsword', 1.45, 1.2), dagger=('Dagger', .72, .8), spear=('Spear', .95, 1.), bow=('Bow', .8, .9), staff=('Staff', .6, .9), scythe=('Scythe', 1.2, 1.), tome=('Grimoire', .5, .8))
# tier: display, rarity, base damage, durability, blade, trim, grip, glow, material item, min level
TIERS = dict(
 iron=('Wayfarer', 'common', 6, 320, '#aeb6c0', '#6c7480', '#6a4528', None, 'iron_scrap', 1),
 steel=('Guildforged', 'uncommon', 8, 620, '#c6d4e6', '#d8a43a', '#3a4a6a', None, 'steel_ingot', 8),
 mythril=('Mythril', 'rare', 10.5, 980, '#8fe0e8', '#e8f4ff', '#2c5a78', '#5af0ff', 'mythril_ingot', 18),
 sunsteel=('Sunforged', 'epic', 13.5, 1500, '#ffb04a', '#fff0c0', '#8a2a1c', '#ffd23a', 'orichalcum_ingot', 30),
 dragon=('Wyrmfang', 'legendary', 17, 2200, '#c8323a', '#2a1c24', '#4a1420', '#ff6a2a', 'dragon_scale', 45),
 void=('Voidtouched', 'mythic', 21, 3000, '#3a2a68', '#c86aff', '#140c24', '#c86aff', 'void_shard', 60))
W = {f'{t}_{w}': dict(name=f'{T[0]} {WT[0]}', type=w, tier=t, rar=T[1], dmg=round(T[2]*WT[1], 1), dur=int(T[3]*WT[2]), lvl=T[9], mat=T[8]) for t, T in TIERS.items() for w, WT in WTYPES.items()}
# legendary artifacts: boss relic + materials. art = passive/active id implemented in scripts/combat/artifacts.js
ART = dict(
 crownsplitter=('Crownsplitter', 'greatsword', 'legendary', 20, 20, '#7a8a4a', '#f0bc3c', '#7ed957', 'kings_crest', 'Slams crack the ground: every fourth hit sends out a stone shockwave.'),
 sovereign_ladle=('Royal Jelly Scepter', 'staff', 'legendary', 11, 25, '#a86aff', '#f0bc3c', '#ff7af0', 'sovereign_jelly', 'Killing blows drop a healing jelly for you and nearby allies.'),
 foxfire_fang=('Foxfire Fang', 'dagger', 'legendary', 14, 32, '#e8f4ff', '#d84a5a', '#8ad8ff', 'fox_bead', 'Critical hits launch homing foxfire.'),
 gravecaller=('Gravecaller', 'scythe', 'mythic', 24, 40, '#3a4a40', '#c8b884', '#6affa0', 'lich_phylactery', 'Slain foes have a chance to rise as Bound Skeletons.'),
 colossus_heart=('Orun-Tal\'s Reach', 'spear', 'mythic', 21, 45, '#8a9a6a', '#f0c04a', '#ffd24a', 'colossus_core', 'Charged thrusts pull enemies in before they land.'),
 dawnless=('Dawnless', 'sword', 'divine', 25, 52, '#1c1a2c', '#fff2c0', '#ff5a8a', 'seraph_plume', 'Alternates light and darkness: each switch explodes the opposite mark.'),
 hellbrand=('Azhkar\'s Hellbrand', 'greatsword', 'divine', 34, 60, '#3a1418', '#c8902a', '#ff5a1a', 'demon_sigil', 'Attacks ignite. Burning foes heal you when struck.'),
 ignivar_wing=('Ignivar\'s Wing', 'bow', 'divine', 24, 66, '#c8323a', '#2a1c24', '#ff8a2a', 'dragon_heart', 'Fully drawn shots become dragonfire lances.'),
 worldeye=('Codex of the Void Eye', 'tome', 'transcendent', 20, 75, '#241a44', '#c89a48', '#c86aff', 'void_iris', 'Spells have a chance to be cast twice.'),
 first_oath=('The First Oath', 'sword', 'transcendent', 34, 80, '#f4faff', '#e8c050', '#7afff0', None, 'Forged from two rival relics. Every tenth hit releases all stored damage.'))
for k, a in ART.items(): W[k] = dict(name=a[0], type=a[1], tier='artifact', rar=a[2], dmg=a[3], dur=4000, lvl=a[4], mat=a[8], art=k, lore=a[9])
# armor: display, rarity, protection (head, chest, legs, feet), durability, colours, bonus text (2pc, 4pc)
ARMOR = dict(
 ranger=('Pathfinder', 'uncommon', (2, 5, 4, 2), 240, dict(a='#4f6a38', b='#7a4c2c', t='#c8a45a', c='#3c5229'), 'thick_hide', 6, 'Agility +4', 'Dashes cost 40% less stamina and grant 1.5s of haste.'),
 guild=('Guild Knight', 'rare', (3, 7, 6, 3), 420, dict(a='#aebaca', b='#2f5aa8', t='#dca63a', c='#2f5aa8'), 'steel_ingot', 14, 'Vitality +6', 'Perfect parries shield you for 20% of max health.'),
 archon=('Astral Archon', 'epic', (3, 7, 5, 3), 520, dict(a='#33458c', b='#6a4ab8', t='#e8c86a', c='#33458c', g='#b07aff'), 'mythril_ingot', 28, 'Intellect +10', 'Every fifth spell is free and 30% stronger.'),
 wyrm=('Wyrmscale', 'legendary', (4, 9, 7, 4), 760, dict(a='#a82a34', b='#2a1c24', t='#ff8a3a', c='#6a1420', g='#ff6a2a'), 'dragon_scale', 45, 'Strength +12', 'Immune to burning. Finishers breathe dragonfire.'),
 abyss=('Abyssal Regalia', 'mythic', (5, 10, 8, 5), 980, dict(a='#241a3a', b='#120c20', t='#c86aff', c='#3a1a5a', g='#c86aff'), 'void_shard', 60, 'All attributes +8', 'Fatal damage instead turns you to void for 3s (3 min cooldown).'))
APIECE = dict(helmet=('Helm', 'slot.armor.head', 0, .8), chestplate=('Cuirass', 'slot.armor.chest', 1, 1.2), leggings=('Legguards', 'slot.armor.legs', 2, 1.1), boots=('Greaves', 'slot.armor.feet', 3, .95))
A = {f'{s}_{p}': dict(name=f'{S[0]} {P[0]}', set=s, piece=p, slot=P[1], prot=S[2][P[2]], dur=int(S[3]*P[3]), rar=S[1], lvl=S[6], mat=S[5]) for s, S in ARMOR.items() for p, P in APIECE.items()}
# accessories: equipped from the Equipment menu (2 slots). st = stat bonuses, fx = passive id
ACC = dict(
 copper_charm=('Copper Charm', 'common', dict(luk=2), None, 'Warm to the touch. Slightly lucky.'),
 captains_ring=('Captain\'s Signet', 'uncommon', dict(str=3, luk=2), 'gold', '+15% crowns from fallen foes.'),
 windstep_anklet=('Windstep Anklet', 'uncommon', dict(agi=5), 'stam', 'Stamina recovers 25% faster.'),
 band_of_embers=('Band of Embers', 'rare', dict(int=4, str=2), 'fire', 'Fire skills +15%.'),
 frostbound_ring=('Frostbound Ring', 'rare', dict(int=4, vit=2), 'ice', 'Ice and water skills +15%.'),
 stormglass_earring=('Stormglass Earring', 'rare', dict(int=3, agi=3), 'lightning', 'Lightning and wind skills +15%.'),
 vampiric_locket=('Vampiric Locket', 'epic', dict(str=6), 'leech', 'Heal for 4% of damage dealt.'),
 sages_monocle=('Sage\'s Monocle', 'epic', dict(int=8, wis=4), 'cdr', 'Cooldowns recover 10% faster.'),
 guardian_idol=('Guardian Idol', 'epic', dict(vit=10), 'guard', 'Guarding blocks 15% more damage.'),
 soulbound_pendant=('Soulbound Pendant', 'legendary', dict(wis=12, int=6), 'mana', 'Defeating foes restores 6% mana.'),
 crown_of_two_worlds=('Crown of Two Worlds', 'divine', dict(str=8, agi=8, vit=8, int=8, wis=8, luk=8), 'worlds', 'Experience +15%. Hums when another otherworlder is near.'))
# use-items: effect id implemented in scripts/player/consumables.js
USE = dict(
 health_potion=('Crimson Tonic', 'common', 'Restores 35% health.', 16), mana_potion=('Azure Tonic', 'common', 'Restores 40% mana.', 16), greater_potion=('Hero\'s Elixir', 'rare', 'Restores 70% health and mana.', 16), stamina_draught=('Runner\'s Draught', 'common', 'Refills stamina and speeds recovery for 30s.', 16),
 antidote_salve=('Purifying Salve', 'uncommon', 'Cleanses harmful effects.', 16), skill_scroll=('Skill Scroll', 'rare', 'Teaches a random skill you can use.', 16), evolution_catalyst=('Evolution Catalyst', 'epic', 'Counts toward racial evolution when consumed.', 16), reset_hourglass=('Hourglass of Return', 'legendary', 'Begins a new life. Asks twice.', 1),
 recall_crystal=('Recall Crystal', 'uncommon', 'Returns you to your last guild hall after 5s.', 16), status_book=('Grimoire of Self', 'rare', 'Opens your status window.', 1), sigil_1=('Skill Sigil I', 'uncommon', 'Casts the skill in slot 1. Hold sneak for slot 5.', 1), sigil_2=('Skill Sigil II', 'uncommon', 'Casts the skill in slot 2. Hold sneak for slot 6.', 1), sigil_3=('Skill Sigil III', 'uncommon', 'Casts the skill in slot 3. Hold sneak for slot 7.', 1), sigil_4=('Skill Sigil IV', 'uncommon', 'Casts the skill in slot 4. Hold sneak for slot 8.', 1),
 boss_effigy=('Challenge Effigy', 'epic', 'Calls a regional boss to where you stand.', 4))
MAT = dict(goblin_ear=('Goblin Ear', 0, 6), slime_core=('Slime Core', 0, 7), crude_hide=('Crude Hide', 0, 3), iron_scrap=('Iron Scrap', 0, 2), beast_fang=('Beast Fang', 0, 7), horn_shard=('Rabbit Horn', 0, 5), bone_dust=('Bone Dust', 0, 3), thick_hide=('Thick Hide', 1, 12), orc_tusk=('Orc Tusk', 1, 14), cursed_bone=('Cursed Bone', 1, 14), grave_moss=('Grave Moss', 0, 8), ectoplasm=('Ectoplasm', 1, 16), spirit_essence=('Spirit Essence', 1, 18), thunder_bristle=('Thunder Bristle', 1, 16), treant_bark=('Heartwood Bark', 1, 15), storm_feather=('Storm Feather', 1, 18), reptile_scale=('Reptile Scale', 1, 14), petrified_eye=('Petrifying Eye', 2, 40), troll_blood=('Troll Blood', 2, 34), mimic_tooth=('Mimic Tooth', 2, 45), infernal_ember=('Infernal Ember', 1, 20), demon_horn=('Demon Horn', 2, 42), soul_shard=('Soul Shard', 2, 48), mana_crystal=('Mana Crystal', 1, 15), rune_fragment=('Rune Fragment', 1, 18), golem_core=('Golem Core', 2, 60), ancient_gear=('Ancient Gear', 2, 38), dragon_scale=('Dragon Scale', 3, 120), void_shard=('Void Shard', 4, 180), champion_seal=('Champion\'s Seal', 2, 60), stolen_ledger=('Stolen Ledger', 1, 25), veil_writ=('Veil Writ', 2, 50),
 steel_ingot=('Steel Ingot', 1, 16), mythril_ore=('Raw Mythril', 2, 30), mythril_ingot=('Mythril Ingot', 2, 45), orichalcum_ore=('Raw Orichalcum', 3, 70), orichalcum_ingot=('Orichalcum Ingot', 3, 110),
 kings_crest=('Grakkul\'s Crest', 4, 400), sovereign_jelly=('Sovereign Jelly', 4, 450), fox_bead=('Nine-Tail Bead', 4, 550), lich_phylactery=('Vael-Morrow\'s Phylactery', 5, 700), colossus_core=('Colossus Core', 5, 800), seraph_plume=('Fallen Seraph Plume', 5, 900), demon_sigil=('Sigil of Azhkar', 6, 1200), dragon_heart=('Ignivar\'s Heart', 6, 1500), void_iris=('Iris of the Void Eye', 7, 2000), escort_letter=('Sealed Letter', 1, 1), world_shard=('Shard of Another World', 3, 0))
ALL = {**{k: 'weapon' for k in W}, **{k: 'armor' for k in A}, **{k: 'acc' for k in ACC}, **{k: 'use' for k in USE}, **{k: 'mat' for k in MAT}}
# recipes: pattern -> generated per weapon type; m = tier material
PAT = dict(sword=[' m ', ' m ', ' s '], greatsword=['mmm', 'mmm', ' s '], dagger=['m ', 's '], spear=['  m', ' s ', 's  '], bow=[' mt', 'm t', ' mt'], staff=[' cm', ' sc', 's  '], scythe=['mmm', ' sm', ' s '], tome=['mcm', 'cbc', 'mcm'])
APAT = dict(helmet=['mmm', 'm m'], chestplate=['m m', 'mmm', 'mmm'], leggings=['mmm', 'm m', 'm m'], boots=['m m', 'm m'])
SHAPED = [  # result, count, pattern, key
 ('status_book', 1, [' p ', 'pbp', ' p '], dict(p='mana_crystal', b='minecraft:book')),
 ('health_potion', 2, [' h ', 'mgm', ' b '], dict(h='slime_core', m='minecraft:sweet_berries', g='minecraft:glass_bottle', b='bone_dust')), ('mana_potion', 2, [' h ', 'mgm', ' b '], dict(h='mana_crystal', m='minecraft:glow_berries', g='minecraft:glass_bottle', b='bone_dust')),
 ('stamina_draught', 2, ['h', 's', 'g'], dict(h='horn_shard', s='minecraft:sugar', g='minecraft:glass_bottle')), ('greater_potion', 2, ['ts', 'hm'], dict(t='troll_blood', s='spirit_essence', h='health_potion', m='mana_potion')), ('antidote_salve', 2, ['gm', 'eb'], dict(g='grave_moss', m='minecraft:honey_bottle', e='spirit_essence', b='minecraft:bowl')),
 ('skill_scroll', 1, ['rpr', 'psp', 'rpr'], dict(r='rune_fragment', p='minecraft:paper', s='soul_shard')), ('evolution_catalyst', 1, ['sds', 'dgd', 'sds'], dict(s='soul_shard', d='mana_crystal', g='golem_core')), ('recall_crystal', 2, [' m ', 'mem', ' m '], dict(m='mana_crystal', e='minecraft:ender_pearl')), ('boss_effigy', 1, ['csc', 'sgs', 'csc'], dict(c='champion_seal', s='soul_shard', g='golem_core')),
 ('reset_hourglass', 1, ['gsg', ' v ', 'gsg'], dict(g='minecraft:gold_block', s='soul_shard', v='world_shard')),
 ('windstep_anklet', 1, ['fsf', 's s', 'fsf'], dict(f='storm_feather', s='steel_ingot')), ('band_of_embers', 1, [' e ', 'm m', ' m '], dict(e='infernal_ember', m='mythril_ingot')), ('frostbound_ring', 1, [' e ', 'm m', ' m '], dict(e='petrified_eye', m='mythril_ingot')), ('stormglass_earring', 1, ['b', 'g', 'm'], dict(b='thunder_bristle', g='mana_crystal', m='mythril_ingot')),
 ('vampiric_locket', 1, ['ooo', 'o o', ' t '], dict(o='mythril_ingot', t='troll_blood')), ('sages_monocle', 1, ['oo ', 'og ', '  o'], dict(o='orichalcum_ingot', g='petrified_eye')), ('guardian_idol', 1, ['gog', 'oco', 'gog'], dict(g='ancient_gear', o='orichalcum_ingot', c='golem_core')), ('soulbound_pendant', 1, ['ooo', 'o o', ' s '], dict(o='orichalcum_ingot', s='fox_bead')), ('crown_of_two_worlds', 1, ['wdw', 'ooo'], dict(w='world_shard', d='demon_sigil', o='orichalcum_ingot')),
 ('first_oath', 1, [' v ', 'wdw', ' s '], dict(v='void_iris', w='world_shard', d='dawnless', s='hellbrand')), ('iron_scrap', 3, ['i'], dict(i='minecraft:iron_ingot')), ('steel_ingot', 1, ['ss', 'sc'], dict(s='iron_scrap', c='minecraft:coal'))]
SMELT = [('mythril_ore', 'mythril_ingot'), ('orichalcum_ore', 'orichalcum_ingot')]
