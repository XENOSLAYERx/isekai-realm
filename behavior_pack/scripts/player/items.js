// Using items: weapons cast techniques, sigils cast slots, consumables heal and teach. Also upgrades and starting kit.
import { EquipmentSlot, ItemStack, world } from "@minecraft/server";
import { after, alive, guard, isPlayer, now, pick, up } from "../core/util.js";
import { WEAPONS, ARMOR, ACC, USE, RCODE } from "../data/gen_items.js";
import { cnt, sess, touch } from "../core/state.js";
import { buff, compute, giveMp, healP, maxHp, upg } from "../core/stats.js";
import * as st from "../core/status.js";
import * as fx from "../fx/fx.js";
import { technique } from "../combat/combat.js";
import { cast, learn, randomSkill, say } from "../skills/skills.js";
import { transform } from "../races/races.js";
import { count, give, inv, take } from "../core/items.js";
import { emit } from "../core/bus.js";
import { pay } from "./wallet.js";
import { MOBS } from "../data/gen_mobs.js";
import { has } from "../core/state.js";
const base = id => id.startsWith("isekai:") ? id.slice(7) : null;
const drink = (s, el) => { cnt(s, "potions"); const p = s.p; fx.el(p.dimension, el, "ring", up(p.location, .2), { s: 1 }); fx.p(p.dimension, "buff_up", p.location, { c: fx.EL[el] }); fx.snd(p.dimension, "potion", p.location, .7, 1); };
export const EFFECT = {
  health_potion: s => { drink(s, "healing"); healP(s, maxHp(s) * .35 * s.D.heal); }, mana_potion: s => { drink(s, "water"); giveMp(s, s.D.mp * .4); }, greater_potion: s => { drink(s, "light"); healP(s, maxHp(s) * .7 * s.D.heal); giveMp(s, s.D.mp * .7); },
  stamina_draught: s => { drink(s, "wind"); s.st = s.D.st; buff(s, { n: "Runner's Draught", mods: { stamr: .6 }, t: 600, c: "#9af0c0" }); }, antidote_salve: s => { drink(s, "light"); st.cleanse(s.p); },
  skill_scroll: s => { const id = randomSkill(s, null, "E"); if (!id) { say(s.p, "§7The scroll has nothing left to teach you yet."); give(s.p, "isekai:skill_scroll"); return; } fx.p(s.p.dimension, "sigil_evolve", up(s.p.location, .06), { s: 1.6, t: 1.4 }); learn(s, id); }, evolution_catalyst: s => { s.d.flags.catalyst = (s.d.flags.catalyst ?? 0) + 1; touch(s); say(s.p, "§dYour next evolution will overlook one unmet condition.", "skill_get"); },
};
export function init() {
  world.afterEvents.itemUse.subscribe(guard("itemUse", e => {
    const p = e.source, id = base(e.itemStack?.typeId ?? ""), s = isPlayer(p) && sess(p); if (!s?.D || !id || !alive(p)) return; if (!s.d.origin) { if (id === "status_book") emit("menu", s, "root"); return; } if (s.scene) return;
    if (WEAPONS[id]) { if (WEAPONS[id].type === "bow" || true) technique(p, p.isSneaking); return; } if (id.startsWith("sigil_")) { const i = Number(id.slice(6)) - 1 + (p.isSneaking ? 4 : 0), k = s.d.slots[i]; if (!k) { say(p, `§7Slot ${i + 1} is empty. Set it in your Grimoire.`); return; } cast(p, k); return; }
    if (id === "status_book") { if (p.isSneaking) transform(s); else emit("menu", s, "root"); return; } if (id === "recall_crystal") { emit("recall", s); return; } if (id === "reset_hourglass") { emit("menu", s, "reset"); return; } if (id === "boss_effigy") { emit("effigy", s); return; }
    if (id === "skill_scroll" || id === "evolution_catalyst") { if (take(p, "isekai:" + id, 1)) EFFECT[id](s); return; } if (ACC[id]) { equipAcc(s, id); return; }
  }));
  world.afterEvents.itemCompleteUse.subscribe(guard("itemDone", e => { const id = base(e.itemStack?.typeId ?? ""), s = sess(e.source); if (s?.D && id && EFFECT[id] && !["skill_scroll", "evolution_catalyst"].includes(id)) EFFECT[id](s); }));
}
/** Accessories live in the profile while worn; the item itself is consumed and handed back on removal. */
export function equipAcc(s, id, slot) { if (s.d.acc.includes(id)) { say(s.p, "§7You are already wearing one."); return false; } if (!take(s.p, "isekai:" + id, 1)) return false; const i = slot ?? (s.d.acc[0] === null ? 0 : s.d.acc[1] === null ? 1 : 0); const old = s.d.acc[i]; s.d.acc[i] = id; if (old) give(s.p, "isekai:" + old); compute(s); touch(s); s.msg = { t: `§a${ACC[id].name} equipped`, until: now() + 40 }; fx.ui(s.p, "equip", .7, 1); return true; }
export function removeAcc(s, i) { const o = s.d.acc[i]; if (!o) return false; s.d.acc[i] = null; give(s.p, "isekai:" + o); compute(s); touch(s); return true; }
export function giveKit(s) { const p = s.p; for (const id of ["status_book"]) if (!count(p, "isekai:" + id)) give(p, "isekai:" + id); if (!s.d.flags.kit) { s.d.flags.kit = 1; for (let i = 1; i <= 4; i++) give(p, "isekai:sigil_" + i); give(p, "isekai:health_potion", 3); give(p, "isekai:mana_potion", 3); give(p, "isekai:recall_crystal"); touch(s); } }
/** Weapon and armour upgrades: stored on the item itself, so they travel with it. */
export const UPMAX = 10; const UPM = [["iron_scrap", 4], ["iron_scrap", 8], ["steel_ingot", 3], ["steel_ingot", 6], ["mythril_ingot", 3], ["mythril_ingot", 6], ["orichalcum_ingot", 3], ["orichalcum_ingot", 6], ["dragon_scale", 6], ["world_shard", 1]];
export function upgradeInfo(s) { const eq = s.p.getComponent("minecraft:equippable"), it = eq?.getEquipment(EquipmentSlot.Mainhand), id = base(it?.typeId ?? ""); if (!it || !(WEAPONS[id] || ARMOR[id])) return null; const u = upg(it), T = WEAPONS[id] ?? ARMOR[id]; if (u >= UPMAX) return { it, id, u, max: 1, T }; const [mat, n] = UPM[u], k = has(s, "dwarf") ? .75 : 1; return { it, id, u, T, mat, n: Math.max(1, Math.round(n * k)), gold: Math.round((40 + 60 * u * (1 + u * .4)) * k), odds: u < 5 ? 1 : 1 - (u - 4) * .1 }; }
export function doUpgrade(s) {
  const I = upgradeInfo(s); if (!I || I.max) return { ok: false, why: "Nothing to upgrade." }; if (count(s.p, "isekai:" + I.mat) < I.n) return { ok: false, why: "Missing materials." }; if (!pay(s, I.gold)) return { ok: false, why: "Not enough crowns." }; take(s.p, "isekai:" + I.mat, I.n);
  if (Math.random() > I.odds) { fx.snd(s.p.dimension, "upgrade_fail", s.p.location, .8, 1); return { ok: false, why: "The metal refused. The materials are spent; the item is unharmed.", spent: 1 }; }
  const it = I.it; it.setDynamicProperty("isk:up", I.u + 1); const l = describe(it, I.id, I.u + 1); it.setLore(l); it.nameTag = `§r§${RCODE[I.T.rar] ?? "f"}${I.T.name} +${I.u + 1}`; s.p.getComponent("minecraft:equippable").setEquipment(EquipmentSlot.Mainhand, it); cnt(s, "upgrades"); compute(s); fx.snd(s.p.dimension, "upgrade", s.p.location, .9, 1); fx.p(s.p.dimension, "hit_spark", up(s.p.location, 1.2), { s: 2, c: "#ffd84a" }); fx.p(s.p.dimension, "sigil_evolve", up(s.p.location, .06), { s: 1.2, t: 1 }); emit("upgrade", s, I.id, I.u + 1); return { ok: true, n: I.u + 1 };
}
export const describe = (it, id, u) => WEAPONS[id] ? [`§r§7Attack §f${(WEAPONS[id].dmg * (1 + u * .06)).toFixed(1)}`, `§r§7Upgrade §e+${u}`] : [`§r§7Upgrade §e+${u}`];
void [ItemStack, USE, MOBS, pick, after, inv];
