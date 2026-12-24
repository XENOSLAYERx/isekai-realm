// Crash-safe persistence. Every document is written to the inactive of two slots in <=30k chunks; the
// header flips last, so an interrupted save can never leave a half-written profile.
import { world } from "@minecraft/server";
import { report } from "./util.js";
const CH = 30000, asc = s => s.replace(/[\u0080-\uffff]/g, c => "\\u" + c.charCodeAt(0).toString(16).padStart(4, "0"));
const sum = s => { let h = 5381; for (let i = 0; i < s.length; i++) h = (Math.imul(h, 33) ^ s.charCodeAt(i)) | 0; return h; };
function readSlot(o, key, h) { if (!h) return undefined; let s = ""; for (let i = 0; i < h.n; i++) { const c = o.getDynamicProperty(`${key}:${h.s}:${i}`); if (typeof c !== "string") return undefined; s += c; } if (s.length !== h.l || sum(s) !== h.c) return undefined; try { return JSON.parse(s); } catch { return undefined; } }
const head = (o, k) => { try { const s = o.getDynamicProperty(k); return typeof s === "string" ? JSON.parse(s) : undefined; } catch { return undefined; } };
export function load(o, key) {
  const h = head(o, key); if (!h) return undefined; const d = readSlot(o, key, h); if (d) return d;
  const p = readSlot(o, key, h.p); report("store", `primary copy of ${key} damaged, ${p ? "restored previous save" : "no backup"}`); return p;
}
export function save(o, key, doc) {
  const s = asc(JSON.stringify(doc)), h = head(o, key), slot = h?.s === 0 ? 1 : 0, n = Math.max(1, Math.ceil(s.length / CH));
  const c = sum(s); if (h && h.c === c && h.l === s.length) return false;
  const old = h?.p?.n ?? 0; for (let i = 0; i < n; i++) o.setDynamicProperty(`${key}:${slot}:${i}`, s.slice(i * CH, (i + 1) * CH));
  for (let i = n; i < old; i++) o.setDynamicProperty(`${key}:${slot}:${i}`, undefined);
  o.setDynamicProperty(key, JSON.stringify({ s: slot, n, l: s.length, c, p: h ? { s: h.s, n: h.n, l: h.l, c: h.c } : undefined })); return true;
}
export function wipe(o, key) { for (const id of o.getDynamicPropertyIds()) if (id === key || id.startsWith(key + ":")) o.setDynamicProperty(id, undefined); }
// ---- shared world document (world settings, discovered sites, event history) ----
let W, dirty = false;
export function worldDoc() { if (!W) W = Object.assign({ v: 1, cfg: { events: true, eventEvery: 40, spawns: 1, pvp: false, diff: 1, structures: true }, sites: {}, hist: [], uniq: {}, next: {} }, load(world, "isk:world")); return W; }
export const touchWorld = () => { dirty = true; };
export function flushWorld() { if (dirty && W) { dirty = false; save(world, "isk:world", W); } }
