// The damage pipeline. Vanilla hits are rescaled in beforeEvents.entityHurt; skill hits are resolved here first and pushed
// through applyDamage so kills, armour, death messages and other packs keep working.
import { system, world, EntityDamageCause } from "@minecraft/server";
import { alive, chance, clamp, hpOf, isPlayer, now, short, soon, up, dist, dot, flat, sub, report } from "./util.js";
import { MOBS } from "../data/gen_mobs.js";
import { sess, uq, has, cnt } from "./state.js";
import { healP, setOf, shield as giveShield } from "./stats.js";
import * as st from "./status.js";
import * as fx from "../fx/fx.js";
import { emit } from "./bus.js";
export const mobs = new Map();       // id -> { e, id, lv, D, last hit etc } filled by entities/registry.js
const credit = new Map();            // victim id -> { p, t, sk }
let cur = null, act = null, hit = false;
const HOOK = { out: [], in: [], after: [], kill: [] };
export const hook = (k, f) => HOOK[k].push(f);
export const info = e => mobs.get(e.id);
export const isBoss = e => !!MOBS[short(e.typeId)]?.boss; export const isElite = e => !!MOBS[short(e.typeId)]?.fam.includes("elite");
export const famOf = e => MOBS[short(e.typeId)]?.fam ?? VAN[e.typeId.slice(10)] ?? ["other"];
const VAN = { zombie: ["undead"], husk: ["undead"], drowned: ["undead"], skeleton: ["undead"], stray: ["undead"], bogged: ["undead"], wither_skeleton: ["undead"], phantom: ["undead"], zombie_villager_v2: ["undead"], zombie_pigman: ["undead"], spider: ["insect"], cave_spider: ["insect"], silverfish: ["insect"], endermite: ["insect"], slime: ["slime"], magma_cube: ["slime"], blaze: ["demon"], ghast: ["demon"], piglin_brute: ["orc"], hoglin: ["beast"], wolf: ["beast"], polar_bear: ["beast"], enderman: ["aberration"], witch: ["humanoid"], pillager: ["bandit"], vindicator: ["bandit"], evocation_illager: ["bandit"], ravager: ["beast"], ender_dragon: ["dragon", "reptile"], wither: ["undead"] };
export const level = e => mobs.get(e.id)?.lv ?? 1;
export const mitig = e => { const m = mobs.get(e.id); return m ? 1 / (1 + m.lv * .05) / (isBoss(e) ? 1.6 : 1) : 1; };
/** Effective (displayed) health of anything. */
export const ehp = e => { const h = hpOf(e); if (!h) return { v: 0, m: 1 }; if (isPlayer(e)) return { v: h.currentValue, m: h.effectiveMax }; const k = 1 / mitig(e); return { v: h.currentValue * k, m: h.effectiveMax * k }; };
export const isNight = d => { const t = world.getTimeOfDay(); return t > 12800 && t < 23200 || d && (d.id === "minecraft:nether" || d.id === "minecraft:the_end"); };
export const under = p => { try { return p.dimension.getSkyLightLevel(up(p.location, 1)) < 4; } catch { return false; } };
function elemMul(e, el) { const D = MOBS[short(e.typeId)]; if (!D) { const f = famOf(e); return el === "light" && f[0] === "undead" ? 1.4 : el === "healing" && f[0] === "undead" ? 1.4 : 1; } if (D.weak.includes(el)) return 1.4; if (D.res.includes(el)) return .6; return 1; }
const pop = (e, v, crit, el, src) => { const s = src && sess(src); if (!s) return; s.hits = (s.hits ?? []); s.hits.push({ v, crit, el, t: now(), id: e.id }); if (s.hits.length > 6) s.hits.shift(); s.tgt = e; s.tgtT = now(); };
/** Shared player-attack maths for melee and skills. ctx: {p, s, t, v, el, melee, heavy, sk, crit?, exe, low, pure} */
function outgoing(c) {
  const { s, t } = c, D = s.D, p = c.p; let v = c.v; const f = famOf(t), n = now();
  v *= 1 + D.el(c.el); if (D.night && (isNight(p.dimension) || has(s, "dark_elf") && under(p))) v *= 1 + D.night * (s.d.race === "werewolf" && world.getMoonPhase() === 0 ? 2 : 1); else if (D.day && !isNight(p.dimension)) v *= 1 + D.day;
  const h = hpOf(t), hr = h ? h.currentValue / h.effectiveMax : 1, ph = hpOf(p), pr = ph ? ph.currentValue / ph.effectiveMax : 1;
  if (c.exe) v *= hr < .3 ? 1 + c.exe : 1 + c.exe * .3 * (1 - hr); if (c.low) v *= 1 + (c.low - 1) * (1 - pr);
  if (has(s, "demon")) v *= 1 + .1 * (1 - pr); if (has(s, "beastkin", 1) && hr < .35) v *= 1.2; if (has(s, "human", "h") && (isBoss(t) || f.includes("demon"))) v *= 1.25; if (has(s, "fallen_angel", 1) && pr < .4) v *= 1.15; if (has(s, "vampire", "h") && !c.melee && pr > .98) v *= 1.25;
  if (s.sunburn) v *= .85;
  if (has(s, "dark_elf", 1) || c.back) { const fd = flat(t.getViewDirection()), to = flat(sub(p.location, t.location)); if (dot(fd, to) < -.35) v *= 1.25; }
  for (const h2 of HOOK.out) { const r = h2(c, v, hr, pr); if (r !== undefined) v = r; }
  const cr = c.crit ?? chance(D.crit + (c.cb ?? 0)); c.crit = cr; if (cr) v *= D.critd + (c.cdb ?? 0);
  v *= st.outMul(p) * st.inMul(t, c.el); if (!c.pure) v *= elemMul(t, c.el); else v *= Math.max(1, elemMul(t, c.el)); if (!c.dot) { const r = st.react(t, c.el, p, c.heavy); if (r.n) { v *= 1 + (r.m - 1) * (1 + D.react) * (has(s, "elf", 2) ? 1.3 : 1); c.rx = r.n; } }
  if (isPlayer(t)) v *= .35; return v;
}
function settle(c, final) {   // side effects after a hit has landed
  const { s, t, p } = c; if (!alive(p)) return; s.combat = now(); const l = s.D.leech + (c.leech ?? 0); if (l > 0 && final > 0) { const g = healP(s, Math.min(final * mitig(t) * l, 4)); if (g > 0) cnt(s, "leeched", g); }
  pop(t, final, c.crit, c.el, p); if (c.crit) { cnt(s, "crit"); emit("crit", s, t); fx.p(t.dimension, "crit", up(t.location, 1.2), { s: 1 }, "combat"); }
  if (c.rx) { cnt(s, "reactions"); (s.rx = { n: c.rx, t: now() }); } emit("dealt", c, final); for (const h of HOOK.after) h(c, final);
}
/** Deal skill damage. v is pre-mitigation. Returns the effective damage dealt (0 if it missed). */
export function deal(src, t, v, o = {}) {
  if (!alive(t) || v <= 0) return 0; const c = { p: src, t, v, el: o.el ?? "physical", ...o }, sp = src && isPlayer(src) ? sess(src) : null;
  if (sp?.D) { c.s = sp; v = outgoing(c); credit.set(t.id, { p: src, t: now(), sk: o.sk, el: c.el }); }
  if (isPlayer(t)) return hurtPlayer(src, t, v, { ...o, el: c.el }) ? v : 0;
  if (o.owner) credit.set(t.id, { p: o.owner, t: now(), el: c.el }); const m = info(t); if (m?.ward > now()) { v *= 1 - m.wardA; fx.p(t.dimension, "guard", up(t.location, 1), { s: 1.4, c: "#ffd84a" }, "combat", .5); }
  if (!sp) v *= elemMul(t, c.el) * st.inMul(t, c.el); const real = Math.max(.05, v * mitig(t)), h = hpOf(t); if (!h) return 0; const before = h.currentValue;
  const opt = src && src.isValid ? { cause: EntityDamageCause.entityAttack, damagingEntity: src } : { cause: EntityDamageCause.magic };
  cur = real; hit = false; try { t.applyDamage(before <= real ? real + 1000 : real, opt); } catch (e) { report("deal", e); } cur = null;
  if (!hit && t.isValid) { const h2 = hpOf(t); if (h2 && h2.currentValue > 0) { if (h2.currentValue - real <= 0) { cur = 1e5; try { t.applyDamage(1e5, opt); } catch { } cur = null; if (t.isValid && (hpOf(t)?.currentValue ?? 0) > 0) hpOf(t).setCurrentValue(0); } else h2.setCurrentValue(h2.currentValue - real); } }
  if (sp?.D) settle(c, v); if (alive(t) && (o.push || o.up)) shove(src, t, o.push ?? 0, o.up ?? 0, o.from); if (m) { m.hurtT = now(); m.agg = src ?? m.agg; } return v;
}
export function shove(src, t, push, upv, from) {
  if (!alive(t)) return; const m = MOBS[short(t.typeId)], b = isBoss(t); if (b) return; const k = m ? clamp(1.1 - (m.box[0] - .6) * .5, .25, 1) : 1; if (isPlayer(t)) { const s = sess(t); if (s?.buffs.some(x => x.steady) || has(s, "dwarf", 2)) return; }
  const f = from ?? src?.location ?? t.location, d = flat(sub(t.location, f)); try { t.applyKnockback({ x: d.x * push * 1.5 * k, z: d.z * push * 1.5 * k }, clamp(upv * k, -1, 1.2)); } catch { }
}
/** Everything that hurts a player from a scripted source; runs through the same defences as vanilla hits. */
export function hurtPlayer(src, t, v, o = {}) { act = { v, o, src }; hit = false; let r = false; try { const op = src && src.isValid && !isPlayer(src) ? { cause: EntityDamageCause.entityAttack, damagingEntity: src } : { cause: o.dot ? EntityDamageCause.magic : EntityDamageCause.entityAttack, ...(src?.isValid ? { damagingEntity: src } : {}) }; t.applyDamage(Math.max(.5, v), op); r = hit; } catch (e) { report("hurtPlayer", e); } act = null; if (r && (o.push || o.up)) shove(src, t, o.push ?? 0, o.up ?? 0, o.from); return r; }
const NOSRC = new Set(["void", "suicide", "override", "none", "selfDestruct"]);
const CAUSEEL = { fire: "fire", fireTick: "fire", lava: "fire", magma: "fire", campfire: "fire", soulCampfire: "fire", lightning: "lightning", freezing: "ice", drowning: "water", wither: "necromancy", magic: "chaos", sonicBoom: "darkness" };
function incoming(e) {
  const t = e.hurtEntity, s = sess(t), D = s?.D, a = act, src = a?.src ?? e.damageSource.damagingEntity; if (!D || NOSRC.has(e.damageSource.cause)) return; const n = now(); let v = a && !a.o.dot ? a.v * Math.sqrt(Math.min(1, Math.max(.04, e.damage / Math.max(.5, a.v)))) : e.damage, el = a?.o.el ?? CAUSEEL[e.damageSource.cause] ?? "physical", dotd = a?.o.dot;
  if (!s.d.origin || s.scene) { if (s.scene) e.cancel = true; return; }
  if (e.damageSource.cause === "fall") { if (["angel", "fallen_angel", "fairy", "slime", "spirit"].includes(s.d.race) || s.buffs.some(b => b.fall) || s.form?.id === "dragonification" || (s.nofall ?? 0) > n) { e.cancel = true; return; } v = Math.min(v, 24); }
  const melee = !!src && !a, attack = !!src; const m = src && info(src); if (m && !a) v *= 1 + (m.lv - (MOBS[m.id]?.L ?? 1)) * .03; if (m) v *= 1 + m.lv * .01;
  if (src && !isPlayer(src)) v *= st.outMul(src) * (st.get(src, "blind") && chance(.45) ? 0 : 1); else if (src && !a) { const so = sess(src); if (so?.D) { v *= 1 + (so.D.atk - 1) * .35; } }
  if (v <= 0) { e.cancel = true; return; }
  if (attack && !dotd) {
    if ((s.ghost ?? 0) > n) { e.cancel = true; return; }
    if ((s.dodge ?? 0) > n) { e.cancel = true; soon(() => emit("perfect", s, src), "perfect"); return; }
    if ((s.stance ?? 0) > n) { e.cancel = true; soon(() => emit("parry", s, src, v, true), "stance"); return; }
    if (s.guard && !a?.o.unblock) { const g = n - s.guardT, front = !src || dot(flat(t.getViewDirection()), flat(sub(src.location, t.location))) > -.2; if (front) { if (g <= 8) { e.cancel = true; soon(() => emit("parry", s, src, v), "parry"); return; } const k = clamp(.55 + D.guard + (s.g?.set.guild >= 4 ? .05 : 0), 0, .85), cost = v * 3.2; soon(() => emit("guard", s, src, v * k, el), "guard"); if (s.st >= cost || has(s, "dwarf", 2)) { s.st = Math.max(0, s.st - cost); v *= 1 - k; } else { s.st = 0; s.guardBreak = n + 40; soon(() => emit("guardbreak", s), "gb"); } } }
  }
  for (const h of HOOK.in) { const r = h(s, src, v, el, { dot: dotd, attack }); if (r === false) { e.cancel = true; return; } if (r !== undefined) v = r; }
  v *= (1 - D.def) * (1 - D.res(el)) * st.inMul(t, el); if (has(s, "spirit", 2) && s.mp > v * 2) { s.mp -= v * .2 * 5; v *= .8; } if (src && alive(src)) { for (const q of nearOf(t)) if (has(q, "demon", 2)) v *= .88; }
  if (s.shield > 0) { const k = Math.min(s.shield, v); s.shield -= k; v -= k; soon(() => fx.p(t.dimension, "guard", up(t.location, 1), { s: 1.1, c: "#8ad8ff" }, "combat"), "shieldfx"); }
  const h = hpOf(t); if (h && v >= h.currentValue && h.currentValue > 0) { for (const f of FATAL) if (f(s, src, v)) { e.cancel = true; return; } }
  if (v <= .01) { e.cancel = true; return; } e.damage = v; s.combat = n; s.lastHurt = n; s.hurtSrc = src; if (h && h.currentValue - v < h.effectiveMax * .15 && h.currentValue > v && n - (s.nd ?? -999) > 400) { s.nd = n; soon(() => { cnt(s, "neardeath"); emit("neardeath", s); }, "nd"); }
  soon(() => { cnt(s, "hurt"); emit("hurt", s, src, v, el, melee); }, "hurt");
}
const FATAL = []; export const onFatal = f => FATAL.push(f);
let nearFn = () => []; export const nearOf = p => nearFn(p); export const setNear = f => { nearFn = f; };
function meleeOut(e) {
  const p = e.damageSource.damagingEntity, s = sess(p), t = e.hurtEntity; if (!s?.D || !s.d.origin) return; const D = s.D; if (e.damageSource.damagingProjectile) { const c0 = { p, s, t, v: e.damage * D.atk, el: "physical", melee: true, proj: true, sk: null }; const f0 = outgoing(c0); credit.set(t.id, { p, t: now(), el: "physical" }); e.damage = Math.max(.05, f0 * mitig(t)); soon(() => settle(c0, f0), "settle"); return; }
  let base = e.damage; if (D.w) base = Math.max(base, D.w.dmg * .9) * (1 + D.g.up * (has(s, "dwarf", 1) ? .09 : .06)); if (D.w && D.w.lvl > s.d.lvl + 5) base *= .6;
  const cm = s.comboM ?? 1, c = { p, s, t, v: base * D.atk * cm, el: s.wEl ?? "physical", melee: true, heavy: !!s.finNext, fin: !!s.finNext }; s.vhit = { t: now(), ids: (s.vhit?.t === now() ? s.vhit.ids : new Set()).add(t.id) }; const final = outgoing(c); credit.set(t.id, { p, t: now(), el: c.el, melee: true });
  const m = info(t); let k = mitig(t); if (m) { m.hurtT = now(); m.agg = p; if (m.ward > now()) k *= 1 - m.wardA; } e.damage = Math.max(.05, final * k); soon(() => { settle(c, final); emit("melee", c, final); }, "melee");
}
export const killer = e => { const c = credit.get(e.id); return c && now() - c.t < 300 && c.p?.isValid ? c : undefined; };
export function start() {
  world.beforeEvents.entityHurt.subscribe(e => {
    try {
      if (cur !== null) { e.damage = cur; hit = true; return; } hit = true; const t = e.hurtEntity, a = e.damageSource.damagingEntity;
      if (isPlayer(t)) { if (a && isPlayer(a) && !act && sess(a)?.D && e.damageSource.cause === "entityAttack") { /* player versus player uses the victim's defences */ } incoming(e); hit = !e.cancel; return; }
      if (a && isPlayer(a)) { if (OWN(t) === a.id) { e.cancel = true; return; } meleeOut(e); return; }
      const o = a && OWNP(a); if (o) { credit.set(t.id, { p: o, t: now(), el: "summoning" }); e.damage = Math.max(.05, e.damage * mitig(t)); return; }
      if (e.damageSource.cause !== "void" && info(t)) e.damage *= Math.max(.35, mitig(t)) * (st.inMul(t, "physical"));
    } catch (x) { report("entityHurt", x); }
  });
  world.afterEvents.entityDie.subscribe(e => { const t = e.deadEntity; try { if (isPlayer(t)) { emit("playerDie", t, e.damageSource); return; } let c = killer(t); const a = e.damageSource.damagingEntity; if (!c && a && isPlayer(a)) c = { p: a }; if (c) emit("kill", c.p, t, c); emit("dead", t); } catch (x) { report("die", x); } finally { credit.delete(t.id); st.drop(t.id); } });
  st.setDot((e, k, s) => { const base = (s.src && isPlayer(s.src) && sess(s.src)?.D ? sess(s.src).D.pow * .16 : 1.6) * s.v, el = k === "burn" ? "fire" : k === "poison" ? "necromancy" : "blood"; if (isPlayer(e)) hurtPlayer(null, e, Math.min(3, 1 + maxOf(e) * .015) * s.v, { el, dot: 1 }); else deal(s.src?.isValid ? s.src : null, e, base, { el, dot: 1, crit: false }); });
  system.runInterval(() => { const n = now(); for (const [k, c] of credit) if (n - c.t > 600) credit.delete(k); }, 400);
}
const maxOf = e => hpOf(e)?.effectiveMax ?? 20;
let OWN = () => null, OWNP = () => null; export const setOwner = (a, b) => { OWN = a; OWNP = b; };
void setOf; void giveShield; void dist;
