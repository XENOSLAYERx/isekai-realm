// Every particle, sound and camera cue goes through here. Effects are sent per viewer so each player's quality
// settings apply; `tele` effects always reach everyone in range at full strength.
import { MolangVariableMap, world } from "@minecraft/server";
import { view, allow, M } from "../performance/engine.js";
import { clamp, dist, isPlayer, norm, rnd, sub, up, yawOf, after, alive } from "../core/util.js";
const hexCache = new Map();
export const rgb = h => { let c = hexCache.get(h); if (!c) { const n = parseInt(h.slice(1), 16); c = { red: (n >> 16) / 255, green: (n >> 8 & 255) / 255, blue: (n & 255) / 255 }; hexCache.set(h, c); } return c; };
export const EL = { fire: "#ff7a2a", water: "#3aa8ff", wind: "#9af0c0", earth: "#c89858", lightning: "#ffe85a", ice: "#a0ecff", light: "#fff2a8", darkness: "#7a3ad0", space: "#8a6aff", gravity: "#b04aff", time: "#e8c868", healing: "#7aff9a", summoning: "#5ae0d0", necromancy: "#6affa0", blood: "#e02a48", spirit: "#8ae8ff", chaos: "#ff4ad0", physical: "#f4f0e4" };
const LIFE = { circle: 1, field: 1, charge: 1 };
function mol(q, o) {
  const m = new MolangVariableMap(); m.setFloat("variable.q", q); m.setFloat("variable.s", o.s ?? 1); m.setFloat("variable.t", o.t ?? 1); m.setFloat("variable.a", o.a ?? 0); m.setFloat("variable.w", o.w ?? 1);
  m.setVector3("variable.d", o.d ?? { x: 0, y: 1, z: 0 }); m.setColorRGB("variable.c", rgb(o.c ?? "#ffffff")); return m;
}
/** p(dim, "fire_burst", pos, {s,t,a,w,d,c}, cat, cost, only) */
export function p(dim, name, pos, o = {}, cat = "skill", cost = 1, only) {
  const cache = new Map(), id = "isekai:" + name;
  for (const pl of only ? [only] : world.getAllPlayers()) {
    if (!pl.isValid || pl.dimension.id !== dim.id) continue; const l = pl.location, d2 = (l.x - pos.x) ** 2 + (l.y - pos.y) ** 2 + (l.z - pos.z) ** 2; if (d2 > 4096) continue;
    let q = 1; if (cat !== "tele") { q = allow(view(pl), cat, cost, d2); if (!q) continue; }
    const k = Math.round(q * 20); let m = cache.get(k); if (!m) cache.set(k, m = mol(q, o)); try { pl.spawnParticle(id, pos, m); } catch { }
  }
}
export const el = (dim, e, kind, pos, o = {}, cat, cost) => { if (e === "physical" || !e) { if (kind === "burst" || kind === "ring" || kind === "sig") p(dim, "hit_spark", pos, { c: EL.physical, ...o }, cat, cost); return; } p(dim, `${e}_${kind}`, pos, o, cat, cost ?? (LIFE[kind] ? 1 : 1)); };
export const line = (dim, name, a, b, step, o, cat) => { const d = sub(b, a), l = Math.hypot(d.x, d.y, d.z), n = Math.max(1, Math.floor(l / step)); for (let i = 0; i <= n; i++) p(dim, name, { x: a.x + d.x * i / n, y: a.y + d.y * i / n, z: a.z + d.z * i / n }, o, cat, .5); };
export const link = (dim, a, b, c, cat) => { const d = sub(b, a); p(dim, "link", a, { d, c }, cat); };
// ---- telegraphs: never culled ----
export const TC = "#ff3a2a";
export const disc = (dim, pos, r, t, c = TC) => { p(dim, "tele_disc", pos, { s: r, t: t / 20, c }, "tele"); p(dim, "tele_fill", pos, { s: r, t: t / 20, c }, "tele"); };
export const lane = (dim, pos, dir, l, w, t, c = TC) => { p(dim, "tele_lane", { x: pos.x + dir.x * l / 2, y: pos.y, z: pos.z + dir.z * l / 2 }, { s: l / 2, w: w / 2, t: t / 20, a: yawOf(dir), c }, "tele"); };
export const bang = (dim, pos) => p(dim, "tele_bang", pos, {}, "tele");
// ---- sound ----
export function snd(dim, id, pos, v = 1, pitch = 1) { const n = id.includes(":") || id.includes(".") && !id.startsWith("isk") ? id : "isk." + id; for (const pl of world.getAllPlayers()) { if (!pl.isValid || pl.dimension.id !== dim.id) continue; const d = dist(pl.location, pos); if (d > 40) continue; const k = view(pl).set.sound ?? 1; if (k <= 0) continue; try { pl.playSound(n, { location: pos, volume: v * k, pitch: clamp(pitch * rnd(.96, 1.04), .3, 2) }); } catch { } } }
export function ui(pl, id, v = 1, pitch = 1) { try { const k = view(pl).set.sound ?? 1; if (k > 0) pl.playSound(id.includes(".") && !id.startsWith("isk") ? id : "isk." + id, { volume: v * k, pitch }); } catch { } }
// ---- camera ----
export function shake(dim, pos, r, i, t) { for (const pl of world.getAllPlayers()) if (pl.isValid && pl.dimension.id === dim.id) { const d = dist(pl.location, pos); if (d < r) shakeP(pl, i * (1 - d / r * .7), t); } }
export function shakeP(pl, i, t) { if (!view(pl).set.shake) return; try { pl.runCommand(`camerashake add @s ${clamp(i, .02, 1).toFixed(2)} ${t.toFixed(2)} positional`); } catch { } }
export function fade(pl, c, i, h, o) { try { const k = rgb(c); pl.camera.fade({ fadeColor: k, fadeTime: { fadeInTime: i, holdTime: h, fadeOutTime: o } }); } catch { } }
export const anim = (e, name) => { try { if (e.isValid) e.playAnimation(`animation.isekai.${name}`, { blendOutTime: .12 }); } catch { } };
export const pa = (pl, name) => anim(pl, "player." + name);
/** Aura that follows an entity until `until()` is false. */
export function aura(e, names, c, every, until, cat = "form") { const f = () => { if (!alive(e) || !until()) return; const n = names[Math.floor(Math.random() * names.length)]; p(e.dimension, n, e.location, { c, s: 1, t: 1 }, cat); after(every, f, "aura"); }; f(); }
