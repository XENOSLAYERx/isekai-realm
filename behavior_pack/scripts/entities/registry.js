// Tracks every creature from this pack: level, owner, loot credit, despawn safety.
import { system, world } from "@minecraft/server";
import { alive, clamp, dist, guard, hpOf, irnd, isPlayer, now, report, short } from "../core/util.js";
import { MOBS } from "../data/gen_mobs.js";
import { mobs } from "../core/damage.js";
import { sess } from "../core/state.js";
import { register } from "./allies.js";
import { worldDoc } from "../core/store.js";
import { M } from "../performance/engine.js";
/** Level comes from the species range, nudged by the nearest traveller so old roads stay interesting. */
function levelFor(e) { const D = MOBS[short(e.typeId)]; let L = irnd(D.lv[0], D.lv[1]); if (D.boss) L = D.L; let near = null, nd = 80; for (const p of e.dimension.getPlayers({ location: e.location, maxDistance: 80 })) { const d = dist(p.location, e.location); if (d < nd && sess(p)?.d.origin) { nd = d; near = p; } } if (near) { const pl = sess(near).d.lvl; L = clamp(Math.max(L, Math.round(pl * (D.boss ? .9 : .7))), 1, D.L + (D.boss ? 40 : 35)); } return L; }
export function track(e, o = {}) { if (mobs.has(e.id)) return mobs.get(e.id); const id = short(e.typeId), D = MOBS[id]; if (!D) return null; if (D.ally) { const ow = e.getDynamicProperty("isk:owner"); if (!ow || !world.getEntity(ow)) { system.runTimeout(() => { try { if (e.isValid && !mobs.has(e.id)) e.triggerEvent("isekai:despawn"); } catch { } }, 10); return null; } return null; }
  let lv = e.getDynamicProperty("isk:lv"); if (typeof lv !== "number") { lv = o.lv ?? levelFor(e); e.setDynamicProperty("isk:lv", lv); if (D.variants) try { e.triggerEvent("isekai:set_v" + irnd(0, D.variants.length - 1)); } catch { } } const m = register(e, { lv, boss: !!D.boss, phase: 0, home: { ...e.location }, contrib: new Map(), site: e.getDynamicProperty("isk:site"), ...o }); return m; }
export function spawnMob(dim, id, pos, o = {}) { try { const e = dim.spawnEntity("isekai:" + id, pos); if (o.lv) e.setDynamicProperty("isk:lv", o.lv); if (o.site) e.setDynamicProperty("isk:site", o.site); if (o.keep) try { e.triggerEvent("isekai:keep"); } catch { } if (o.tag) e.addTag(o.tag); const m = mobs.get(e.id) ?? track(e, o); if (m) Object.assign(m, o); return m; } catch (x) { report("spawn " + id, x); return null; } }
export function start() {
  const add = guard("track", e => { const t = e.entity; if (t?.isValid && t.typeId.startsWith("isekai:")) { if (worldDoc().cfg.spawns === 0 && e.cause === "Spawned" && MOBS[short(t.typeId)] && !MOBS[short(t.typeId)].ally && !t.getDynamicProperty("isk:lv")) { system.run(() => { try { if (t.isValid && !t.getDynamicProperty("isk:site") && !mobs.get(t.id)?.keep) t.triggerEvent("isekai:despawn"); } catch { } }); } system.run(guard("track2", () => { if (t.isValid) track(t); })); } });
  world.afterEvents.entitySpawn.subscribe(add); world.afterEvents.entityLoad.subscribe(add); world.afterEvents.entityRemove.subscribe(e => mobs.delete(e.removedEntityId));
  world.afterEvents.worldLoad.subscribe(guard("scan", () => { for (const d of ["overworld", "nether", "the_end"]) for (const e of world.getDimension(d).getEntities({ families: ["isekai"] })) track(e); }));
  system.runInterval(guard("sweep", () => { let n = 0; for (const [k, m] of mobs) { if (!m.e.isValid) { mobs.delete(k); continue; } n++; } M.tracked = n; }), 60);
}
void [alive, hpOf, isPlayer, now];
