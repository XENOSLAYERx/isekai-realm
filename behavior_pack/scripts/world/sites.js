// World placement. Landmarks are planned once from the seed; small places fill a grid. A place is only built when a
// player comes near: its area is loaded, the ground is surveyed, then the pieces are placed over several ticks.
import { BlockVolume, system, world } from "@minecraft/server";
import { SITES } from "../data/sites.js";
import { DUNGEON, PLACE, PLAN, REGION, placeOf } from "../data/regions.js";
import { clamp, distXZ, hash, hashStr, isPlayer, now, report, wait, every, after, alive } from "../core/util.js";
import { flushWorld, touchWorld, worldDoc } from "../core/store.js";
import { all } from "../core/state.js";
import { emit } from "../core/bus.js";
export const DIMS = { overworld: "minecraft:overworld", spirit: "isekai:spirit_domain", threshold: "isekai:threshold" };
export const EIDRA_AT = { x: -64, y: 70, z: -64 };
const CELL = 300, dimOf = s => world.getDimension(s.d ?? "minecraft:overworld");
export const startup = ev => { for (const d of [DIMS.spirit, DIMS.threshold]) try { ev.dimensionRegistry.registerCustomDimension(d); } catch (e) { report("dimension " + d, e); } };
const doc = () => worldDoc().sites;
export const list = () => Object.values(doc());
export const get = k => doc()[k];
export const def = s => SITES[s.t];
export const centre = s => { const D = SITES[s.t]; return { x: s.x + D.size[0] / 2, y: s.y + D.g + 1, z: s.z + D.size[2] / 2 }; };
export const abs = (s, p) => ({ x: s.x + p[0], y: s.y + p[1], z: s.z + p[2] });
export const mark = (s, k) => { const m = SITES[s.t].marks.find(x => x.k === k); return m && { ...m, pos: abs(s, m.p) }; };
export const nameAt = s => s.n ?? placeOf(s.t)?.n ?? s.t;
export const isTown = s => !!REGION[s.t];
/** The built place that contains a position (margin in blocks), or undefined. */
export function at(dimId, p, pad = 0) { for (const s of list()) { if (!s.up || (s.d ?? DIMS.overworld) !== dimId) continue; const D = SITES[s.t].size; if (p.x >= s.x - pad && p.x < s.x + D[0] + pad && p.z >= s.z - pad && p.z < s.z + D[2] + pad && p.y >= s.y - 6 && p.y < s.y + D[1] + 12) return s; } }
const LIQ = /water|lava|bubble|seagrass|kelp/, TREE = /log|leaves|wood|vine|mushroom|bamboo|cocoa|bee|hanging|snow_layer|stem|roots|flower|grass$|fern|bush|cactus|moss_carpet|litter/;
/** Solid ground height at a column, ignoring trees. wet: how far liquid sits above it. */
export const survey = (dim, x, z) => { try { return survey0(dim, x, z); } catch { return null; } };
function survey0(dim, x, z) {
  let b; try { b = dim.getTopmostBlock({ x, z }); } catch { return null; } if (!b) return null; for (let i = 0; i < 48 && b && (b.isAir || TREE.test(b.typeId) && !/mushroom_block|mycelium/.test(b.typeId)); i++) b = b.below(); if (!b) return null;
  let y = b.y, a = b.above(); if (y < 62 && dim.id === "minecraft:overworld") { const q = dim.getBlock({ x, y: 62, z }); if (q?.isLiquid) return { y: 62, wet: 1 }; } if (!a || !(a.isLiquid || a.isWaterlogged || LIQ.test(a.typeId))) return { y, wet: 0 }; for (let i = 0; i < 80 && a && (a.isLiquid || a.isWaterlogged || LIQ.test(a.typeId)); i++) { y = a.y; a = a.above(); } return { y, wet: 1 };
}
// ---- planning ----------------------------------------------------------------------------------------------------------
const WET = ["ocean", "river", "deep_ocean", "cold_ocean", "lukewarm_ocean"];
function* planner() {
  worldDoc().sites.eidra ??= { t: "eidra", k: "eidra", ...EIDRA_AT, d: DIMS.spirit }; // fixed place in its own realm; must exist before any gate can be used
  const W = worldDoc(), dim = world.getDimension("overworld"), sp = world.getDefaultSpawnLocation(), o = { x: Math.abs(sp.x) > 3e5 ? 0 : sp.x, z: Math.abs(sp.z) > 3e5 ? 0 : sp.z }, seed = hashStr(world.seed ?? "0"); W.o = o; const used = []; let i = 0;
  for (const [t, r, bio] of PLAN) {
    if (W.sites[t]) { used.push(W.sites[t]); continue; } const a0 = hash(seed, 77) * 6.283 + i * 2.39996, D = SITES[t].size; let best = null;
    const wetAt = function* (q) { let w = 0; for (const b of WET) { try { const r = dim.calculateClosestBiomeFromSeed({ x: q.x, y: 63, z: q.z }, "minecraft:" + b); if (r) { const e = distXZ(r, q); w = Math.max(w, e < D[0] * .3 ? 3.4 : e < D[0] * .55 ? 1.8 : e < D[0] * .75 ? .5 : 0); } } catch { } yield; } return w; };
    for (let k = 0; k < 7 && !(best?.s > 2.2); k++) { const a = a0 + k * 1.1 * (k % 2 ? 1 : -1), anc = { x: o.x + Math.cos(a) * r, y: 64, z: o.z + Math.sin(a) * r }; const cand = [{ p: anc, s: 0 }]; for (let b = 0; b < Math.min(3, bio.length); b++) { let q; try { q = dim.calculateClosestBiomeFromSeed(anc, "minecraft:" + bio[b]); } catch { } yield; if (q) { cand.push({ p: q, s: 3 - b * .4 - distXZ(q, anc) / 400 }); if (b === 0 && distXZ(q, anc) < 200) break; } } for (const c of cand) { const near = used.some(u => distXZ(centre(u), c.p) < 170 + Math.max(...D) / 2); c.s -= near ? 9 : yield* wetAt(c.p); if (!best || c.s > best.s) best = c; } }
    const s = { t, x: Math.round(best.p.x - D[0] / 2), z: Math.round(best.p.z - D[2] / 2), y: 60, k: t }; W.sites[t] = s; used.push(s); touchWorld(); i++; yield;
  }
  W.planned = 1; touchWorld(); flushWorld(); emit("planned");
}
/** Small places, one candidate per grid cell. Returns the plan or null when the cell is empty. */
function cell(cx, cz) {
  const seed = hashStr(world.seed ?? "0"), h = hash(seed, cx, cz, 5); if (h > .82) return null; const k = `g${cx}_${cz}`; const o = worldDoc().o ?? { x: 0, z: 0 }, x = cx * CELL + 60 + Math.floor(hash(seed, cx, cz, 1) * (CELL - 120)), z = cz * CELL + 60 + Math.floor(hash(seed, cx, cz, 2) * (CELL - 120)), far = Math.hypot(x - o.x, z - o.z);
  let t = h < .26 ? "wayshrine" : h < .42 ? "ruined_tower" : h < .56 ? "goblin_camp" : h < .7 ? "bandit_camp" : null; if (!t) { const L = ["goblin_den", "slime_hollow", "crypt", "arcane_vault", "infernal_pit"], m = clamp(Math.floor((far - 300) / 420), 0, 4); t = far < 400 ? "wayshrine" : L[Math.floor(hash(seed, cx, cz, 3) * (m + 1))]; }
  const D = SITES[t].size; return { t, k, x: x - (D[0] >> 1), z: z - (D[2] >> 1), y: 60 };
}
// ---- building ----------------------------------------------------------------------------------------------------------
const PLAYER_BLOCKS = ["bed", "crafting_table", "furnace", "lit_furnace", "blast_furnace", "smoker", "enchanting_table", "anvil", "brewing_stand", "oak_planks", "spruce_planks", "birch_planks", "beacon", "ender_chest", "glass", "torch", "standing_sign", "lectern", "barrel", "white_wool", "bricks", "brick_block"].map(b => "minecraft:" + b);
let seq = 0; const busy = new Set(); const lanes = new Map(); // one building queue per dimension, so an arrival never waits for a town
export const building = () => busy.size;
/** Makes sure a place exists. Resolves true once it is standing. */
export function raise(s, force) { if (s.up) return Promise.resolve(true); if (s.no && !force) return Promise.resolve(false); const L = s.d ?? DIMS.overworld, q = lanes.get(L) ?? Promise.resolve(); if (busy.has(s.k)) return q.then(() => !!s.up); busy.add(s.k); const run = q.then(() => build(s, force)).catch(e => { report("raise " + s.t, e); return false; }).finally(() => busy.delete(s.k)); lanes.set(L, run); return run; }
export async function hold(id, dim, from, to) {
  // The engine's promise can stay pending when areas overlap one that was just released, so loading is confirmed by asking for the chunks.
  const T = world.tickingAreaManager, okAll = () => { for (let x = from.x; ; x = Math.min(to.x, x + 16)) { for (let z = from.z; ; z = Math.min(to.z, z + 16)) { if (!dim.isChunkLoaded({ x, y: 64, z })) return false; if (z >= to.z) break; } if (x >= to.x) break; } return true; };
  for (let t = 0; t < 3; t++) { if (T.hasTickingArea(id)) { T.removeTickingArea(id); await wait(6); } T.createTickingArea(id, { dimension: dim, from, to }).catch(e => report("tickingarea", e)); for (let i = 0; i < 90; i++) { await wait(2); if (okAll()) return true; } }
  return false;
}
export const release = id => { try { if (world.tickingAreaManager.hasTickingArea(id)) world.tickingAreaManager.removeTickingArea(id); } catch { } };
async function build(s, force) {
  const D = SITES[s.t], [sx, sy, sz] = D.size, dim = dimOf(s), own = !!s.d || !!REGION[s.t]?.sky || !!REGION[s.t]?.deep, id = "isk_b" + (seq = (seq + 1) % 1000), slack = own ? 0 : D.size[0] > 60 ? 24 : 32, major = !/^g-?\d/.test(s.k);
  try {
    if (!await hold(id, dim, { x: s.x - slack, y: 0, z: s.z - slack }, { x: s.x + sx + slack, y: 0, z: s.z + sz + slack })) throw new Error("area did not load");
    if (!own) {
      const E0 = D.ent ?? [4, 4, sx - 4, sz - 4], N = 6, best = { c: 1e9 }, H = new Map(), h = (x, z) => { const k = x + "," + z; let v = H.get(k); if (v === undefined) H.set(k, v = survey(dim, x, z)); return v; };
      for (let ox = -slack; ox <= slack; ox += 8) { for (let oz = -slack; oz <= slack; oz += 8) { const ys = []; let wet = 0, miss = 0; for (let i = 0; i <= N; i++) for (let j = 0; j <= N; j++) { const q = h(Math.round((s.x + ox + E0[0] + (E0[2] - E0[0]) * i / N) / 4) * 4, Math.round((s.z + oz + E0[1] + (E0[3] - E0[1]) * j / N) / 4) * 4); if (!q) { miss++; continue; } ys.push(q.y); if (q.wet) wet++; } if (ys.length < 20) continue; ys.sort((a, b) => a - b); const med = ys[ys.length >> 1], spread = ys.reduce((a, y) => a + Math.min(20, Math.abs(y - med)), 0) / ys.length, c = spread + wet / ys.length * 14 + Math.hypot(ox, oz) * .02; if (c < best.c) Object.assign(best, { c, ox, oz, y: Math.round(ys[Math.floor(ys.length * .55)]), wet: wet / ys.length }); } await wait(1); }
      s.sv = [best.c | 0, +(best.wet ?? 0).toFixed(2)]; if (best.c > 1e8) throw new Error("no survey"); if (!force && !major && (best.wet > .3 || best.c > 9)) { s.no = 1; touchWorld(); return false; }
      if (major && best.wet > .3 && (s.tries ?? 0) < 5) { if (!s.bw || best.wet < s.bw[0]) s.bw = [best.wet, s.x, s.z]; const t = s.tries = (s.tries ?? 0) + 1, a = hash(hashStr(s.t), t) * 6.283, o0 = s.o0 ??= [s.x, s.z]; s.x = Math.round(o0[0] + Math.cos(a) * (150 + t * 45)); s.z = Math.round(o0[1] + Math.sin(a) * (150 + t * 45)); if (t === 5 && s.bw) { s.x = s.bw[1]; s.z = s.bw[2]; } touchWorld(); release(id); await wait(12); return await build(s, force); } if (best.wet > .3) best.y = Math.max(best.y, 63); s.x += best.ox; s.z += best.oz; s.y = clamp(best.y, 40, 180) - D.g;
      const v = new BlockVolume({ x: s.x, y: s.y + D.g - 2, z: s.z }, { x: s.x + sx - 1, y: s.y + D.g + 24, z: s.z + sz - 1 }); if (!force) { let used = false; try { used = dim.containsBlock(v, { includeTypes: PLAYER_BLOCKS }, true); } catch { } if (used) { if (!major) { s.no = 1; touchWorld(); return false; } s.shift = (s.shift ?? 0) + 1; s.x += 180; s.z += s.shift % 2 ? 120 : -200; touchWorld(); if (s.shift < 6) { release(id); await wait(12); return await build(s, force); } s.no = 1; touchWorld(); return false; } }
    }
    touchWorld(); let n = 0;
    for (const [name, tx, ty, tz] of D.tiles) { const from = { x: s.x + tx, y: s.y + ty, z: s.z + tz }; for (let i = 0; i < 100 && !dim.isChunkLoaded(from); i++) await wait(2); world.structureManager.place(name, dim, from, { includeEntities: false }); if (++n % 1 === 0) await wait(2); }
    if (REGION[s.t]?.gate) void 0; s.up = now() + 1; s.b = 1; touchWorld(); flushWorld(); await wait(4); clean(dim, s); emit("raised", s); return true;
  } finally { release(id); }
}
/** Drops from trees and grass that were replaced, and vanilla animals trapped in walls. */
function clean(dim, s) { const D = SITES[s.t].size; try { for (const e of dim.getEntities({ type: "minecraft:item", location: { x: s.x, y: s.y, z: s.z }, volume: { x: D[0], y: D[1], z: D[2] } })) if (e.getDynamicProperty("isk:own") === undefined && !playerNear(e)) e.remove(); } catch { } }
const playerNear = e => e.dimension.getPlayers({ location: e.location, maxDistance: 12 }).length > 0;
/** The realm behind a gate: aetherreach floats over its skywell, umbraholt lies under its deepgate. */
export function realmOf(gateSite) { const g = SITES[gateSite.t].marks.find(m => m.to); if (!g) return null; if (g.to === "eidra") return get("eidra"); const W = doc(); if (!W[g.to]) { const D = SITES[g.to].size, c = centre(gateSite); W[g.to] = { t: g.to, k: g.to, x: Math.round(c.x - D[0] / 2), z: Math.round(c.z - D[2] / 2), y: REGION[g.to].sky ? 214 : -58 }; touchWorld(); } return W[g.to]; }
export const gateOf = realm => { const g = REGION[realm.t]?.gate; return g && get(g); };
/** Nearest place matching a filter. */
export function nearest(p, f = () => true) { let b, bd = 1e12; for (const s of list()) { if ((s.d && s.d !== p.dimension.id) || s.no || !f(s)) continue; const d = distXZ(centre(s), p.location); if (d < bd) { bd = d; b = s; } } return b && { s: b, d: bd }; }
export const knows = (s, k) => !!s.d.flags["at_" + k];
const near = (p, s) => { const D = SITES[s.t].size, c = centre(s); return distXZ(c, p.location) - Math.max(D[0], D[2]) / 2; };
let plan = null, ci = 0;
export function start() {
  world.afterEvents.worldLoad.subscribe(() => { if (!worldDoc().planned) { const j = system.runJob(planner()); void j; } });
  every(20, () => {
    const W = worldDoc(); if (W.cfg.structures === false) return; const L = [...all()].filter(s => s.p.isValid && s.d.origin && !s.scene); if (!L.length) return; const s = L[ci++ % L.length], p = s.p, id = p.dimension.id;
    if (W.planned && id === "minecraft:overworld") { const cx = Math.floor(p.location.x / CELL), cz = Math.floor(p.location.z / CELL); for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) { const k = `g${cx + a}_${cz + b}`; if (W.sites[k] || (W.empty ??= {})[k]) continue; const c = cell(cx + a, cz + b), D = c && SITES[c.t].size; if (!c || list().some(o => !o.d && distXZ(centre(o), centre(c)) < 90 + (Math.max(...SITES[o.t].size) + Math.max(...D)) / 2)) W.empty[k] = 1; else W.sites[k] = c; touchWorld(); } }
    if (busy.size) return; let b = null, bd = 1e9; for (const x of list()) { if (x.up || x.no || (x.d ?? DIMS.overworld) !== id) continue; if (REGION[x.t]?.sky || REGION[x.t]?.deep || x.d) continue; const d = near(p, x); if (d < (/^g-?\d/.test(x.k) ? 100 : 130) && d < bd) { bd = d; b = x; } } if (b) raise(b);
  }, "sites");
}
void [plan, isPlayer, after, alive, PLACE, DUNGEON];
