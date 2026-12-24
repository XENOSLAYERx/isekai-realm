// Casting pipeline: requirements, cost, cooldown, wind-up, mastery, evolution, fusion and learning.
import { aim } from "../combat/targets.js";
import { after, alive, chance, clamp, now, pick, roman, up, yawOf } from "../core/util.js";
import * as fx from "../fx/fx.js";
import { SK, RAR, FUSIONS, LEARN } from "../data/skills.js";
import { UQ } from "../data/uniques.js";
import { RACES } from "../data/races.js";
import { cnt, has, sess, touch, uq } from "../core/state.js";
import { compute, power, setOf, healP } from "../core/stats.js";
import * as st from "../core/status.js";
import { emit, on } from "../core/bus.js";
import { run, setUq, safeTp } from "./ops.js";
import { hpOf } from "../core/util.js";
setUq(C => UQ[C.s.d.uq.id].c);
export const MAXM = 10; export const mNeed = l => Math.round(45 * Math.pow(l, 1.3));
export const lvlOf = (s, id) => { const k = SK[id]; if (k.uq) return clamp(1 + Math.floor((s.d.uq?.m ?? 0) / 40), 1, 10); if (k.wt) return clamp(1 + Math.floor((s.d.cnt["wt_" + k.id] ?? 0) / 40), 1, 10); if (k.form) return clamp(1 + s.d.forms.length, 1, 10); return s.d.skills[id]?.l ?? 1; };
export const owns = (s, id) => !!s.d.skills[id] || !!(SK[id]?.uq && s.d.uq?.id === SK[id].uq && (SK[id].lv ?? 1) <= s.d.lvl);
export const say = (p, t, snd = "ui_deny", pitch = 1) => { const s = sess(p); if (s) { s.msg = { t, until: now() + 30 }; } if (snd) fx.ui(p, snd, .6, pitch); };
/** Costs and cooldowns after every modifier. */
export function price(s, k) {
  let mp = k.mp ?? 0, cd = k.cd * 20; const L = lvlOf(s, k.id); mp *= 1 - .015 * (L - 1); if (k.el !== "physical" && k.el) { if (has(s, "beastkin")) mp *= 1.1; if (has(s, "werewolf")) mp *= 1.15; if (s.d.origin === "summoned" && !s.d.flags.theory) mp *= 1.2; if (s.d.origin === "reborn" && (RACES[s.d.race].mods["el." + k.el] ?? 0) > 0) mp *= .9; }
  if (uq(s, "spatial_weaver") && k.ops?.some(o => ["blink", "rush", "swap"].includes(o[0]))) { mp *= .6; cd *= .5; } cd *= 1 - s.D.cdr; if (k.r === "X" && has(s, "automaton", 2)) cd *= .6; return { mp: Math.round(mp), cd: Math.round(cd), hpc: k.hpc ?? 0, st: k.st ?? 0, gold: k.gold ?? 0 };
}
export const cdLeft = (s, id) => Math.max(0, (s.cd.get(id)?.end ?? 0) - now()); export const setCd = (s, id, t) => s.cd.set(id, { end: now() + t, t });
export function cast(p, id, o = {}) {
  const s = sess(p), k = SK[id]; if (!s?.D || !s.d.origin || s.scene || !k || k.k !== "a" || !alive(p)) return false; const n = now();
  if (!o.free) {
    if (!k.wt && !k.form && !owns(s, id)) return false; if (k.form && !s.form) { say(p, "§7Transform first."); return false; } if (st.get(p, "silence") && !k.mar) { say(p, "§dSilenced!"); return false; } if (st.incapable(p)) return false; if ((s.busy ?? 0) > n) return false;
    if ((k.lv ?? 1) > s.d.lvl) { say(p, `§7${k.n} needs level ${k.lv}.`); return false; } const c = cdLeft(s, id); if (c > 0) { say(p, `§7${k.n} ready in ${(c / 20).toFixed(1)}s`); return false; }
    const c2 = price(s, k); let free = false; s.casts = (s.casts ?? 0) + 1; if (k.el !== "physical" && !k.wt) { if (setOf(s, "archon") && s.casts % 5 === 0) { free = true; o.k = (o.k ?? 1) * 1.3; } if (uq(s, "arcane_architect") && s.casts % 3 === 0) free = true; if (has(s, "spirit", "h") && chance(.06)) { free = true; o.nocd = 1; } if (has(s, "lich", "h") && chance(.12)) o.nocd = 1; }
    if (!free && c2.mp > s.mp) { say(p, "§9Not enough mana."); s.casts--; return false; } if (c2.st > s.st) { say(p, "§eOut of stamina."); return false; } if (c2.gold > s.d.gold) { say(p, "§6Not enough crowns."); return false; }
    if (c2.hpc) { const h = hpOf(p); if (h.currentValue <= h.effectiveMax * c2.hpc + 1) { say(p, "§4Not enough blood to spare."); return false; } h.setCurrentValue(h.currentValue - h.effectiveMax * c2.hpc); }
    if (!free) s.mp -= c2.mp; s.st -= c2.st; if (c2.gold) { s.d.gold -= c2.gold; } if (!o.nocd) setCd(s, id, c2.cd);
  }
  if (p.isSneaking && k.sneak && !o.free) { emit("storage", s, k.store); return true; }
  const w = k.w ?? 0; s.busy = n + Math.max(3, w); s.combat = n; const col = k.uq ? UQ[k.uq].c : fx.EL[k.el] ?? "#ffffff"; if (k.an) fx.pa(p, k.an);
  if (!k.wt || w > 3) { const e = k.el === "physical" ? null : k.el; if (e) { if (w >= 3) fx.el(p.dimension, e, "circle", up(p.location, .06), { s: .9 + (RAR[k.r]?.[2] ?? 1) * .45, t: (w + 8) / 20, c: col }); if (w >= 6) fx.el(p.dimension, e, "charge", up(p.location, .2), { s: 1.3, t: w / 20 }); } if (k.r === "X" || k.r === "Q") { fx.p(p.dimension, "charge_glow", up(p.location, 1), { s: 1.4, t: Math.max(.3, w / 20), c: col }); if (k.uq) fx.p(p.dimension, "uq_" + k.uq, up(p.location, .05), { s: 1.6, t: 1.2 }); } }
  fx.snd(p.dimension, "cast_" + k.el, p.location, .8, k.r === "X" ? .75 : 1); if (w > 6) s.castHold = n + w;
  after(w, () => {
    if (!alive(p) || s.scene) return; if (st.incapable(p) && !o.free) { say(p, "§cInterrupted!"); return; } const lvl = lvlOf(s, id), a = aim(p, 22); let mul = (RAR[k.r]?.[2] ?? 1) * (1 + .05 * (lvl - 1)) * (o.k ?? 1); if (k.uq) mul *= [1, 1.3, 1.7][s.d.uq?.st ?? 0];
    if (s.d.origin === "summoned" && k.el !== "physical" && !k.uq && s.d.lvl < 20 && !s.d.flags.control && chance(.08)) { mul *= 1.45; s.msg = { t: "§dYour power surges out of control!", until: now() + 40 }; const h = hpOf(p); if (h && h.currentValue > 4) h.setCurrentValue(h.currentValue - 1.5); fx.p(p.dimension, "chaos_burst", up(p.location, 1), { s: 1 }); s.mp = Math.max(0, s.mp - 6); }
    const C = { p, s, sk: k, el: k.el, pow: power(s, k.mar) * mul * (o.pow ?? 1), dir: a.dir, eye: a.eye, a, lvl }; for (const h of PRE) h(C); run(C);
    if (s.par > 0 && !o.echo && !k.wt) { s.par--; after(7, () => { if (alive(p)) run({ ...C, a: aim(p, 22), pow: C.pow * .8 }); }, "parallel"); } else if (s.D.w?.art === "worldeye" && k.el !== "physical" && !o.echo && chance(.18)) after(8, () => { if (alive(p)) { fx.p(p.dimension, "space_circle", up(p.location, .1), { s: 2, t: .6 }); run({ ...C, a: aim(p, 22), pow: C.pow * .7 }); } }, "worldeye");
    if (!o.free) { gain(s, k, 10); if (!k.wt) { cnt(s, "casts"); if (k.el !== "physical") cnt(s, "cast_" + k.el); } emit("cast", s, k, C); if (!k.fus && k.el !== "physical" && !k.wt) fuse(s, k, C); }
  }, "cast"); return true;
}
const PRE = []; export const preCast = f => PRE.push(f);
/** Mastery. Unique arts feed the Unique Skill's own mastery instead. */
export function gain(s, k, x) {
  if (k.uq) { s.d.uq.m = (s.d.uq.m ?? 0) + 1; touch(s); return; } if (k.wt) { cnt(s, "wt_" + k.id); return; } const r = s.d.skills[k.id]; if (!r || r.l >= MAXM) return; r.x = (r.x ?? 0) + x * (uq(s, "great_sage") ? 1.5 : 1) * (k.sxp ?? 1);
  while (r.l < MAXM && r.x >= mNeed(r.l)) { r.x -= mNeed(r.l); r.l++; s.p.sendMessage(`§8[§bSkill§8] §f${k.n} §7reached mastery §b${roman(r.l)}`); fx.ui(s.p, "skill_up", .7, 1 + r.l * .03); if (r.l >= MAXM && k.evo) s.p.sendMessage(`§8[§dEvolution§8] §f${k.n} §7can evolve into §d${SK[k.evo].n}§7. Open Skills.`); if (k.k === "p") compute(s); } touch(s);
}
/** What still blocks an evolution; empty means ready. */
export function evoNeeds(s, id) { const k = SK[id], r = s.d.skills[id], o = []; if (!k?.evo || !r) return null; if (r.l < MAXM) o.push(`Mastery ${r.l}/${MAXM}`); for (const c in k.evq ?? {}) if ((s.d.cnt[c] ?? 0) < k.evq[c]) o.push(`${label(c)} ${Math.floor(s.d.cnt[c] ?? 0)}/${k.evq[c]}`); const E = SK[k.evo]; if ((E.lv ?? 1) > s.d.lvl) o.push(`Level ${s.d.lvl}/${E.lv}`); return o; }
export const label = c => LAB[c] ?? (c.startsWith("cast_") ? c.slice(5)[0].toUpperCase() + c.slice(6) + " spells cast" : c.startsWith("kill_") ? c.slice(5) + " defeated" : c.startsWith("boss_") ? "Bosses" : c);
const LAB = { quests: "Quests completed", parry: "Perfect parries", dodge: "Perfect dodges", healed: "Health restored", boss: "Bosses defeated", neardeath: "Narrow escapes", casts: "Spells cast", reactions: "Reactions triggered", sites: "Places discovered", nightkill: "Night defeats", crit: "Critical hits", upgrades: "Weapon upgrades", guard: "Attacks guarded", finisher: "Combo finishers", forms: "Transformations", sunkill: "Defeats in daylight", leeched: "Health drained", fullhpkill: "Defeats at full health", hurt: "Blows endured", stormkill: "Defeats in thunderstorms", absorbed: "Skills absorbed", summons: "Creatures summoned", stored: "Items stored", lowkill: "Defeats below 30% health", executed: "Executions", eaten: "Spells eaten", rifts: "Rifts torn", studied: "Species studied", earned: "Crowns earned", flasks: "Flasks thrown", potions: "Potions used", devoured: "Foes devoured", souls: "Souls recorded", fated: "Fates changed", adapted: "Adaptations", events: "World events survived", kill: "Foes defeated", any: "Foes defeated" };
export function evolveSkill(s, id) { const n = evoNeeds(s, id); if (!n || n.length) return false; const k = SK[id], e = SK[k.evo]; delete s.d.skills[id]; s.d.skills[e.id] = { l: 1, x: 0 }; s.d.slots = s.d.slots.map(q => q === id ? e.id : q); touch(s); compute(s); const p = s.p; fx.p(p.dimension, "sigil_evolve", up(p.location, .06), { s: 2.4, t: 2 }, "form"); fx.p(p.dimension, "sigil_evolve_rise", up(p.location, .1), { s: 1.8, t: 1 }, "form"); if (e.el !== "physical") fx.el(p.dimension, e.el, "sig", p.location, { s: 1.6 }); fx.pa(p, "awaken"); fx.snd(p.dimension, "evolve", p.location, 1, 1); p.onScreenDisplay.setTitle(`${RAR[e.r][1]}${e.n}`, { stayDuration: 50, fadeInDuration: 6, fadeOutDuration: 12, subtitle: `§7${k.n} has evolved` }); emit("skillEvolve", s, e); return true; }
export function learn(s, id, quiet) { const k = SK[id]; if (!k || s.d.skills[id]) return false; s.d.skills[id] = { l: 1, x: 0 }; s.d.learned++; if (k.k === "a") { const i = s.d.slots.indexOf(null); if (i >= 0) s.d.slots[i] = id; } else compute(s); touch(s); if (!quiet) { const p = s.p; p.sendMessage(`§8[§bVoice of the World§8] §7Skill acquired: ${RAR[k.r][1]}${k.n}§7. ${k.d}`); fx.ui(p, "skill_get", .8, 1); fx.p(p.dimension, "buff_up", p.location, { c: fx.EL[k.el] ?? "#ffffff" }, "skill"); } emit("learn", s, k); return true; }
export const evolvedForms = (s, id) => { let k = SK[id]; while (k?.evo) { if (s.d.skills[k.evo]) return true; k = SK[k.evo]; } return false; };
export function randomSkill(s, el, maxR = "R") { const o = "CURE", l = LEARN.filter(id => { const k = SK[id]; return !s.d.skills[id] && !evolvedForms(s, id) && (k.lv ?? 1) <= s.d.lvl + 3 && o.indexOf(k.r) <= o.indexOf(maxR) && (!el || k.el === el); }); return l.length ? pick(l) : null; }
const pairs = new Map(FUSIONS.map(f => [[...f.fus].sort().join("+"), f]));
function fuse(s, k, C) {
  const l = s.lastEl; s.lastEl = { el: k.el, t: now(), id: k.id }; if (!l || l.el === k.el || now() - l.t > 60) return; const f = pairs.get([l.el, k.el].sort().join("+")); if (!f) return; const known = !!s.d.skills[f.id]; if (known) return;
  const ready = lvlOf(s, l.id) >= 3 && lvlOf(s, k.id) >= 3 && s.d.lvl >= (f.lv ?? 12); if (!ready) { s.msg = { t: `§8The ${l.el} and ${k.el} almost answer each other...`, until: now() + 40 }; return; }
  learn(s, f.id, true); s.d.fus.push(f.id); cnt(s, "fused"); const p = s.p; p.onScreenDisplay.setTitle(`${RAR[f.r][1]}${f.n}`, { stayDuration: 50, fadeInDuration: 4, fadeOutDuration: 12, subtitle: "§7A new fusion is born" }); fx.snd(p.dimension, "evolve", p.location, 1, 1.2); for (const e of f.fus) fx.el(p.dimension, e, "ring", up(p.location, .3), { s: 2 }); p.sendMessage(`§8[§bVoice of the World§8] §7Fusion discovered: ${RAR[f.r][1]}${f.n}§7. ${f.d}`); emit("fusion", s, f); after(6, () => cast(p, f.id, { free: 1 }), "fusion"); void C;
}
export function init() { on("dealt", (c, v) => { if (c.sk && c.s.d.skills[c.sk] && !c.dot) gain(c.s, SK[c.sk], 2); void v; }, "mastery"); const by = { hit: "melee", crit: "crit", hurt: "hurt", dodge: "perfect", parry: "parry", react: "reaction" };
  const feed = (s, tag, x) => { if (!s?.d) return; for (const id in s.d.skills) { const k = SK[id]; if (k.k === "p" && k.by === tag) gain(s, k, x); } }; on(by.hit, c => feed(c.s, "hit", 1.2)); on("crit", s => feed(s, "crit", 3)); on("hurt", s => feed(s, "hurt", 4)); on("perfect", s => { feed(s, "dodge", 14); feed(s, "parry", 10); }); on("parry", s => feed(s, "parry", 14)); on("cast", s => feed(s, "cast", 5)); on("kill", p => feed(sess(p), "kill", 6)); on("reaction", p => { const s = p && sess(p); feed(s, "react", 6); }); on("cast", (s, k) => { if (k.ops?.some(o => o[0] === "summon")) feed(s, "summon", 16); }); }
void [healP, safeTp, yawOf];
