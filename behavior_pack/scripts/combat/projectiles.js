// Script-simulated projectiles: no entities, swept collision, per-player reflect/absorb. Capped so mobile servers stay smooth.
import { system } from "@minecraft/server";
import { add, alive, chance, dist, guard, isPlayer, len, mul, norm, sub, yawOf, clear, now } from "../core/util.js";
import * as fx from "../fx/fx.js";
import { around, center, half, isFoe } from "./targets.js";
import { M } from "../performance/engine.js";
const L = []; const MAX = 90; export const walls = [];
export function shoot(o) { if (L.length >= MAX) L.shift(); L.push({ life: 40, rad: .6, sp: 1.2, age: 0, hitSet: new Set(), ...o, vel: mul(norm(o.dir), o.sp ?? 1.2) }); }
export const count = () => L.length;
function near(P, p) { if (P.tgt && alive(P.tgt)) return P.tgt; let b, bd = 14; for (const e of around(P.src, P.dim, p, 13)) { const d = dist(center(e), p); if (d < bd && !P.hitSet.has(e.id) && clear(P.dim, p, center(e))) { bd = d; b = e; } } return P.tgt = b; }
function step(P) {
  if (P.src && !P.src.isValid) return false; if (++P.age > P.life) { if (P.boom && P.onEnd) P.onEnd(P.pos, P); return false; }
  if (P.home && P.age > 3) { const t = near(P, P.pos); if (t) { const w = norm(sub(center(t), P.pos)), v = norm(P.vel), k = P.home * (P.age > 8 ? 1.4 : 1); P.vel = mul(norm({ x: v.x + (w.x - v.x) * k, y: v.y + (w.y - v.y) * k, z: v.z + (w.z - v.z) * k }), P.sp); } }
  if (P.grav) P.vel.y -= P.grav; if (P.ret && P.age === Math.floor(P.life / 2)) { P.hitSet.clear(); P.back = 1; } if (P.back && P.src) P.vel = mul(norm(sub(center(P.src), P.pos)), P.sp);
  const a = P.pos, l = len(P.vel), dir = norm(P.vel), b = add(a, P.vel); let end = null;
  if (!P.back) try { const h = P.dim.getBlockFromRay(a, dir, { maxDistance: l + .2, includePassableBlocks: false, includeLiquidBlocks: false }); if (h) end = add(a, dir, Math.max(0, dist(a, add(h.block.location, h.faceLocation)) - .15)); } catch { return false; }
  for (const w of walls) if (w.until > now() && w.dim === P.dim.id && !sameSide(w, P)) { const da = side(w, a), db = side(w, b); if (da * db <= 0 && dist(w.pos, a) < w.wid / 2 + 1.5) { fx.p(P.dim, "guard", a, { s: 1, c: w.c }); return false; } }
  P.pos = end ?? b; if (P.age % (P.every ?? 1) === 0) P.draw?.(P.pos, dir, P);
  for (const e of around(P.src, P.dim, P.pos, P.rad + l * .5, P.direct)) {
    if (P.hitSet.has(e.id)) continue; const c = center(e), d = sub(c, a), k = Math.max(0, Math.min(l, d.x * dir.x + d.y * dir.y + d.z * dir.z)), q = add(a, dir, k); if (Math.abs(q.y - c.y) > half(e) + 1.1 + P.rad * .5 || Math.hypot(q.x - c.x, q.z - c.z) > half(e) + P.rad) continue;
    P.hitSet.add(e.id); if (P.catch && P.catch(e, P)) return false; P.onHit(e, q, P); if (!P.pierce) { if (P.boom) P.onEnd?.(q, P); return false; }
  }
  if (P.dead) return false; if (P.back && P.src && dist(P.pos, P.src.location) < 1.8) return false; if (end) { P.onEnd ? P.onEnd(end, P) : fx.el(P.dim, P.el, "burst", end, { s: .6 }, "combat"); return false; } return true;
}
const side = (w, p) => (p.x - w.pos.x) * w.dir.x + (p.z - w.pos.z) * w.dir.z; const sameSide = (w, P) => P.src && (isPlayer(P.src) || !isFoe(P.src, w.src));
/** Removes hostile projectiles near a point (parries, null fields). Returns how many. */
export function sweep(src, pos, r) { let n = 0; for (const P of L) if (P.src && P.src.id !== src.id && isFoe(P.src, src) && dist(P.pos, pos) < r) { P.dead = 1; P.life = 0; P.boom = 0; n++; fx.el(P.dim, P.el, "trail", P.pos, { s: .8 }, "combat"); } return n; }
export function start() { system.runInterval(guard("proj", () => { for (let i = L.length - 1; i >= 0; i--) { let k = false; try { k = step(L[i]); } catch { } if (!k) L.splice(i, 1); } M.projectiles = L.length; for (let i = walls.length - 1; i >= 0; i--) if (walls[i].until < now()) walls.splice(i, 1); }), 1); }
void chance; void yawOf;
