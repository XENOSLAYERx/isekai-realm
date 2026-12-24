// Player profiles (persistent) and sessions (transient). A session is keyed by entity id and rebuilt on every join,
// so cooldowns, buffs and combat state can never leak between players.
import { world } from "@minecraft/server";
import { load, save, wipe } from "./store.js";
import { defaults, view } from "../performance/engine.js";
import { hashStr, now, report } from "./util.js";
import { SK } from "../data/skills.js";
import { RACES, RORDER } from "../data/races.js";
import { UQ } from "../data/uniques.js";
export const KEY = "isk:profile", VERSION = 1;
const S = new Map();
export const blank = () => ({
  v: VERSION, origin: null, race: "human", stage: 0, hid: 0, lvl: 1, xp: 0, sp: 0, st: { str: 0, agi: 0, vit: 0, int: 0, wis: 0, luk: 0 }, bg: null, name: null,
  uq: null, skills: {}, slots: [null, null, null, null, null, null, null, null], titles: [], title: null, acc: [null, null], gold: 0, relic: {},
  guild: { in: false, r: 0, pts: 0, done: 0, board: null, day: -1, exam: 0 }, q: { on: {}, done: {} }, rep: {}, best: {}, cnt: {}, flags: {}, way: [], stor: {}, forms: [], learned: 0,
  hours: 0, deaths: 0, life: 1, party: null, set: defaults(), home: null, story: 0, fus: [],
});
/** Fills gaps left by older saves and discards references that no longer exist. */
export function migrate(d) {
  const b = blank(); const r = { ...b, ...d }; for (const k of ["st", "guild", "q", "set"]) r[k] = { ...b[k], ...(d[k] ?? {}) };
  if (!RORDER.includes(r.race)) r.race = "human"; if (r.uq && !UQ[r.uq.id]) r.uq = null; if (r.uq) r.uq.c ??= {};
  for (const id of Object.keys(r.skills)) if (!SK[id]) delete r.skills[id];
  r.slots = Array.from({ length: 8 }, (_, i) => { const s = r.slots?.[i]; return s && SK[s] && (r.skills[s] || r.uq && UQ[r.uq.id].arts.includes(s)) ? s : null; });
  for (const k of ["lvl", "xp", "sp", "gold"]) if (!Number.isFinite(r[k])) r[k] = b[k]; r.stage = Math.min(2, Math.max(0, r.stage | 0)); r.v = VERSION; return r;
}
export function sess(p) { return S.get(p.id); }
export const prof = p => S.get(p.id)?.d;
export const all = () => S.values();
export function open(p) {
  let s = S.get(p.id); if (s) { s.p = p; return s; }
  let d; try { d = load(p, KEY); } catch (e) { report("profile load", e); } const fresh = !d; d = d ? migrate(d) : blank();
  s = { p, id: p.id, name: p.name, d, fresh, dirty: fresh, mp: 60, st: 100, cd: new Map(), buffs: [], shield: 0, shieldT: 0, combat: 0, combo: 0, comboT: 0, D: null, last: 0, u: {}, trail: [], tick: 0, form: null, hist: [], lock: 0, tgt: null, born: now() };
  S.set(p.id, s); view(p, d.set); return s;
}
export const touch = s => { s.dirty = true; };
export function flush(s, force) { if (!s || !(s.dirty || force)) return; try { if (s.p.isValid) { save(s.p, KEY, s.d); s.dirty = false; } } catch (e) { report("profile save", e); } }
export const close = id => S.delete(id);
export function erase(s) { wipe(s.p, KEY); const keep = s.d.set, life = (s.d.life ?? 1) + 1; s.d = blank(); s.d.set = keep; s.d.life = life; s.fresh = true; s.buffs = []; s.cd.clear(); s.form = null; s.u = {}; s.D = null; s.dirty = true; }
export const cnt = (s, k, n = 1) => { s.d.cnt[k] = (s.d.cnt[k] ?? 0) + n; s.dirty = true; return s.d.cnt[k]; };
export const race = s => RACES[s.d.race];
export const raceName = d => d.stage ? (d.hid ? RACES[d.race].hid.n : RACES[d.race].st[d.stage - 1].n) : RACES[d.race].n;
/** has(s,"elf",1): race trait gates. n: 0 base, 1 stage two, 2 stage three, "h" hidden evolution */
export const has = (s, r, n = 0) => s.d.origin && s.d.race === r && (n === "h" ? !!s.d.hid : n === 2 ? s.d.stage >= 2 && !s.d.hid : s.d.stage >= n);
export const uq = (s, id) => s.d.uq?.id === id ? (s.d.uq.st ?? 0) + 1 : 0;
export const seedOf = p => hashStr(p.id + world.seed);
