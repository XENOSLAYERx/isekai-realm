// Finding your way: discovery, waystones, recall, gates between realms, and the compass line on the HUD.
import { world } from "@minecraft/server";
import { SITES } from "../data/sites.js"; import { DUNGEON, REGION, placeOf } from "../data/regions.js";
import { abs, at, centre, DIMS, gateOf, get, hold, isTown, list, mark, nameAt, nearest, raise, realmOf, release } from "./sites.js";
import { alive, dist, distXZ, every, now, report, up, wait } from "../core/util.js"; import { all, cnt, sess, touch, uq } from "../core/state.js"; import { emit, on } from "../core/bus.js"; import * as fx from "../fx/fx.js"; import { menu } from "../ui/forms.js"; import { pay } from "../player/wallet.js"; import { addXp } from "../player/progress.js"; import { give, take } from "../core/items.js"; import { worldDoc, touchWorld } from "../core/store.js";
const ok = s => s.p.isValid && alive(s.p);
/** Moves a player with an effect at both ends. Never drops them into unloaded ground. */
export async function travel(s, dimId, pos, o = {}) {
  const p = s.p, from = p.dimension; if (s.moving) return false; if (s.escort) { s.msg = { t: `§e${s.escort} won't step through that. Walk with them, or abandon the contract.`, until: now() + 80 }; fx.ui(p, "ui_deny", .6); return false; } s.moving = 1; const l0 = { ...p.location }, c = o.c ?? "#8a9aff";
  try {
    if (o.cast) { const n = o.cast; p.inputPermissions.setPermissionCategory(2, false); fx.pa(p, "awaken"); fx.p(from, "space_circle", up(l0, .06), { s: 1.8, t: n / 20 }); fx.snd(from, "summon", l0, .8, 1.1); for (let i = 0; i < n; i += 5) { await wait(5); if (!ok(s)) return false; fx.p(from, "sigil_hero_rise", up(l0, .1), { s: 1.1, t: .6, c }, "cosmetic"); if (now() - (s.lastHurt ?? -99) < 6) { s.msg = { t: "§cInterrupted.", until: now() + 40 }; return false; } } }
    fx.fade(p, o.fade ?? "#10101c", .3, o.hold ?? .7, .7); await wait(7); if (!ok(s)) return false; const dim = world.getDimension(dimId), id = "isk_t" + p.id.replace(/\W/g, ""); let held = false; try { if (!dim.isChunkLoaded(pos)) held = await hold(id, dim, { x: pos.x - 16, y: 0, z: pos.z - 16 }, { x: pos.x + 16, y: 0, z: pos.z + 16 }); } catch (e) { report("travel hold", e); }
    p.teleport(pos, { dimension: dim, rotation: o.yaw === undefined ? undefined : { x: 0, y: o.yaw } }); if (held) world.getDimension(dimId) && (async () => { await wait(60); release(id); })(); await wait(6); if (!p.isValid) return false; fx.p(p.dimension, "space_burst", up(p.location, 1), { s: 1.4 }); fx.snd(p.dimension, "blink", p.location, .9, 1); emit("travelled", s, dimId, pos); return true;
  } finally { s.moving = 0; try { if (!s.scene) p.inputPermissions.setPermissionCategory(2, true); } catch { } }
}
export async function goSite(s, x, o = {}) { if (!x.up) { s.msg = { t: "§7The way is still forming...", until: now() + 100 }; if (!await raise(x, true)) return false; } const a = mark(x, o.at ?? "arrive") ?? { pos: centre(x), yaw: 0 }; return travel(s, x.d ?? DIMS.overworld, a.pos, { yaw: a.yaw ?? 0, ...o }); }
// ---- discovery ---------------------------------------------------------------------------------------------------------
export const place = t => placeOf(t);
export function discover(s, x) {
  const k = "at_" + x.k, F = s.d.flags; if (F[k] || x.t === "threshold") return false; F[k] = 1; const R = REGION[x.t], D = DUNGEON[x.t], p = s.p, w = uq(s, "world_walker") ? 3 : 1; if (R) F["reg_" + x.t] = 1; cnt(s, "sites"); touch(s); const xp = addXp(s, (R ? 60 : D ? 45 : 18) * w * (1 + s.d.lvl * .12)); const P = placeOf(x.t);
  if (R) p.onScreenDisplay.setTitle(`§l${R.n}`, { subtitle: `§7${R.t}`, fadeInDuration: 12, stayDuration: 60, fadeOutDuration: 20 }); else if (D) p.onScreenDisplay.setTitle(`§c${D.n}`, { subtitle: `§7${D.d}`, fadeInDuration: 10, stayDuration: 50, fadeOutDuration: 16 }); else s.msg = { t: `§bDiscovered: §f${nameAt(x)}`, until: now() + 60 };
  p.sendMessage(`§8[§bMap§8] §f${nameAt(x)}§7 added to your map. §a+${xp} XP`); fx.ui(p, R || D ? "title" : "skill_up", .7, 1); emit("discover", s, x); return true;
}
function welcome(s, x) { const R = REGION[x.t]; if (!R || s.where === x.k) return; s.p.onScreenDisplay.setTitle(" ", { subtitle: `§7${R.n}`, fadeInDuration: 10, stayDuration: 30, fadeOutDuration: 14 }); }
// ---- waystones -----------------------------------------------------------------------------------------------------------
const wayPos = x => { const m = mark(x, "way"); return m && { x: m.pos.x + .5, y: m.pos.y, z: m.pos.z + 1.9 }; };
export const costTo = (s, x) => uq(s, "world_walker") ? 0 : Math.round(6 + (x.d || s.p.dimension.id !== DIMS.overworld ? 25 : distXZ(centre(x), s.p.location) * .02) * (1 + s.d.lvl * .02));
export function attune(s, x) { if (!x || s.d.way.includes(x.k)) return false; s.d.way.push(x.k); touch(s); const m = mark(x, "way"); fx.p(s.p.dimension, "sigil_hero", up(m.pos, .06), { s: 2, t: 1.6, c: "#8a9aff" }, "form"); fx.snd(s.p.dimension, "ready", m.pos, 1, 1); s.p.sendMessage(`§8[§bWaystone§8] §7Attuned to §f${nameAt(x)}§7. You can return here from any waystone.`); emit("attune", s, x); return true; }
export async function wayMenu(s, here) {
  const p = s.p, L = s.d.way.map(get).filter(x => x?.up && x.k !== here?.k).sort((a, b) => !!b.d - !!a.d || distXZ(centre(a), p.location) - distXZ(centre(b), p.location)); const home = here && s.d.home !== here.k;
  await menu(p, "Waystone", [{ h: here ? nameAt(here) : "Waystone" }, L.length ? `§7Choose where to step out. You carry §6${Math.floor(s.d.gold)}§7 crowns.` : "§7No other waystone knows your name yet. Touch the ones you pass; every town and many roadside shrines have one."], [home && { t: "Set as home\n§8Recall Crystals and respawn lead here", i: "m_map", f: () => { s.d.home = here.k; touch(s); try { const w = wayPos(here); p.setSpawnPoint({ dimension: p.dimension, x: Math.floor(w.x), y: Math.floor(w.y), z: Math.floor(w.z) }); } catch (e) { report("spawnpoint", e); } fx.ui(p, "ready", .8, 1); s.msg = { t: `§aHome set: ${nameAt(here)}`, until: now() + 50 }; } }, ...L.map(x => { const c = costTo(s, x); return { t: `${nameAt(x)}\n§8${x.d || p.dimension.id !== (x.d ?? DIMS.overworld) ? "another realm" : Math.round(distXZ(centre(x), p.location)) + " blocks"} - ${c ? c + " crowns" : "free"}`, i: isTown(x) ? "m_waystone" : "m_map", f: async () => { if (!pay(s, c)) { s.msg = { t: "§cNot enough crowns.", until: now() + 40 }; fx.ui(p, "ui_deny"); return; } if (!await travel(s, x.d ?? DIMS.overworld, wayPos(x), { cast: 20, yaw: 180 }) && p.isValid) s.d.gold += c; } }; }), { t: "Close", i: "m_back" }]);
}
export async function recall(s, free) {
  const x = get(s.d.home) ?? get(s.d.way.at(-1)) ?? get("aldermoor"); if (!x) { s.msg = { t: "§7Nothing answers.", until: now() + 40 }; return false; } if (now() - s.combat < 100 && s.combat) { s.msg = { t: "§cNot while fighting.", until: now() + 40 }; return false; } if (!free && !take(s.p, "isekai:recall_crystal", 1)) return false; const r = x.up && wayPos(x) ? await travel(s, x.d ?? DIMS.overworld, wayPos(x), { cast: 40, yaw: 180 }) : await goSite(s, x, { cast: 40 }); if (!r && !free && s.p.isValid) { give(s.p, "isekai:recall_crystal"); } return r;
}
// ---- gates ---------------------------------------------------------------------------------------------------------------
function gates(s) {
  const p = s.p, x = at(p.dimension.id, p.location, 2); if (!x) { s.gt = 0; return; } const M = SITES[x.t].marks, g = M.find(m => (m.k === "gate" && m.to) || m.k === "down"); if (!g) return; const pos = abs(x, g.p); if (dist(p.location, pos) > 2.6) { s.gt = 0; s.gl = 0; return; } if (s.gl) return; s.gt = (s.gt ?? 0) + 1; const to = g.to ? realmOf(x) : gateOf(x); if (!to) return;
  fx.p(p.dimension, "space_circle", up(pos, .06), { s: 2.2, t: .6 }); s.msg = { t: `§d${g.to ? REGION[g.to].n : nameAt(to)} §7- hold still...`, until: now() + 15 }; if (s.gt >= 5) { s.gt = 0; s.gl = 1; goSite(s, to, { fade: g.to ? "#ffffff" : "#10101c" }); }
}
// ---- compass --------------------------------------------------------------------------------------------------------------
const ARW = ["^", "/^", ">", "\\v", "v", "v/", "<", "^\\"];
/** Direction words read better on small screens than exact angles. */
export function heading(p, to) { const l = p.location, d = Math.hypot(to.x - l.x, to.z - l.z), a = Math.atan2(-(to.x - l.x), to.z - l.z) * 180 / Math.PI - p.getRotation().y, k = Math.round(((a % 360) + 360) % 360 / 45) % 8; return { d, k, t: ["ahead", "ahead-right", "right", "behind-right", "behind", "behind-left", "left", "ahead-left"][k], g: String.fromCharCode(0xe170 + k), a: ARW[k] }; }
export function target(s) { if (s.d.track?.p) return s.d.track; if (uq(s, "world_walker")) { const n = nearest(s.p, x => !s.d.flags["at_" + x.k]); if (n) return { n: "Undiscovered: " + (placeOf(n.s.t)?.n ?? "?"), p: centre(n.s), d: n.s.d ?? DIMS.overworld }; } return null; }
export const track = (s, x, label) => { const c = centre(x); s.d.track = { n: label ?? nameAt(x), p: { x: c.x, y: c.y, z: c.z }, d: x.d ?? DIMS.overworld, k: x.k }; touch(s); };
export const untrack = s => { s.d.track = null; touch(s); };
export function start() {
  let i = 0; every(5, () => { const L = [...all()]; if (!L.length) return; for (const s of L) if (s.p.isValid && s.d.origin && !s.scene && !s.moving && (i % 2 === 0)) gates(s); const s = L[(i++ >> 1) % L.length]; if (!s.p.isValid || !s.d.origin || s.scene) return; const x = at(s.p.dimension.id, s.p.location, -4); if (x) { if (!discover(s, x)) welcome(s, x); s.where = x.k; const w = SITES[x.t].marks.find(m => m.k === "way"); if (w && dist(abs(x, w.p), s.p.location) < 7) attune(s, x); } else s.where = null; const t = s.d.track; if (t?.k && get(t.k)) { const c = centre(get(t.k)); if (c.x !== t.p.x || c.z !== t.p.z) { t.p = c; touch(s); } } if (t?.p && !t.q && t.d === s.p.dimension.id && distXZ(t.p, s.p.location) < 14) { s.msg = { t: `§aArrived: ${t.n}`, until: now() + 50 }; untrack(s); } }, "travel");
}
export function init() {
  on("waystone", (s, l, x) => { if (s.ui) return; s.ui = 1; const site = x && SITES[x.t].marks.some(m => m.k === "way") ? x : null; if (site) attune(s, site); wayMenu(s, site).catch(e => report("waymenu", e)).finally(() => s.ui = 0); }, "waystone");
  on("recall", s => recall(s).catch(e => report("recall", e)), "recall");
}
void [sess, list, worldDoc, touchWorld];
