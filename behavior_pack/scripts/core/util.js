// Shared maths, random and scheduling helpers. No gameplay rules live here.
import { system, world } from "@minecraft/server";
export const V = (x, y, z) => ({ x, y, z });
export const add = (a, b, k = 1) => ({ x: a.x + b.x * k, y: a.y + b.y * k, z: a.z + b.z * k });
export const sub = (a, b) => ({ x: a.x - b.x, y: a.y - b.y, z: a.z - b.z });
export const mul = (a, k) => ({ x: a.x * k, y: a.y * k, z: a.z * k });
export const len = a => Math.hypot(a.x, a.y, a.z);
export const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z);
export const distXZ = (a, b) => Math.hypot(a.x - b.x, a.z - b.z);
export const norm = a => { const l = len(a) || 1; return { x: a.x / l, y: a.y / l, z: a.z / l }; };
export const flat = a => { const l = Math.hypot(a.x, a.z) || 1; return { x: a.x / l, y: 0, z: a.z / l }; };
export const dot = (a, b) => a.x * b.x + a.y * b.y + a.z * b.z;
export const up = (a, h) => ({ x: a.x, y: a.y + h, z: a.z });
export const block = a => ({ x: Math.floor(a.x), y: Math.floor(a.y), z: Math.floor(a.z) });
export const rotY = (d, deg) => { const r = deg * Math.PI / 180, c = Math.cos(r), s = Math.sin(r); return { x: d.x * c - d.z * s, y: d.y, z: d.x * s + d.z * c }; };
export const yawOf = d => Math.atan2(-d.x, d.z) * 180 / Math.PI;
export const clamp = (v, a, b) => v < a ? a : v > b ? b : v;
export const lerp = (a, b, t) => a + (b - a) * t;
export const rnd = (a = 1, b) => b === undefined ? Math.random() * a : a + Math.random() * (b - a);
export const irnd = (a, b) => Math.floor(rnd(a, b + 1));
export const chance = p => Math.random() < p;
export const pick = a => a[Math.floor(Math.random() * a.length)];
export const shuffle = a => { const r = [...a]; for (let i = r.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [r[i], r[j]] = [r[j], r[i]]; } return r; };
export const weighted = (items, w) => { let t = 0; for (const i of items) t += w(i); let r = Math.random() * t; for (const i of items) { r -= w(i); if (r <= 0) return i; } return items[items.length - 1]; };
// deterministic hash in [0,1): same inputs give the same result on every world load
export const hash = (...n) => { let h = 2166136261; for (const v of n) { h ^= (v | 0) + 0x9e3779b9; h = Math.imul(h ^ (h >>> 15), 2246822519); h = Math.imul(h ^ (h >>> 13), 3266489917); h ^= h >>> 16; } return (h >>> 0) / 4294967296; };
export const hashStr = s => { let h = 7; for (let i = 0; i < s.length; i++) h = Math.imul(h, 31) + s.charCodeAt(i) | 0; return h; };
export const now = () => system.currentTick;
export const day = () => Math.floor(world.getAbsoluteTime() / 24000);
export const title = s => s.replace(/_/g, " ").replace(/\b\w/g, c => c.toUpperCase());
export const roman = n => ["", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"][n] ?? String(n);
export const num = n => n >= 1e6 ? (n / 1e6).toFixed(1) + "M" : n >= 1e4 ? (n / 1e3).toFixed(1) + "k" : String(Math.round(n));
export const secs = t => t >= 1200 ? `${Math.ceil(t / 1200)}m` : `${Math.ceil(t / 20)}s`;
export const pct = v => `${Math.round(v * 100)}%`;
export const bar = (v, n, on = "§a", off = "§8", ch = "|") => { const k = clamp(Math.round(v * n), 0, n); return on + ch.repeat(k) + off + ch.repeat(n - k); };
export const alive = e => { try { return !!e && e.isValid && (e.getComponent("minecraft:health")?.currentValue ?? 1) > 0; } catch { return false; } };
export const hpOf = e => { try { return e.getComponent("minecraft:health"); } catch { return undefined; } };
export const isPlayer = e => e?.typeId === "minecraft:player";
export const short = id => id.startsWith("isekai:") ? id.slice(7) : id;
const seen = new Map();
/** Logs an error once per place so a fault can never flood the content log. */
export function report(where, e) { const k = where + String(e); const n = (seen.get(k) ?? 0) + 1; seen.set(k, n); if (n <= 3) console.warn(`[isekai] ${where}: ${e} ${e?.stack ?? ""}`); }
export const errors = () => [...seen.entries()];
export const guard = (where, fn) => (...a) => { try { const r = fn(...a); if (r && typeof r.catch === "function") r.catch(e => report(where, e)); return r; } catch (e) { report(where, e); } };
export const after = (t, fn, where = "later") => system.runTimeout(guard(where, fn), Math.max(0, Math.round(t)));
export const soon = (fn, where = "soon") => system.run(guard(where, fn));
export const every = (t, fn, where = "every") => system.runInterval(guard(where, fn), t);
export const wait = t => system.waitTicks(Math.max(1, Math.round(t)));
export const loaded = (dim, p) => { try { return dim.isChunkLoaded(p); } catch { return false; } };
/** First standable spot at or near p (feet position), searching a few blocks up then down. */
export function ground(dim, p, upN = 4, downN = 10) {
  try {
    const x = Math.floor(p.x), z = Math.floor(p.z), y0 = Math.floor(p.y);
    for (let i = 0; i <= upN + downN; i++) { const y = y0 + upN - i; const b = dim.getBlock({ x, y, z }); if (!b) return undefined; if (!b.isAir && !b.isLiquid && isSolid(b)) { const a = b.above(1), c = b.above(2); if ((!a || !isSolid(a)) && (!c || !isSolid(c))) return { x: p.x, y: y + 1, z: p.z }; } }
  } catch { }
  return undefined;
}
const SOFT = /air|water|lava|short_grass|tall_grass|fern|flower|sapling|torch|carpet|snow_layer|vine|mushroom$|dead_bush|bush|roots|sprouts|sugar_cane|kelp|seagrass|button|pressure|sign|rail|poppy|dandelion|tulip|orchid|allium|bluet|daisy|cornflower|lily|petals|leaf_litter|wildflowers|light_block|lantern|chain|wheat|carrots|potatoes|beetroot|fire/;
const solidCache = new Map();
export function isSolid(b) { const id = b.typeId; let v = solidCache.get(id); if (v === undefined) solidCache.set(id, v = !SOFT.test(id)); return v; }
/** Is there a clear line between two points? */
export function clear(dim, a, b) { const d = sub(b, a), l = len(d); if (l < .6) return true; try { return !dim.getBlockFromRay(a, norm(d), { maxDistance: l, includePassableBlocks: false, includeLiquidBlocks: false }); } catch { return true; } }
