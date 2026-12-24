// Who can hit whom. One place decides hostility so skills, projectiles, AI and summons always agree.
import { GameMode, world } from "@minecraft/server";
import { alive, dist, dot, isPlayer, norm, sub, up, short, clear } from "../core/util.js";
import { MOBS } from "../data/gen_mobs.js";
import { sess } from "../core/state.js";
import { mobs } from "../core/damage.js";
import { worldDoc } from "../core/store.js";
const kind = new Map();   // typeId -> hostile | passive | none
export function kindOf(e) {
  const t = e.typeId; let k = kind.get(t); if (k) return k;
  if (t === "minecraft:player") k = "player"; else if (t.startsWith("isekai:")) { const m = MOBS[short(t)]; k = m ? (m.ally ? "ally" : "hostile") : "npc"; }
  else { try { k = !e.getComponent("minecraft:health") || t === "minecraft:armor_stand" ? "none" : e.matches({ families: ["monster"] }) ? "hostile" : /villager|iron_golem|snow_golem|wandering|npc|allay/.test(t) ? "npc" : "passive"; } catch { return "none"; } }
  kind.set(t, k); return k;
}
export const ownerId = e => { try { return e.getDynamicProperty("isk:owner"); } catch { return undefined; } };
export const ownerOf = e => { const id = ownerId(e); if (!id) return null; const p = world.getEntity(id); return p && isPlayer(p) ? p : null; };
export const sameParty = (a, b) => a.id === b.id || !!(sess(a)?.party && sess(a).party === sess(b)?.party);
export const vulnerable = p => { try { const g = p.getGameMode(); return g !== GameMode.Creative && g !== GameMode.Spectator; } catch { return false; } };
export function isFoe(src, e, direct = false) {
  if (!e || e.id === src?.id || !alive(e)) return false; const k = kindOf(e); if (k === "none") return false;
  if (src && isPlayer(src)) { if (k === "hostile") return ownerId(e) !== src.id; if (k === "player") return worldDoc().cfg.pvp && !sameParty(src, e) && vulnerable(e) && !!sess(e)?.d.origin; if (k === "ally") return false; if (k === "passive") return direct && !e.hasComponent("minecraft:is_tamed"); return false; }
  const own = src && ownerId(src); if (own) return k === "hostile" && ownerId(e) !== own; // a summon
  if (k === "player") return vulnerable(e) && !sess(e)?.scene; if (k === "ally") return true; if (k === "npc") return e.typeId === "isekai:npc_guard" || e.hasTag?.("isk_escort"); if (k === "hostile") return !!ownerId(e); return false;
}
const half = e => { const m = MOBS[short(e.typeId)]; return m ? m.box[0] / 2 : .35; }; const tall = e => { const m = MOBS[short(e.typeId)]; return m ? m.box[1] : 1.8; };
export const center = e => up(e.location, tall(e) * .55); export { half, tall };
export function around(src, dim, pos, r, direct) {
  const out = []; let l; try { l = dim.getEntities({ location: pos, maxDistance: r + 2.6, excludeTypes: ["minecraft:item", "minecraft:xp_orb", "minecraft:arrow"] }); } catch { return out; }
  for (const e of l) { if (!isFoe(src, e, direct)) continue; const p = e.location, dx = p.x - pos.x, dz = p.z - pos.z, h = tall(e), dy = pos.y < p.y ? p.y - pos.y : pos.y > p.y + h ? pos.y - p.y - h : 0; if (Math.hypot(dx, dz) - half(e) <= r && dy <= Math.max(2.4, r * .8)) out.push(e); } return out;
}
export const cone = (src, dim, pos, dir, len, arc, direct) => around(src, dim, pos, len, direct).filter(e => { const d = sub(center(e), pos); d.y *= .4; const l = Math.hypot(d.x, d.z); return l < 1.2 + half(e) || dot(norm({ x: d.x, y: 0, z: d.z }), norm({ x: dir.x, y: 0, z: dir.z })) > Math.cos(arc / 2 * Math.PI / 180); });
export function inLine(src, dim, a, dir, len, wid, direct, flatOnly) {
  const mid = { x: a.x + dir.x * len / 2, y: a.y + dir.y * len / 2, z: a.z + dir.z * len / 2 }; return around(src, dim, mid, len / 2 + 1, direct).filter(e => { const c = center(e), d = sub(c, a); if (flatOnly) d.y = 0; const k = dot(d, dir); if (k < -.6 || k > len + half(e)) return false; const q = { x: d.x - dir.x * k, y: d.y - dir.y * k, z: d.z - dir.z * k }; return Math.hypot(q.x, flatOnly ? 0 : q.y * .7, q.z) <= wid / 2 + half(e) + .25; });
}
/** What the player is aiming at: exact ray first, then a gentle cone so thumbs on glass can still hit things. */
export function aim(p, range = 20) {
  const eye = p.getHeadLocation(), dir = p.getViewDirection(), s = sess(p); let best = null;
  try { for (const h of p.getEntitiesFromViewDirection({ maxDistance: range })) if (isFoe(p, h.entity, true)) { best = h.entity; break; } } catch { }
  if (!best) { let bs = .9; for (const e of around(p, p.dimension, eye, range)) { const c = center(e), d = sub(c, eye), l = dist(c, eye); if (l > range) continue; const k = dot(norm(d), dir) - l * .0012; if (k > bs && clear(p.dimension, eye, c)) { bs = k; best = e; } } }
  if (!best && s?.tgt && alive(s.tgt) && s.tgt.dimension.id === p.dimension.id && dist(s.tgt.location, p.location) < Math.min(range, 9)) best = isFoe(p, s.tgt, true) ? s.tgt : null;
  let pos; if (best) pos = { ...best.location }; else { let b; try { b = p.dimension.getBlockFromRay(eye, dir, { maxDistance: range, includePassableBlocks: false }); } catch { } if (b) { const f = b.faceLocation, k = b.block.location; pos = { x: k.x + f.x + dir.x * -.2, y: k.y + f.y + (dir.y < -.2 ? 0 : -.6), z: k.z + f.z + dir.z * -.2 }; } else pos = { x: eye.x + dir.x * range * .6, y: eye.y + dir.y * range * .6 - 1, z: eye.z + dir.z * range * .6 }; }
  return { e: best, pos, dir: best ? norm(sub(center(best), eye)) : dir, eye };
}
export function allies(p, r, self = true) { const out = self ? [p] : []; for (const q of p.dimension.getPlayers({ location: p.location, maxDistance: r })) if (q.id !== p.id && sess(q)?.d.origin && (sameParty(p, q) || !worldDoc().cfg.pvp)) out.push(q); return out; }
export const pets = p => { const o = []; for (const m of mobs.values()) if (m.owner === p.id && alive(m.e)) o.push(m.e); return o; };
