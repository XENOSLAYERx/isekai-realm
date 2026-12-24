// Story text and choices for both beginnings.
export const DEATHS = [
  { t: "Pushing a stranger out of the road", v: "You remember headlights, and somebody else's hand letting go of yours. They lived. You are almost sure they lived.", st: { vit: 1, luk: 1 }, f: "d_hero" },
  { t: "At a desk, at four in the morning", v: "You remember a spreadsheet, a cold coffee, and thinking: I will just rest my eyes. It was a very long shift.", st: { int: 1, wis: 1 }, f: "d_work" },
  { t: "In a hospital bed, by the window", v: "You remember counting birds. On the last day there were eleven, and you decided that was enough.", st: { wis: 2 }, f: "d_ill" },
  { t: "Doing something extremely stupid", v: "You remember saying 'watch this'. You remember that they did, in fact, watch.", st: { agi: 1, luk: 1 }, f: "d_fool" },
  { t: "I don't remember. I don't want to.", v: "The Keeper nods as though that, too, were an answer. Something in the dark closes gently, like a book.", st: { str: 1, vit: 1 }, f: "d_none" },
];
export const BG = {
  hunter: { n: "Raised by hunters", d: "You could read tracks before letters.", st: { agi: 2, str: 1 }, sk: "swift_feet", w: "iron_bow", it: [["crude_hide", 6]], i: "el_wind" },
  smith: { n: "Raised at the forge", d: "Your first toy was a warm nail.", st: { str: 2, vit: 1 }, sk: "tough_skin", w: "iron_greatsword", it: [["iron_scrap", 10]], i: "m_forge" },
  temple: { n: "Ward of the temple", d: "They taught you to listen, then to answer.", st: { wis: 2, vit: 1 }, sk: "heal", w: "iron_staff", it: [["greater_potion", 1]], i: "el_healing" },
  noble: { n: "A minor noble's child", d: "Tutors, fencing, and dinners with knives of several kinds.", st: { int: 1, luk: 1, agi: 1 }, sk: "keen_eye", w: "iron_sword", gold: 200, rep: 8, i: "m_coin" },
  street: { n: "Nobody's child", d: "You owned one spoon and you stole that.", st: { agi: 1, luk: 2 }, sk: "treasure_nose", w: "iron_dagger", it: [["copper_charm", 1]], i: "m_shield" },
  scholar: { n: "Raised among books", d: "The other children had friends. You had footnotes.", st: { int: 2, wis: 1 }, sk: "arcane_mind", w: "iron_tome", it: [["skill_scroll", 1]], i: "m_magic" },
};
// Three short memories for players who choose to live their childhood.
export const YEARS = [
  { y: "Age five", q: "Lightning strikes the tree outside. Everyone runs in. You...", o: [["Go out to touch the burnt bark", { st: { str: 1, int: 1 }, r: "It is still warm. For a week, sparks follow your fingers and nobody believes you.", sk: "mana_sense" }], ["Count the seconds until the thunder", { st: { wis: 1, int: 1 }, r: "You are right to within a heartbeat. You will always be right about storms.", }], ["Hold your little brother's hand", { st: { vit: 1, wis: 1 }, r: "He stops crying first. You learn that being brave for two is easier than for one.", rep: 4 }]] },
  { y: "Age ten", q: "A wounded wolf is lying in the ditch behind the house. It bares its teeth.", o: [["Bring it water and wait", { st: { wis: 1, luk: 1 }, r: "It takes nine days. On the tenth it is gone, and there is a rabbit on your doorstep.", f: "wolf" }], ["End its pain quickly", { st: { str: 2 }, r: "You do it properly, and you do not look away. You bury it yourself." }], ["Fetch the village healer", { st: { int: 1, vit: 1 }, r: "The healer sighs, rolls up her sleeves, and teaches you to stitch.", it: [["antidote_salve", 2]] }]] },
  { y: "Age fifteen", q: "You dream of a city of glass and moving lights, and wake up knowing its name.", o: [["Write everything down", { st: { int: 2 }, r: "Four notebooks. Half of it is nonsense. The other half is arithmetic nobody here has invented yet." }], ["Tell the person you trust most", { st: { luk: 1, vit: 1 }, r: "They are quiet for a long while. Then: 'Were you happy there?' It is a better question than yours.", rep: 6 }], ["Train until you stop dreaming", { st: { agi: 1, str: 1 }, r: "You never stop dreaming. You do, however, become very hard to hit.", it: [["stamina_draught", 2]] }]] },
];
export const HOMECOMING = {
  human: "The bells of Aldermoor ring the hour. Nobody looks up; they have always rung. Today you hear them.", elf: "The oldest tree in Lirathiel leans, very slightly, in your direction. The elders pretend not to notice.", dark_elf: "Lanterns sway over the black river. Your matriarch looks you over once and says: 'Finally. You woke up.'", dwarf: "The forge-horn sounds the first shift. Someone presses a hammer into your hand as if you had asked.",
  beastkin: "Smoke, laughter, someone losing a wrestling match. Rhauka smells like home, in detail.", demon: "The Court's red windows burn all day. Your house's contract has a new line at the bottom. It is your name.", vampire: "You wake at dusk, perfectly rested, and remember being afraid of the dark. It seems very funny now.", oni: "Your horns ache the way they do before a storm, or a feast. In Rhauka it is usually both.",
  dragonkin: "Heat rolls off the crater like breath. Somewhere below, an egg turns over in its sleep.", slime: "You were very small and very wet in a very deep cave. The Umbral Houses found you, and then you found words.", angel: "The lamps of Aetherreach are lit for those who left. You check. Yours is not among them. Not yet.", fallen_angel: "You landed badly. The people of Morrowmere brought you soup and asked no questions, being dead and polite.",
  spirit: "A shrine bell rings with nobody near it. You realise, slowly, that you are the one ringing.", skeleton: "You sit up. The gravedigger tips his hat, hands you a shovel and says the town is hiring.", lich: "You finish the sentence you began before you died. It takes a moment to notice the pen is held by bone.", fairy: "You were a wish someone almost finished. In Eidra, that counts as a birthday.",
  werewolf: "The moon sets. You find your clothes, your name, and half a deer. In Rhauka someone waves good morning.", automaton: "OLDENREACH. HOUR 26,297,112. UNIT RESUMES. You did not write that line. You remember a childhood.",
};
export const ANSWERS = [
  { t: "Where am I?", r: "In Aldermoor, in the hall where we ask for help when nobody else is left to ask. You may be angry. The last one was.", st: { wis: 1 } },
  { t: "Send me back.", r: "The king does not look away. 'We do not know how. That is the first true thing I will tell you, and I am ashamed of it.'", st: { str: 1 }, f: "wanted_home" },
  { t: "What do you need me to do?", r: "The archmage lets out a breath she has been holding for three days. 'Stay alive, first. Then we will talk about the rest.'", st: { vit: 1 }, rep: 5 },
  { t: "Do I get a sword?", r: "A guard laughs, and is glared at. 'It is a fair question,' says the king. 'Yes. You get a sword.'", st: { luk: 1 } },
];
export const ARMS = [["iron_sword", "Longsword - balanced, best parry window"], ["iron_greatsword", "Greatsword - slow, wide, breaks guards"], ["iron_dagger", "Daggers - fastest, critical hits"], ["iron_spear", "Spear - reach and piercing"], ["iron_bow", "Bow - fight from afar"], ["iron_staff", "Staff - strongest spells"], ["iron_scythe", "Scythe - crowds and drain"], ["iron_tome", "Grimoire - quick casting"]];
