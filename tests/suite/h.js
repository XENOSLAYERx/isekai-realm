// Test harness: simulated players on a real Bedrock Dedicated Server. Never shipped; tools/run_tests.py injects it into a copy.
import { world, system, GameMode, ItemStack } from "@minecraft/server";
import * as gt from "@minecraft/server-gametest";
import { sess, touch } from "../core/state.js";
import { compute, healP } from "../core/stats.js";
import { spawnMob } from "../entities/registry.js";
import { errors, hpOf } from "../core/util.js";
import { setDriver } from "../ui/forms.js";
export const log = (...a) => console.warn("T " + a.map(x => typeof x === "string" ? x : JSON.stringify(x)).join(" "));
let ok = 0, bad = 0; export const check = (n, c, d = "") => { if (c) ok++; else { bad++; log("FAIL", n, d); } return !!c; };
export const eq = (n, a, b) => check(n, a === b, `got ${JSON.stringify(a)} expected ${JSON.stringify(b)}`);
export const wait = t => system.waitTicks(Math.max(1, t)); export const OW = () => world.getDimension("overworld");
let k = 0; export async function sim(name, o = {}) {
  const dim = OW(), at = o.at ?? { x: 0.5 + k++ * 60, y: -60, z: 0.5 }; try { await world.tickingAreaManager.createTickingArea('t' + name, { dimension: dim, from: { x: at.x - 24, y: -64, z: at.z - 24 }, to: { x: at.x + 24, y: 100, z: at.z + 24 } }); } catch (e) { log('FAIL tickingarea', String(e)); } const p = gt.spawnSimulatedPlayer({ dimension: dim, ...at }, name, o.mode ?? GameMode.Survival); await wait(14); for (let i = 0; i < 100 && !dim.isChunkLoaded(at); i++) await wait(5); if (!dim.isChunkLoaded(at)) log('FAIL chunk never loaded', at); try { p.teleport(at); } catch { } const s = sess(p); if (!s) { log("FAIL no session for", name); return { p, s }; }
  if (o.origin !== null) { Object.assign(s.d, { origin: o.origin ?? "reborn", race: o.race ?? "human", stage: o.stage ?? 0, hid: o.hid ?? 0, lvl: o.lvl ?? 1 }); s.d.flags.kit = 1; s.scene = null; compute(s); await wait(3); healP(s, 999); s.mp = s.D.mp; } s.d.set.mode = "ultra"; touch(s); return { p, s, at };
}
export const item = (p, id, up) => { const i = new ItemStack(id); if (up) i.setDynamicProperty("isk:up", up); p.setItem(i, 0, true); };
export const mob = (p, id, dx = 0, dz = 3, o = {}) => { const m = spawnMob(p.dimension, id, { x: p.location.x + dx, y: p.location.y, z: p.location.z + dz }, o); return m; };
export const dummy = async (p, dx = 0, dz = 3, o = {}) => { const m = mob(p, o.id ?? "rune_golem", dx, dz, { lv: 30, ...o }); await wait(1); if (m) { m.gcd = 1e12; m.e.addEffect("slowness", 20000, { amplifier: 200, showParticles: false }); m.e.addEffect("weakness", 20000, { amplifier: 200, showParticles: false }); } return m; };
export const hp = e => hpOf(e)?.currentValue ?? 0; export const heal = e => { const h = hpOf(e); if (h && h.currentValue > 0) h.setCurrentValue(h.effectiveMax); };
export const kill = m => { try { if (m?.e.isValid) m.e.remove(); } catch { } };
export const clearMobs = () => { for (const e of OW().getEntities({ families: ["isekai"] })) try { e.remove(); } catch { } };
export const look = (p, e) => { try { p.lookAtEntity(e); } catch { } };
export function script(f) { setDriver(async q => { await wait(1); return f(q); }); }
export const byText = (q, ...t) => { for (const x of t) { const i = q.buttons.findIndex(b => b.includes(x)); if (i >= 0) return i; } return undefined; };
export async function run(name, tests) { await wait(40); for (const [n, f] of tests) { const b0 = bad, e0 = errors().length, t0 = Date.now(); try { await f(); } catch (e) { bad++; log("FAIL", n, "threw", String(e), e?.stack ?? ""); } const er = errors().slice(e0).filter(x => !/restored previous save|no backup/.test(x[0])); if (er.length) { bad++; log("FAIL", n, "script errors:", er.map(x => x[0]).join(" || ").slice(0, 900)); } log(bad === b0 ? "ok  " : "BAD ", n, `${Date.now() - t0}ms`); } log(`DONE ${name}: ${ok} checks passed, ${bad} failed`); }
