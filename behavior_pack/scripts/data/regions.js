// Every place in the world: what it is, where it belongs, how it feels. Geometry lives in data/sites.js (generated).
export const REGION = {
  aldermoor: { n: "Aldermoor", t: "The Kingdom of Oaths", c: "#e8c45a", race: ["human"], lv: [1, 12], fac: "crown", boss: null, d: "A walled capital of guild halls, bells and old promises. Its archmages are the ones who pull strangers out of other worlds." },
  lirathiel: { n: "Lirathiel", t: "The Singing Wood", c: "#8aff9a", race: ["elf"], lv: [8, 24], fac: "verdant", d: "The elves did not build a city here. They asked the oldest tree, and it agreed to be one." },
  grundhal: { n: "Grundhal", t: "The Hall Under Snow", c: "#ff9a4a", race: ["dwarf"], lv: [10, 28], fac: "forge", d: "A mountain with a front door. The forges have not been cold in nine hundred years." },
  rhauka: { n: "Rhauka", t: "The Free Packs", c: "#e8904a", race: ["beastkin", "oni", "werewolf"], lv: [6, 22], fac: "packs", d: "Beastkin, oni and werewolves share one fire. Disputes are settled in the ring, then forgotten over dinner." },
  velzareth: { n: "Velzareth", t: "The Crimson Court", c: "#ff4a6a", race: ["demon", "vampire"], lv: [18, 40], fac: "court", d: "Demon nobles and vampire houses, bound by contracts older than any kingdom. Politeness here is a weapon." },
  drakhaven: { n: "Drakhaven", t: "The Ember Roost", c: "#ffae3a", race: ["dragonborn"], lv: [24, 48], fac: "scale", d: "Dragonborn tend a living volcano and the eggs that sleep in it. They remember when dragons answered." },
  morrowmere: { n: "Morrowmere", t: "The Town That Stayed", c: "#8ad0ff", race: ["undead", "skeleton", "fallen_angel"], lv: [14, 34], fac: "stillborn", d: "The plague took everyone in one night. In the morning they got up and opened the shops." },
  oldenreach: { n: "Oldenreach", t: "The Archive in the Sand", c: "#6af0e0", race: ["automaton"], lv: [20, 44], fac: "archive", d: "A civilisation that filed itself away before it could fall. The automatons still keep its hours." },
  aetherreach: { n: "Aetherreach", t: "The Unfallen Isles", c: "#fff2a8", race: ["angel"], lv: [30, 55], fac: "choir", sky: 1, gate: "skywell", d: "Islands that never learned about falling. The Choir keeps its lamps lit for those who left." },
  umbraholt: { n: "Umbraholt", t: "The City Beneath", c: "#c88aff", race: ["dark_elf", "slime"], lv: [16, 36], fac: "umbral", deep: 1, gate: "deepgate", d: "Lantern light, giant mushrooms and an underground river. Nobody here asks what you left upstairs." },
  eidra: { n: "Eidra", t: "The Spirit Domain", c: "#ff9ad0", race: ["spirit", "fairy"], lv: [28, 50], fac: "hollow", dim: "isekai:spirit_domain", gate: "spirit_gate", d: "Where wishes go when nobody finishes them. The cherry trees bloom out of politeness." },
};
export const FACTION = {
  crown: { n: "The Crown of Aldermoor", like: ["human"], c: "§6" }, verdant: { n: "The Verdant Circle", like: ["elf", "fairy"], c: "§a" }, forge: { n: "The Forge Clans", like: ["dwarf"], c: "§6" }, packs: { n: "The Free Packs", like: ["beastkin", "oni", "werewolf"], c: "§e" },
  court: { n: "The Crimson Court", like: ["demon", "vampire"], c: "§c" }, scale: { n: "The Ember Roost", like: ["dragonborn"], c: "§6" }, stillborn: { n: "The Stillborn", like: ["undead", "skeleton", "fallen_angel"], c: "§b" }, archive: { n: "The Archive", like: ["automaton"], c: "§3" },
  choir: { n: "The Choir", like: ["angel"], c: "§f" }, umbral: { n: "The Umbral Houses", like: ["dark_elf", "slime"], c: "§5" }, hollow: { n: "The Hollow Court", like: ["spirit", "fairy"], c: "§d" }, guild: { n: "The Adventurers' Guild", like: [], c: "§b" }, veil: { n: "The Veil Inquisition", like: [], c: "§8" },
};
/** Which factions resent help given to another. */
export const RIVAL = { crown: "court", court: "crown", choir: "stillborn", stillborn: "choir", forge: "umbral", umbral: "forge", verdant: "packs", packs: "verdant", scale: "archive", archive: "scale" };
export const DUNGEON = {
  goblin_den: { n: "Goblin King's Den", boss: "goblin_king", lv: 12, tier: 1, c: "#9ad04a", d: "A warren that got ideas." }, slime_hollow: { n: "The Weeping Hollow", boss: "slime_sovereign", lv: 22, tier: 2, c: "#7ae0a0", d: "It is damp. It is listening. It is hungry." },
  crypt: { n: "Crypt of Vael-Morrow", boss: "elder_lich", lv: 34, tier: 3, c: "#6dffa0", d: "He died so that he could finish his notes." }, arcane_vault: { n: "The Sleeping Vault", boss: "ancient_colossus", lv: 42, tier: 3, c: "#ffb63a", d: "Oldenreach locked something in, or itself out." },
  infernal_pit: { n: "Azhkar's Descent", boss: "demon_lord", lv: 54, tier: 4, c: "#ff5a3a", d: "The stairs go down. The heat comes up." }, cinder_maw: { n: "The Cinder Maw", boss: "crimson_dragon", lv: 62, tier: 4, c: "#ff7a2a", d: "A mountain with something breathing in it." }, void_scar: { n: "The Void Scar", boss: "void_eye", lv: 70, tier: 4, c: "#b04aff", d: "The place where the sky was torn, seen from below." },
};
export const PLACE = {
  bandit_camp: { n: "Bandit Camp", tier: 1, c: "#e08a5a" }, goblin_camp: { n: "Goblin Camp", tier: 1, c: "#9ad04a" }, wayshrine: { n: "Wayshrine", c: "#8a9aff" }, ruined_tower: { n: "Ruined Watchtower", tier: 2, c: "#b8b8c8" }, skywell: { n: "The Skywell", c: "#fff2a8" }, deepgate: { n: "The Deepgate", c: "#c88aff" }, spirit_gate: { n: "The Torii of Unfinished Wishes", c: "#ff9ad0" }, threshold: { n: "The Threshold", c: "#8a9aff" },
};
export const NAMES = ["Hollow", "Bram", "Eldin", "Fen", "Garrow", "Hesper", "Isk", "Jory", "Kestrel", "Lorn", "Merrow", "Nettle", "Orrin", "Pike", "Quill", "Rook", "Sorrel", "Tarn", "Umber", "Vesper", "Wick", "Yarrow"];
// Planned landmarks: [type, distance from spawn, preferred biomes]. Directions are derived from the world seed.
export const PLAN = [
  ["aldermoor", 190, ["plains", "sunflower_plains", "meadow", "savanna"]], ["goblin_den", 430, ["forest", "plains", "birch_forest", "taiga"]], ["rhauka", 640, ["savanna", "forest", "taiga", "plains"]], ["lirathiel", 720, ["flower_forest", "forest", "birch_forest", "cherry_grove", "jungle"]], ["slime_hollow", 760, ["swampland", "mangrove_swamp", "jungle", "forest"]],
  ["grundhal", 860, ["cold_taiga", "ice_plains", "extreme_hills", "taiga", "meadow"]], ["deepgate", 940, ["roofed_forest", "taiga", "forest"]], ["morrowmere", 980, ["roofed_forest", "swampland", "pale_garden", "taiga"]], ["crypt", 1040, ["roofed_forest", "plains", "taiga", "forest"]], ["skywell", 1080, ["meadow", "cherry_grove", "plains", "extreme_hills"]],
  ["oldenreach", 1160, ["desert", "mesa", "savanna"]], ["velzareth", 1220, ["mesa", "roofed_forest", "desert", "savanna", "plains"]], ["arcane_vault", 1300, ["desert", "mesa", "savanna", "plains"]], ["spirit_gate", 1340, ["cherry_grove", "flower_forest", "bamboo_jungle", "forest"]], ["drakhaven", 1460, ["mesa", "savanna_plateau", "extreme_hills", "stony_peaks", "savanna"]], ["infernal_pit", 1560, ["mesa", "desert", "savanna", "plains"]], ["cinder_maw", 1720, ["extreme_hills", "stony_peaks", "savanna", "plains"]], ["void_scar", 1900, ["ice_plains", "roofed_forest", "plains", "taiga"]],
];
export const placeOf = t => REGION[t] ?? DUNGEON[t] ?? PLACE[t];
