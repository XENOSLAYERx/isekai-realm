// Summoned allies: owned, timed, capped, levelled with their summoner, and removed when their owner leaves.
import { after, alive, dist, now, report, rnd, up, hpOf, every } from "../core/util.js";
import { MOBS } from "../data/gen_mobs.js";
import { mobs, deal, info } from "../core/damage.js";
import { sess, has } from "../core/state.js";
import * as fx from "../fx/fx.js";
import { around, center } from "../combat/targets.js";
import { shoot } from "../combat/projectiles.js";
import { world } from "@minecraft/server";
export const capOf = s => 4 + (has(s, "skeleton", 2) ? 2 : 0) + (s.form?.id === "bone_emperor" ? 2 : 0) + (s.d.skills.army_of_the_dead ? 2 : 0);
export const mine = id => { const l = []; for (const m of mobs.values()) if (m.owner === id) l.push(m); return l.sort((a, b) => a.born - b.born); };
export function summon(p, mob, pos, t, lvl = 1, o = {}) {
  const s = sess(p); if (!s?.D) return null; const l = mine(p.id); while (l.length >= capOf(s)) dismiss(l.shift());
  try { const e = p.dimension.spawnEntity("isekai:" + mob, pos); e.setDynamicProperty("isk:owner", p.id); const m = register(e, { lv: s.d.lvl, owner: p.id, end: now() + t, born: now(), pow: s.D.pow * s.D.mag * s.D.summ * (.32 + lvl * .02) * (o.k ?? 1) }); if (o.name) e.nameTag = o.name; fx.p(p.dimension, "spawn_pillar", pos, { s: .9, c: MOBS[mob].el === "spirit" ? "#8ae8ff" : MOBS[mob].el === "space" ? "#8a6aff" : "#6affa0" }); fx.snd(p.dimension, "summon", pos, .7, rnd(.9, 1.1)); return m; } catch (x) { report("summon", x); return null; }
}
export function register(e, o = {}) { const id = e.typeId.slice(7); const m = { e, id, lv: 1, cds: {}, gcd: now() + 30, ward: 0, ...o }; mobs.set(e.id, m); return m; }
export function dismiss(m) { try { if (alive(m.e)) { fx.p(m.e.dimension, "spirit_burst", up(m.e.location, .8), { s: .8 }); m.e.triggerEvent("isekai:despawn"); } } catch { } mobs.delete(m.e.id); }
export function start() {
  every(20, () => {
    const n = now(); for (const m of [...mobs.values()]) {
      if (!m.owner) continue; if (!alive(m.e)) { mobs.delete(m.e.id); continue; } const p = world.getEntity(m.owner), s = p && sess(p); if (!p || !s || n > m.end || p.dimension.id !== m.e.dimension.id) { dismiss(m); continue; }
      const d = dist(p.location, m.e.location); if (d > 24 && m.id !== "arcane_turret") { try { m.e.teleport(p.location); } catch { } }
      const l = around(p, m.e.dimension, m.e.location, m.id === "arcane_turret" ? 14 : 2.6); if (!l.length) continue; const t = l.sort((a, b) => dist(a.location, m.e.location) - dist(b.location, m.e.location))[0], link = s.buffs.some(b => b.link);
      if (m.id === "arcane_turret") { const c = center(t), o = up(m.e.location, 1.2); fx.anim(m.e, "floater.cast"); shoot({ src: p, dim: m.e.dimension, pos: o, dir: { x: c.x - o.x, y: c.y - o.y, z: c.z - o.z }, sp: 1.5, home: .12, rad: .6, el: "space", life: 24, draw: q => fx.p(m.e.dimension, "space_trail", q, { s: .8 }), onHit: e => { deal(p, e, m.pow * 1.1, { el: "space", crit: false, pet: 1 }); fx.p(m.e.dimension, "space_burst", center(e), { s: .7 }); } }); }
      else { try { m.e.lookAt(center(t)); } catch { } fx.anim(m.e, m.id === "summon_wolf" ? "quad.swing" : "biped.swing"); after(6, () => { if (alive(m.e) && alive(t) && alive(p)) { const v = deal(p, t, m.pow, { el: m.id === "summon_wolf" ? "spirit" : "necromancy", crit: false, pet: 1 }); fx.p(t.dimension, "hit_flash", center(t), { s: .9, c: "#a0ffd8" }, "combat"); if (link && v) { const h = hpOf(p); if (h) h.setCurrentValue(Math.min(h.effectiveMax, h.currentValue + .3)); } } }, "pet"); }
    }
  }, "allies");
}
export const dismissAll = id => mine(id).forEach(dismiss); void info;
