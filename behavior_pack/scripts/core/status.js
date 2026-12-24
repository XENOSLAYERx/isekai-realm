// Status effects and elemental reactions for every living thing. Effects are held in script (not potion effects) so they
// have sources, scale with their caster, and are cleaned up with their owner.
import { chance, clamp, now, alive, isPlayer, every, sub, flat, up, hpOf } from "./util.js";
import * as fx from "../fx/fx.js";
import { sess, uq } from "./state.js";
import { emit } from "./bus.js";
const M = new Map();   // entity id -> { e, k: { name: {until, v, src, tick} } }
export const NAMES = { burn: "§6Burn", poison: "§2Poison", bleed: "§4Bleed", wet: "§9Wet", chill: "§bChill", freeze: "§bFrozen", shock: "§eShock", stun: "§eStun", root: "§2Root", slow: "§7Slow", blind: "§8Blind", curse: "§5Curse", weaken: "§5Weak", sunder: "§6Sunder", silence: "§dSilence", fear: "§5Fear", mark: "§cMark" };
const CC = new Set(["freeze", "stun", "root", "fear"]), VIS = { burn: ["fire", "trail"], poison: ["necromancy", "trail"], bleed: ["blood", "trail"], wet: ["water", "trail"], chill: ["ice", "trail"], freeze: ["ice", "trail"], shock: ["lightning", "trail"], curse: ["darkness", "trail"], silence: ["silence_mark"], stun: ["crit"], blind: ["darkness", "trail"], fear: ["chaos", "trail"], root: ["earth", "trail"], mark: ["silence_mark"] };
export const get = (e, k) => { const o = M.get(e.id)?.k[k]; return o && o.until > now() ? o : undefined; };
export const list = e => { const o = M.get(e.id); if (!o) return []; const n = now(); return Object.keys(o.k).filter(k => o.k[k].until > n); };
export const clearOne = (e, k) => { const o = M.get(e.id); if (o) delete o.k[k]; };
export const incapable = e => !!(get(e, "freeze") || get(e, "stun"));
export function apply(e, k, t, src, v = 1, boss = false) {
  if (!alive(e) || t <= 0) return false; let o = M.get(e.id); if (!o) M.set(e.id, o = { e, k: {}, im: {} }); const n = now();
  if (isPlayer(e)) { const s = sess(e); if (!s) return false; const r = s.d.race; if ((k === "poison" || k === "bleed") && (r === "skeleton" || r === "automaton")) return false; if (k === "burn" && s.g?.set.wyrm >= 4) return false; if (s.ghost > n) return false; if ((s.immune?.[k] ?? 0) > n) return false; if (s.d.skills.pain_resistance) t *= .75; if (CC.has(k)) t = Math.min(t, 30); }
  if (CC.has(k)) { const im = o.im[k] ?? 0; if (boss) { t = Math.min(t * .3, 16); if (im > n) return false; o.im[k] = n + 160; } else { if (im > n) t *= .5; o.im[k] = n + t + 60; } }
  const c = o.k[k]; o.k[k] = { until: Math.max(c?.until ?? 0, n + t), v: Math.max(v, c && c.until > n ? c.v : 0), src, tick: c?.tick ?? n }; if (o.nx === undefined) o.nx = n;
  if (!isPlayer(e)) { try { if (k === "freeze" || k === "stun" || k === "root") e.addEffect("slowness", Math.round(t), { amplifier: 9, showParticles: false }); else if (k === "chill" || k === "slow") e.addEffect("slowness", Math.round(t), { amplifier: 1, showParticles: false }); else if (k === "fear") e.addEffect("weakness", Math.round(t), { amplifier: 1, showParticles: false }); } catch { } }
  else if (k === "freeze" || k === "stun" || k === "root") { try { e.addEffect("slowness", Math.round(t), { amplifier: 6, showParticles: false }); } catch { } } else if (k === "chill" || k === "slow") { try { e.addEffect("slowness", Math.round(t), { amplifier: 0, showParticles: false }); } catch { } } else if (k === "blind") { try { e.addEffect("blindness", Math.min(60, Math.round(t)), { amplifier: 0, showParticles: false }); } catch { } }
  return true;
}
export function cleanse(e) { const o = M.get(e.id); let n = 0; if (o) { n = Object.keys(o.k).length; o.k = {}; } for (const k of ["slowness", "blindness", "poison", "wither", "weakness", "nausea", "mining_fatigue", "hunger", "fatal_poison", "darkness"]) try { e.removeEffect(k); } catch { } try { e.extinguishFire(); } catch { } return n; }
/** Reactions: returns damage multiplier and consumes the primed status. */
export function react(e, el, src, heavy) {
  const w = get(e, "wet"), f = get(e, "freeze"), c = get(e, "chill"), b = get(e, "burn"), p = get(e, "poison"), d = e.dimension, at = up(e.location, 1); let m = 1, n = null;
  if (el === "lightning" && w) { m = 1.45; n = "Conduct"; clearOne(e, "wet"); apply(e, "stun", 14, src); fx.p(d, "lightning_burst", at, { s: 1.4 }); }
  else if (el === "ice" && w) { m = 1.2; n = "Flash Freeze"; clearOne(e, "wet"); apply(e, "freeze", 34, src); fx.p(d, "ice_burst", at, { s: 1.3 }); }
  else if ((el === "physical" && heavy || el === "earth") && f) { m = 1.6; n = "Shatter"; clearOne(e, "freeze"); fx.p(d, "ice_burst", at, { s: 1.8 }); fx.snd(d, "random.glass", at, .9, .8); }
  else if (el === "fire" && (f || c)) { m = 1.5; n = "Melt"; clearOne(e, "freeze"); clearOne(e, "chill"); apply(e, "wet", 80, src); fx.p(d, "water_burst", at, { s: 1.2 }); }
  else if ((el === "water" && b) || (el === "fire" && w)) { m = 1.35; n = "Vaporize"; clearOne(e, "burn"); clearOne(e, "wet"); fx.p(d, "wind_burst", at, { s: 1.4 }); }
  else if (el === "wind" && b) { m = 1.3; n = "Wildfire"; fx.p(d, "fire_ring", at, { s: 1.6 }); emit("spread", e, "burn", src, 4); }
  else if (el === "fire" && p) { m = 1.55; n = "Detonate"; clearOne(e, "poison"); fx.p(d, "fire_burst", at, { s: 1.7 }); emit("spread", e, "burn", src, 3); }
  else if (el === "light" && get(e, "curse")) { m = 1.4; n = "Purge"; clearOne(e, "curse"); fx.p(d, "light_burst", at, { s: 1.4 }); }
  else if (el === "darkness" && get(e, "blind")) { m = 1.35; n = "Nightfall"; clearOne(e, "blind"); fx.p(d, "darkness_burst", at, { s: 1.4 }); }
  else if (el === "gravity" && get(e, "slow")) { m = 1.35; n = "Crush"; clearOne(e, "slow"); fx.p(d, "gravity_ring", at, { s: 1.4 }); }
  else if (el === "blood" && get(e, "bleed")) { m = 1.2; n = "Hemolysis"; fx.p(d, "blood_burst", at, { s: 1.2 }); }
  if (n) emit("reaction", src, e, n); return { m, n };
}
let dot = null; export const setDot = f => { dot = f; };
export const inMul = (e, k) => (get(e, "curse") ? 1.2 : 1) * (get(e, "shock") ? 1.12 : 1) * (get(e, "sunder") ? (k === "physical" ? 1.25 : 1.05) : 1) * (1 + (get(e, "mark")?.v ?? 0));
export const outMul = e => get(e, "weaken") ? .78 : 1;
export function start() {
  every(5, () => {
    const n = now();
    for (const [id, o] of M) {
      if (!alive(o.e)) { M.delete(id); continue; } let live = 0, vis = null;
      for (const k in o.k) { const s = o.k[k]; if (s.until <= n) { delete o.k[k]; if (isPlayer(o.e)) { const S = sess(o.e); if (S && uq(S, "absolute_adaptation")) (S.immune ??= {})[k] = n + 400; } continue; } live++; vis = vis && Math.random() < .5 ? vis : k; if ((k === "burn" || k === "poison" || k === "bleed") && n - s.tick >= 20) { s.tick = n; dot?.(o.e, k, s); } if (k === "fear" && s.src && alive(s.src)) { const a = flat(sub(o.e.location, s.src.location)); try { o.e.applyKnockback({ x: a.x * .35, z: a.z * .35 }, .05); } catch { } } }
      if (!live) { M.delete(id); continue; }
      if (vis && VIS[vis] && chance(.6)) { const v = VIS[vis], a = up(o.e.location, .9); if (v.length > 1) fx.p(o.e.dimension, v.join("_"), a, { s: 1 }, "combat", .5); else fx.p(o.e.dimension, v[0], up(a, .9), { c: "#ff4a6a", s: .8 }, "combat", .5); }
    }
  }, "status");
}
export const drop = id => M.delete(id); void clamp; void hpOf;
