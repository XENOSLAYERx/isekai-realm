// Derived statistics. Everything that modifies a player ends up here as an additive mod, so sources never overwrite each other.
import { EquipmentSlot } from "@minecraft/server";
import { RACES, FORM } from "../data/races.js";
import { SK } from "../data/skills.js";
import { UQ } from "../data/uniques.js";
import { WEAPONS, ARMOR, ARMOR_SETS, ACC } from "../data/gen_items.js";
import { TITLES } from "../data/titles.js";
import { clamp, hpOf, now } from "./util.js";
import { touch, uq } from "./state.js";
const SETM = { ranger: [{ agi: 4 }, {}], guild: [{ vit: 6 }, {}], archon: [{ int: 10 }, {}], wyrm: [{ str: 12 }, { "res.fire": .3 }], abyss: [{ str: 8, agi: 8, vit: 8, int: 8, wis: 8, luk: 8 }, {}] };
const ACCM = { gold: { gold: .15 }, stam: { stamr: .25 }, fire: { "el.fire": .15 }, ice: { "el.ice": .15, "el.water": .15 }, lightning: { "el.lightning": .15, "el.wind": .15 }, leech: { leech: .04 }, cdr: { cdr: .1 }, guard: { guard: .15 }, mana: {}, worlds: { exp: .15 } };
export const xpNeed = l => Math.round(40 + 12 * Math.pow(l, 1.6));
export const upg = it => { try { return Number(it?.getDynamicProperty("isk:up") ?? 0) || 0; } catch { return 0; } };
export function gear(s) {
  const eq = s.p.getComponent("minecraft:equippable"), g = { w: null, up: 0, set: {}, tier: 0 }; if (!eq) return g;
  const m = eq.getEquipment(EquipmentSlot.Mainhand); if (m && m.typeId.startsWith("isekai:")) { const id = m.typeId.slice(7); if (WEAPONS[id]) { g.w = id; g.up = upg(m); } } g.item = m?.typeId ?? null;
  for (const sl of [EquipmentSlot.Head, EquipmentSlot.Chest, EquipmentSlot.Legs, EquipmentSlot.Feet]) { const i = eq.getEquipment(sl); if (i?.typeId.startsWith("isekai:")) { const a = ARMOR[i.typeId.slice(7)]; if (a) { g.set[a.set] = (g.set[a.set] ?? 0) + 1; g.au = (g.au ?? 0) + upg(i); } } } return g;
}
export const setOf = (s, id) => (s.g?.set[id] ?? 0) >= 4;
export function compute(s) {
  const d = s.d, R = RACES[d.race], m = {}, addm = (o, k = 1) => { for (const q in o) m[q] = (m[q] ?? 0) + o[q] * k; };
  const at = { ...d.st }; const addAt = (o, k = 1) => { for (const q in at) if (o[q]) at[q] += o[q] * k; }; const g = s.g = gear(s);
  if (d.origin) { addAt(R.at); addm(R.mods); const slow = d.origin === "summoned" ? .75 : 1; for (let i = 0; i < d.stage; i++) { const e = d.hid && i === 1 ? R.hid : R.st[i]; addAt(e.at, slow); addm(e.mods); } }
  for (const k in g.set) { const T = SETM[k]; if (g.set[k] >= 2) { addAt(T[0]); } if (g.set[k] >= 4) addm(T[1]); }
  for (const a of d.acc) if (a && ACC[a]) { addAt(ACC[a].st); if (ACC[a].fx) addm(ACCM[ACC[a].fx] ?? {}); }
  for (const id in d.skills) { const k = SK[id]; if (k.k === "p") addm(k.mods, 1 + .12 * (d.skills[id].l - 1)); }
  if (d.uq) { const U = UQ[d.uq.id]; addm(U.mods, 1 + .6 * (d.uq.st ?? 0)); } if (d.title && TITLES[d.title]?.mods) addm(TITLES[d.title].mods);
  for (const b of s.buffs) addm(b.mods); if (s.form) addm(FORM[s.form.id].mods);
  const L = d.lvl, f = k => m[k] ?? 0; if (d.race === "dragonkin" && d.origin) { at.str += L * .12; at.vit += L * .12; at.int += L * .06; } for (const q in at) at[q] = Math.max(0, at[q] + f(q));
  const D = s.D = { at, m, g, hearts: clamp(Math.round((f("hp") + L * .22 + at.vit * .1) / 4), 0, 10), atk: 1 + at.str * .022 + L * .008 + f("atk"), mag: 1 + f("mag"), pow: 6 + L * .5 + at.int * .5, mpow: 6 + L * .5 + at.str * .5,
    def: clamp(at.vit / (at.vit + 190) + f("def") + (g.au ?? 0) * .006, -.5, .72), mp: Math.round(60 + at.wis * 4 + at.int * 1.5 + L * 2 + f("mp")), mpr: (1.1 + at.wis * .045 + L * .01) * (1 + f("mpr")), st: 100 * (1 + f("stam")), str: (1 + at.agi * .006) * (1 + f("stam") * .4 + f("stamr")),
    crit: clamp(.05 + at.luk * .004 + at.agi * .0015 + f("crit"), 0, .75), critd: 1.5 + at.luk * .003 + f("critd"), spd: clamp(at.agi * .0012 + f("spd"), -.3, .6), cdr: clamp(f("cdr") + at.wis * .001, -.3, .55), leech: Math.max(0, f("leech")), regen: f("regen"), exp: 1 + f("exp"), gold: 1 + f("gold") + at.luk * .004, drop: f("drop") + at.luk * .004, heal: 1 + f("heal") + at.wis * .006, summ: 1 + f("summ") + at.wis * .006, react: f("react"), guard: f("guard"), night: f("night"), day: f("day"),
    el: e => f("el." + e), res: e => clamp(f("res." + e), -1, .85) };
  D.w = g.w ? WEAPONS[g.w] : null; s.mp = Math.min(s.mp, D.mp); s.st = Math.min(s.st, D.st); applyBody(s); return D;
}
function applyBody(s) {
  const p = s.p, D = s.D; if (!s.d.origin) return;
  const amp = D.hearts - 1; if (s.hb !== amp || now() - (s.hbT ?? 0) > 6000) { const h = hpOf(p), r = h ? h.currentValue / h.effectiveMax : 1; if (amp < 0) p.removeEffect("health_boost"); else { p.removeEffect("health_boost"); p.addEffect("health_boost", 12000, { amplifier: amp, showParticles: false }); } s.hb = amp; s.hbT = now(); s.fixHp = r; }
  const mv = p.getComponent("minecraft:movement"); if (mv) { const v = .1 * (1 + D.spd) * (s.slow ?? 1); if (!p.isSprinting && !s.noMove && Math.abs(mv.currentValue - v) > .0005) mv.setCurrentValue(v); }
}
export const refresh = s => { compute(s); };
export function buff(s, b) { const i = s.buffs.findIndex(x => x.n === b.n); const e = { ...b, until: now() + b.t }; if (i >= 0) s.buffs[i] = e; else s.buffs.push(e); compute(s); return e; }
export const buffed = (s, k) => s.buffs.some(b => b[k]);
export function expire(s) { const n = now(), l = s.buffs.length; s.buffs = s.buffs.filter(b => b.until > n); if (s.buffs.length !== l) compute(s); if (s.shield > 0 && s.shieldT < n) s.shield = 0; }
export const maxHp = s => hpOf(s.p)?.effectiveMax ?? 20;
export function healP(s, v) { const h = hpOf(s.p); if (!h || h.currentValue <= 0) return 0; const m = h.effectiveMax, n = Math.min(m, h.currentValue + v), g = n - h.currentValue; if (g > 0) h.setCurrentValue(n); return g; }
export function giveMp(s, v) { s.mp = clamp(s.mp + v, 0, s.D.mp); }
export function shield(s, v, t) { s.shield = Math.max(s.shield, v); s.shieldT = Math.max(s.shieldT, now() + t); }
export const power = (s, mar) => mar ? s.D.mpow * s.D.atk * .8 + (s.D.w ? s.D.w.dmg * (1 + s.D.g.up * .05) * .5 : 0) : s.D.pow * s.D.mag + (s.D.w && (s.D.w.type === "staff" || s.D.w.type === "tome") ? s.D.w.dmg * (1 + s.D.g.up * .05) * .9 : 0);
void touch; void uq;
