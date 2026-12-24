// Keeps places inhabited: residents, creature packs, boss altars and chests. Spots are filled only while someone is
// near, and every resident carries its spot id, so a reload can never create a second copy.
import { system, world } from "@minecraft/server";
import { SITES } from "../data/sites.js"; import { DUNGEON, PLACE, REGION } from "../data/regions.js"; import { FOLK } from "../data/folk.js"; import { MOBS } from "../data/gen_mobs.js";
import { alive, after, chance, clamp, dist, every, guard, hashStr, hpOf, irnd, isPlayer, now, pick, rnd, short, soon, up, wait } from "../core/util.js";
import { abs, at, centre, get, isTown, list } from "./sites.js"; import { touchWorld, worldDoc } from "../core/store.js"; import { all, cnt, sess, touch } from "../core/state.js";
import { spawnMob } from "../entities/registry.js"; import { mobs } from "../core/damage.js"; import { emit, on } from "../core/bus.js"; import * as fx from "../fx/fx.js"; import { gold, awardFx, pay } from "../player/wallet.js"; import { addXp, randomAcc, randomWeapon } from "../player/progress.js"; import { count, give, take } from "../core/items.js"; import { colOf, nameOf } from "../data/names.js"; import { menu } from "../ui/forms.js"; import { kindOf } from "../combat/targets.js"; import { TC } from "../fx/fx.js";
const T = () => world.getAbsoluteTime(), spots = new Map(); // spot id -> entity id
export const spotOf = e => { try { return e.getDynamicProperty("isk:spot"); } catch { return undefined; } };
export function identity(e) { const t = short(e.typeId), F = FOLK[t], sp = spotOf(e) ?? e.id; const nm = F?.nm[Math.abs(hashStr(String(sp))) % F.nm.length] ?? "Traveller"; return { t, name: nm, role: F?.r ?? "", spot: sp, site: get(String(sp).split("#")[0]) }; }
export function nameNpc(e, tag = "") { const i = identity(e); e.nameTag = `§f${i.name}\n§7${i.role}${tag}`; }
function residents(s, i, m, dim) {
  const key = `${s.k}#${i}`, id = spots.get(key), pos = abs(s, m.p); if (id && world.getEntity(id)?.isValid) return; if (id) { spots.delete(key); }
  const near = dim.getEntities({ type: "isekai:" + m.id, location: pos, maxDistance: 26 }).find(e => spotOf(e) === key); if (near) { spots.set(key, near.id); return; } const r = (s.dead ??= {})[i]; if (r && T() < r) return;
  const e = dim.spawnEntity("isekai:" + m.id, pos, { initialRotation: m.yaw ?? 0 }); e.setDynamicProperty("isk:spot", key); nameNpc(e); spots.set(key, e.id);
}
const RESET = 24000;
function packs(s, i, m, dim, p) {
  const pos = abs(s, m.p), M = s.m ??= {}; if (Math.abs(p.location.y - pos.y) > 9 || dist(p.location, pos) > (DUNGEON[s.t] ? 24 : 30) || (M[i] && T() < M[i])) return; if (MOBS[m.id]?.nav !== "fly" && dim.getEntities({ location: pos, maxDistance: 18, families: ["isekai"] }).some(e => e.getDynamicProperty("isk:site") === `${s.k}#${i}`)) return;
  M[i] = T() + RESET; touchWorld(); const D = DUNGEON[s.t], lvl = D ? D.lv - 4 : undefined; for (let k = 0; k < m.n; k++) { const q = { x: pos.x + rnd(-1.4, 1.4) * (k ? 1 : 0), y: pos.y, z: pos.z + rnd(-1.4, 1.4) * (k ? 1 : 0) }; let ok = true; try { ok = dim.getBlock(q)?.isAir !== false; } catch { } const l = lvl ? clamp(lvl + irnd(0, 4), 1, 90) : s.t === "eidra" ? clamp(sess(p).d.lvl + irnd(-2, 2), 1, 90) : undefined; spawnMob(dim, m.id, ok ? q : pos, { lv: l ?? undefined, site: `${s.k}#${i}`, keep: true }); fx.p(dim, "darkness_ring", up(q, .1), { s: 1 }, "cosmetic"); }
}
// ---- bosses ------------------------------------------------------------------------------------------------------------
const fights = new Map();
export const bossAlive = (s, i) => { const id = fights.get(`${s.k}#${i}`); return id && alive(world.getEntity(id)); };
export async function callBoss(s, i, m, p, effigy) {
  const key = `${s.k}#${i}`, dim = p.dimension, pos = abs(s, m.p); if (bossAlive(s, i) || fights.get(key) === "x") return false; fights.set(key, "x"); const D = MOBS[m.id], c = "#ff5a3a"; (s.bt ??= {})[i] = T() + 36000; touchWorld();
  for (let k = 0; k < 4; k++) { fx.p(dim, "sigil_boss", up(pos, .06), { s: 2 + k, t: 1.4 }, "form"); fx.snd(dim, "boss_windup", pos, 1, .7 + k * .12); fx.shake(dim, pos, 30, .15 + k * .1, .5); await wait(14); } fx.p(dim, "sigil_boss_rise", up(pos, .1), { s: 5, t: 1.6 }, "form"); fx.p(dim, "spawn_pillar", pos, { s: 3, t: 1.2, c }, "form"); await wait(8);
  const who = dim.getPlayers({ location: pos, maxDistance: 50 }).filter(q => sess(q)?.d.origin), lv = Math.max(D.L, ...who.map(q => Math.round(sess(q).d.lvl * .95))) + (effigy ? 3 : 0); const M = spawnMob(dim, m.id, up(pos, .5), { lv: clamp(lv, D.L, D.L + 40), site: key, keep: true, arena: { c: pos, r: m.r } }); if (!M) { fights.delete(key); return false; }
  if (who.length > 1) { M.party = who.length; } fights.set(key, M.e.id); fx.shake(dim, pos, 40, .6, .8); for (const q of who) { q.onScreenDisplay.setTitle(`§c${D.name}`, { subtitle: `§7${D.title ?? "Level " + M.lv}`, fadeInDuration: 6, stayDuration: 50, fadeOutDuration: 14 }); emit("bossCall", sess(q), m.id); } return true;
}
async function altar(p, s, i, m) {
  const S = sess(p), D = MOBS[m.id], k = S.d.best[m.id]?.k ?? 0; if (bossAlive(s, i)) { S.msg = { t: `§c${D.name} is already awake.`, until: now() + 40 }; return; } const ready = !(s.bt?.[i] > T()), eff = count(p, "isekai:boss_effigy"), rem = Math.ceil(((s.bt?.[i] ?? 0) - T()) / 1200), c = D.L > S.d.lvl + 8 ? "§c" : D.L > S.d.lvl ? "§e" : "§a";
  const y = await menu(p, "Altar of Calling", [{ h: D.name }, `${D.lore}\n`, `${c}Recommended level ${D.L}§r\nDefeated: ${k}${ready ? "" : `\n\n§7The altar is cold. It will answer again in about ${rem} min, or at once for a Boss Effigy.`}`, "§8The arena is sealed by nothing but pride. You can leave."], [ready && { t: "Wake it", i: "m_guild", f: () => 1 }, !ready && eff && { t: "Offer a Boss Effigy", f: () => 2 }, { t: "Not today", i: "m_back" }]);
  if (!y || y > 2 || dist(p.location, abs(s, m.p)) > 10) return; if (y === 2 && !take(p, "isekai:boss_effigy", 1)) return; if (y === 1 && s.bt?.[i] > T()) return; callBoss(s, i, m, p, y === 2);
}
// ---- chests: every player finds their own contents ------------------------------------------------------------------------
const MATS = [["iron_scrap", "crude_hide", "slime_core", "beast_fang"], ["thick_hide", "spirit_essence", "mana_crystal", "steel_ingot"], ["mythril_ore", "rune_fragment", "soul_shard", "mana_crystal", "ancient_gear"], ["orichalcum_ore", "infernal_ember", "dragon_scale", "void_shard", "demon_horn"]];
export function openChest(p, s, i, m) {
  const S = sess(p), key = `ch_${s.k}_${i}`, L = (S.d.flags.ch ??= {}), dim = p.dimension, pos = abs(s, m.p); if (L[key] > T()) { S.msg = { t: `§7Empty for now. Refills in ${Math.max(1, Math.ceil((L[key] - T()) / 24000))} day(s).`, until: now() + 40 }; fx.ui(p, "ui_deny", .5); return false; }
  for (const k of Object.keys(L)) if (L[k] < T()) delete L[k]; L[key] = T() + 72000; const t = m.tier ?? 1, lv = DUNGEON[s.t]?.lv ?? t * 12, got = [];
  const add = (id, n = 1) => { give(p, id.includes(":") ? id : "isekai:" + id, n); got.push(`${colOf(id)}${nameOf(id)}${n > 1 ? " x" + n : ""}`); }; const l = MATS[clamp(t - 1, 0, 3)]; add(pick(l), irnd(2, 4)); if (chance(.7)) add(pick(l), irnd(1, 3)); add(pick(["health_potion", "mana_potion", "stamina_draught"]), irnd(1, 2)); if (chance(.12 + t * .06)) add(randomWeapon(lv)); if (chance(.06 + t * .04)) add(randomAcc(lv)); if (chance(.05 + t * .04)) add("skill_scroll"); if (t >= 3 && chance(.12)) add("evolution_catalyst");
  const g = gold(S, irnd(12, 26) * t * t); addXp(S, 14 * t * t); cnt(S, "chests"); touch(S); fx.p(dim, "light_burst", up(add2(pos), .8), { s: 1 }); fx.p(dim, "confetti", up(add2(pos), 1.2), { c: "#ffd84a" }, "cosmetic"); fx.snd(dim, "loot", pos, .9, 1); fx.snd(dim, "random.chestopen", pos, .7, 1); p.sendMessage(`§8[§6Chest§8] §6+${g} crowns§7, ${got.join("§7, ")}`); emit("chest", S, s); return true;
}
const add2 = p => ({ x: p.x + .5, y: p.y, z: p.z + .5 });
// ---- start --------------------------------------------------------------------------------------------------------------
let ti = 0; const safeT = new Map();
export const inSafe = (dimId, pos) => { const s = at(dimId, pos, 4); return !!s && isTown(s) && (SITES[s.t].safe ?? 0) > 0; };
export function start() {
  const reg = guard("spot", e => { const t = e.entity; if (!t?.isValid) return; if (t.typeId.startsWith("isekai:npc_")) { const k = spotOf(t); if (k) { const o = spots.get(k); if (o && o !== t.id && world.getEntity(o)?.isValid) { soon(() => { if (t.isValid) t.remove(); }); return; } spots.set(k, t.id); } } else if (e.cause === "Spawned" && kindOf(t) === "hostile" && t.typeId !== "minecraft:slime" && list().length && inSafe(t.dimension.id, t.location)) soon(() => { try { if (t.isValid && !t.getDynamicProperty("isk:site") && !t.hasTag("isk_event") && !mobs.get(t.id)?.site) t.remove(); } catch { } }); });
  world.afterEvents.entitySpawn.subscribe(reg); world.afterEvents.entityLoad.subscribe(reg);
  world.afterEvents.entityDie.subscribe(guard("npcDie", e => { const k = spotOf(e.deadEntity); if (!k) return; const [sk, i] = k.split("#"), s = get(sk); if (s) { (s.dead ??= {})[i] = T() + 6000; touchWorld(); } spots.delete(k); }));
  every(10, () => {
    const L = [...all()].filter(s => s.p.isValid && s.d.origin); if (!L.length) return; const S = L[ti++ % L.length], p = S.p, s = at(p.dimension.id, p.location, 40); if (!s) return; const M = SITES[s.t].marks, dim = p.dimension;
    for (let i = 0; i < M.length; i++) { const m = M[i]; if (m.k === "npc" && !S.scene) { const q = abs(s, m.p); if (dist(q, p.location) < 56 && dim.isChunkLoaded(q)) residents(s, i, m, dim); } else if (m.k === "mob" && !S.scene) { if (dim.isChunkLoaded(abs(s, m.p))) packs(s, i, m, dim, p); } }
  }, "people");
  // creatures that wandered or were lured into a town are sent off, unless an event brought them
  every(60, () => { for (const S of all()) { const p = S.p; if (!p.isValid) continue; const s = at(p.dimension.id, p.location); if (!s || !isTown(s) || !(SITES[s.t].safe > 0)) continue; for (const e of p.dimension.getEntities({ location: p.location, maxDistance: 44, families: ["monster"] })) { if (e.hasTag("isk_event") || e.getDynamicProperty("isk:site") || !at(e.dimension.id, e.location) || alive(e) && e.getDynamicProperty("isk:owner")) continue; fx.p(e.dimension, "light_burst", up(e.location, .8), { s: .8 }, "cosmetic"); e.remove(); } } }, "wards");
  // a boss whose challengers all left goes back to sleep
  every(100, () => { for (const [k, id] of fights) { if (id === "x") continue; const e = world.getEntity(id); if (!e?.isValid || !alive(e)) { fights.delete(k); continue; } const m = mobs.get(id); if (!m) continue; const near = e.dimension.getPlayers({ location: m.arena?.c ?? e.location, maxDistance: 60 }).some(q => alive(q)); m.idle = near ? 0 : (m.idle ?? 0) + 1; if (m.idle > 6) { const [sk, i] = k.split("#"), s = get(sk); if (s?.bt) { s.bt[i] = 0; touchWorld(); } fights.delete(k); e.triggerEvent("isekai:despawn"); } else if (m.arena && dist(e.location, m.arena.c) > m.arena.r * 1.7) { fx.p(e.dimension, "space_burst", up(e.location, 1.5), { s: 2 }); e.teleport(up(m.arena.c, .5)); } } }, "fights");
}
export function init() {
  world.beforeEvents.playerInteractWithBlock.subscribe(guard("blockUse", e => {
    const p = e.player, b = e.block, t = b.typeId; if (!/chest|barrel|isekai:/.test(t)) return; const S = sess(p); if (!S) return; const s = at(p.dimension.id, b.location, 1);
    if (t === "isekai:waystone" || t === "isekai:quest_board") { e.cancel = true; if (e.isFirstEvent && S.d.origin && !S.scene) { const l = { ...b.location }; soon(() => emit(t === "isekai:waystone" ? "waystone" : "board", S, l, s)); } return; }
    if (!s) return; const M = SITES[s.t].marks, L = b.location; const i = M.findIndex(m => (m.k === "chest" && /chest|barrel/.test(t) && Math.floor(m.p[0]) === L.x - s.x && m.p[1] === L.y - s.y && Math.floor(m.p[2]) === L.z - s.z) || (m.k === "boss" && t === "isekai:boss_altar" && Math.abs(m.p[0] - .5 - (L.x - s.x)) < 1 && Math.abs(m.p[2] - .5 - (L.z - s.z)) < 1)); if (i < 0) return; e.cancel = true; if (!e.isFirstEvent || !S.d.origin || S.scene) return; soon(() => { if (M[i].k === "chest") openChest(p, s, i, M[i]); else if (!S.ui) { S.ui = 1; altar(p, s, i, M[i]).finally(() => S.ui = 0); } });
  }));
  world.beforeEvents.playerInteractWithEntity.subscribe(guard("entUse", e => { const t = e.target; if (!t.typeId.startsWith("isekai:npc_")) return; e.cancel = true; const S = sess(e.player); if (!S?.d.origin || S.scene) return; const n = now(); if (n - (S.talkT ?? -99) < 10) return; S.talkT = n; soon(() => emit("talk", S, t)); }));
  // settlements and landmarks cannot be broken apart
  const shielded = (dim, l) => { const W = worldDoc(); if (W.cfg.protect === false) return false; const s = at(dim, l); return !!s && !!s.up && (isTown(s) || !!DUNGEON[s.t] || !!PLACE[s.t] && s.t !== "threshold") && l.y >= s.y; };
  world.beforeEvents.playerBreakBlock.subscribe(guard("ward", e => { const p = e.player, l = e.block.location; if (e.block.typeId === "isekai:mana_cluster" || p.getGameMode() === "Creative") return; if (shielded(p.dimension.id, l)) { e.cancel = true; const s = sess(p); if (s) s.msg = { t: "§7This place is warded.", until: now() + 30 }; } }));
  world.beforeEvents.explosion.subscribe(guard("wardX", e => { const d = e.dimension.id, k = e.getImpactedBlocks(); const o = k.filter(b => !shielded(d, b.location)); if (o.length !== k.length) e.setImpactedBlocks(o); }));
  on("bossKill", (s, id, m) => { const k = m.site; if (k) fights.delete(k); }, "fightEnd");
  on("effigy", async s => { const p = s.p, l = at(p.dimension.id, p.location); const M = l && SITES[l.t].marks, i = M ? M.findIndex(m => m.k === "boss" && dist(abs(l, m.p), p.location) < 12) : -1; if (i < 0) { s.msg = { t: "§7The effigy must be offered at a boss altar.", until: now() + 50 }; return; } if (bossAlive(l, i)) { s.msg = { t: "§7It is already awake.", until: now() + 40 }; return; } if (take(p, "isekai:boss_effigy", 1)) callBoss(l, i, M[i], p, true); }, "effigy");
}
void [system, REGION, centre, isPlayer, hpOf, after, pay, awardFx, safeT, TC];
