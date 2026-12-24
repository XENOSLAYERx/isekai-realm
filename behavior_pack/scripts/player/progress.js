// Experience, levels, rewards, bestiary, titles. Rewards are credited exactly once per defeated creature.
import { ItemStack, world } from "@minecraft/server";
import { after, alive, chance, clamp, dist, irnd, isPlayer, now, pick, short, up } from "../core/util.js";
import * as fx from "../fx/fx.js";
import { MOBS } from "../data/gen_mobs.js";
import { WEAPONS, ACC } from "../data/gen_items.js";
import { TITLES } from "../data/titles.js";
import { RACES } from "../data/races.js";
import { all, cnt, sess, touch } from "../core/state.js";
import { compute, healP, xpNeed } from "../core/stats.js";
import { famOf, info, isBoss, isElite, isNight, level } from "../core/damage.js";
import { emit, on } from "../core/bus.js";
import { gold, awardFx } from "./wallet.js";
import { give, giveStack } from "../core/items.js";
import { colOf, nameOf } from "../data/names.js";
import { sameParty } from "../combat/targets.js";
export const CAP = 100, SP_PER = 3;
export const mobXp = lv => 6 + 2.2 * Math.pow(lv, 1.25);
export function addXp(s, v, quiet) {
  const d = s.d; if (!d.origin || d.lvl >= CAP) return 0; const g = Math.max(1, Math.round(v * (s.D?.exp ?? 1))); d.xp += g; s.xpT = now(); s.xpG = (now() - (s.xpS ?? 0) < 60 ? s.xpG ?? 0 : 0) + g; s.xpS = now(); let n = 0;
  while (d.lvl < CAP && d.xp >= xpNeed(d.lvl)) { d.xp -= xpNeed(d.lvl); d.lvl++; d.sp += SP_PER; n++; } if (d.lvl >= CAP) d.xp = 0; touch(s);
  if (n) { compute(s); healP(s, 999); s.mp = s.D.mp; const p = s.p; if (!quiet) { fx.p(p.dimension, "levelup", p.location, { c: RACES[d.race].c }, "form"); fx.p(p.dimension, "sigil_hero", up(p.location, .05), { s: 1.6, t: 1.2, c: RACES[d.race].c }, "cosmetic"); fx.ui(p, "levelup", .9, 1); } p.sendMessage(`§8[§bVoice of the World§8] §fLevel §e${d.lvl}§f reached. §7+${SP_PER * n} attribute points.`); s.msg = { t: `§eLevel ${d.lvl}!`, until: now() + 50 }; emit("level", s, n); titles(s); } return g;
}
export function titles(s) {
  for (const id in TITLES) { if (s.d.titles.includes(id)) continue; const T = TITLES[id]; if (T.o && s.d.origin !== T.o) continue; let ok = true; for (const k in T.need) { const v = T.need[k]; if (k === "flag" ? !s.d.flags[v] : k === "level" ? s.d.lvl < v : (s.d.cnt[k] ?? 0) < v) { ok = false; break; } } if (!ok) continue; s.d.titles.push(id); touch(s); s.p.sendMessage(`§8[§6Title§8] §f${T.n} §7- ${T.d}`); fx.ui(s.p, "title", .7, 1); if (!s.d.title) { s.d.title = id; compute(s); } emit("title", s, id); }
}
const UNIQ = { goblin_king: "crownsplitter", slime_sovereign: "sovereign_ladle", spirit_fox: "foxfire_fang", elder_lich: "gravecaller", ancient_colossus: "colossus_heart", fallen_seraph: "dawnless", demon_lord: "hellbrand", crimson_dragon: "ignivar_wing", void_eye: "worldeye" };
const TIERLV = [["iron", 1], ["steel", 10], ["mythril", 24], ["sunsteel", 38], ["dragon", 54], ["void", 72]];
export const tierFor = lv => TIERLV.filter(t => lv >= t[1] - 3).at(-1)[0]; const ACCD = Object.keys(ACC).filter(k => k !== "crown_of_two_worlds"); const RW = { common: 40, uncommon: 24, rare: 12, epic: 5, legendary: 1.5 };
export function randomAcc(lv) { const l = ACCD.filter(k => ({ common: 1, uncommon: 5, rare: 14, epic: 28, legendary: 48 })[ACC[k].rar] <= lv); let t = l.reduce((a, k) => a + (RW[ACC[k].rar] ?? 1), 0) * Math.random(); for (const k of l) { t -= RW[ACC[k].rar] ?? 1; if (t <= 0) return k; } return l[0]; }
export function randomWeapon(lv, ty) { const t = tierFor(lv), l = Object.keys(WEAPONS).filter(k => WEAPONS[k].tier === t && !WEAPONS[k].art && (!ty || WEAPONS[k].type === ty)); return pick(l); }
function reward(s, t, m, D, share, solo) {
  const p = s.p, lv = m?.lv ?? D?.L ?? 1, id = short(t.typeId), gap = clamp(1 + (lv - s.d.lvl) * .04, .15, 1.5), minion = m?.minion ? .2 : 1;
  addXp(s, mobXp(lv) * (D?.xp ?? 1) * gap * share * minion); if (!m?.minion && D) gold(s, (1 + lv * .32) * (D.gold ?? 1) * share * (.8 + Math.random() * .4));
  cnt(s, "kill"); for (const f of famOf(t)) cnt(s, "kill_" + f); const b = (s.d.best[id] ??= { k: 0 }); b.k++; if (b.k === 1) { cnt(s, "species"); s.msg = { t: `§bBestiary: ${D?.name ?? nameOf(t.typeId)}`, until: now() + 40 }; }
  if (isNight(p.dimension)) cnt(s, "nightkill"); else cnt(s, "sunkill"); if (storm) cnt(s, "stormkill"); if (isElite(t) && !m?.minion && chance(.05 + (s.D?.drop ?? 0) * .3)) { const a = randomAcc(lv); drop(s, "isekai:" + a); } else if (isElite(t) && chance(.05)) drop(s, "isekai:" + randomWeapon(lv)); if (isElite(t) && chance(.03)) drop(s, "isekai:skill_scroll"); void solo;
}
function drop(s, id, n = 1) { give(s.p, id, n); s.p.sendMessage(`§8[§aLoot§8] ${colOf(id)}${nameOf(id)}${n > 1 ? " x" + n : ""}`); awardFx(s, id); }
function bossDown(t, m, D) {
  const id = short(t.typeId), tot = [...m.contrib.values()].reduce((a, b) => a + b, 0) || 1, dim = t.dimension, pos = { ...t.location }; fx.p(dim, "sigil_boss", up(pos, .06), { s: 5, t: 3 }, "form"); fx.p(dim, "sigil_boss_rise", up(pos, .1), { s: 4, t: 1.4 }, "form"); fx.snd(dim, "boss_down", pos, 1, 1); fx.shake(dim, pos, 40, .5, 1.2); const names = [];
  for (const [pid, v] of m.contrib) { const p = world.getEntity(pid), s = p && sess(p); if (!s?.D || v / tot < .03 || p.dimension.id !== dim.id || dist(p.location, pos) > 80) continue; names.push(p.name); cnt(s, "boss"); cnt(s, "boss_" + id); if (D.boss.unique) drop(s, "isekai:" + D.boss.unique); drop(s, "isekai:champion_seal"); const w = UNIQ[id], f = s.d.flags, key = "pity_" + id; const ch = .25 + (f[key] ?? 0) * .25; if (!s.d.relic[w] && chance(ch)) { s.d.relic[w] = 1; f[key] = 0; drop(s, "isekai:" + w); p.onScreenDisplay.setTitle(`§6${WEAPONS[w].name}`, { subtitle: "§7A legendary artifact answers you", stayDuration: 70, fadeInDuration: 8, fadeOutDuration: 16 }); } else if (s.d.relic[w] && chance(.12)) drop(s, "isekai:" + w); else f[key] = (f[key] ?? 0) + 1; if (chance(.5)) drop(s, "isekai:" + randomAcc(m.lv)); if (chance(.35)) drop(s, "isekai:evolution_catalyst"); emit("bossKill", s, id, m); touch(s); fx.fade(p, "#ffffff", .05, .05, .5); }
  if (names.length) world.sendMessage(`§8[§bVoice of the World§8] §e${D.name} §7has fallen to §f${names.join("§7, §f")}§7.`);
}
let storm = false;
export function init() {
  world.afterEvents.weatherChange.subscribe(e => { if (/overworld/.test(e.dimension)) storm = String(e.newWeather) === "Thunder"; });
  on("dealt", (c, v) => { const m = info(c.t); if (m?.contrib) m.contrib.set(c.p.id, (m.contrib.get(c.p.id) ?? 0) + v); const pid = c.p.id; if (m && c.s.party) void pid; }, "contrib");
  on("kill", (p, t) => {
    const s = sess(p); if (!s?.D || !s.d.origin || isPlayer(t)) return; const m = info(t), D = MOBS[short(t.typeId)]; if (D?.ally || t.typeId.startsWith("isekai:npc")) return; if (m) { if (m.paid) return; m.paid = 1; } const who = [s]; for (const q of all()) if (q !== s && q.D && alive(q.p) && q.p.dimension.id === t.dimension.id && dist(q.p.location, t.location) < 48 && (sameParty(p, q.p) || (m?.contrib?.get(q.p.id) ?? 0) > 0)) who.push(q);
    for (const q of who) { reward(q, t, m, D, who.length > 1 ? .8 : 1, who.length === 1); emit("slain", q, t, m, D); } if (D?.boss && m && !m.minion) bossDown(t, m, D);
  }, "reward");
  for (const e of ["bossKill", "parry", "perfect", "fusion", "evolved", "uqEvolve", "questDone", "form", "neardeath"]) on(e, s => after(30, () => { if (s.p.isValid) titles(s); }, "titles")); on("slain", s => { if ((s.d.cnt.kill ?? 0) % 10 === 0) titles(s); });
}
void [ItemStack, irnd, giveStack, level];
