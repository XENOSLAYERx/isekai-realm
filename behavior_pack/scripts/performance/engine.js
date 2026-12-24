// Adaptive Mobile Engine. Measures the server tick, counts live effects and entities, and gives every viewer a
// particle density + budget. Readability effects (telegraphs) and all hit logic never pass through this gate.
import { system, world } from "@minecraft/server";
import { clamp, every, now } from "../core/util.js";
export const TIERS = [
  { id: "performance", name: "Performance", q: .22, calls: 14, far: 24, aura: 40 }, { id: "balanced", name: "Balanced", q: .48, calls: 30, far: 36, aura: 24 },
  { id: "high", name: "High", q: .75, calls: 60, far: 48, aura: 16 }, { id: "ultra", name: "Ultra", q: 1, calls: 120, far: 64, aura: 10 }];
export const M = { mspt: 50, worst: 50, load: 0, tracked: 0, projectiles: 0, fields: 0, sent: 0, culled: 0, sentS: 0, culledS: 0, scale: 1 };
const V = new Map();   // per viewer: tier, budget
let last = Date.now(), acc = 0, n = 0, worst = 0;
const DEF = { mode: "auto", skill: 1, combat: 1, form: 1, cosmetic: 1, ui: 2, shake: true, sound: 1, music: .6, diag: false, dmgnum: true };
export const defaults = () => ({ ...DEF });
/** First guess comes from what the client reports about itself; when it reports nothing we start in the middle. */
export function hint(p) {
  let t = 2, why = "no hardware hint, starting at High";
  try { const c = p.clientSystemInfo, m = Number(c.memoryTier), mob = String(c.platformType) === "Mobile"; if (Number.isFinite(m)) { t = clamp(m - (mob ? 1 : 0), 0, 3); why = `client reports memory tier ${m}${mob ? ", mobile" : ""}`; } else if (mob) { t = 1; why = "client reports mobile"; } if (c.maxRenderDistance && c.maxRenderDistance <= 8) { t = Math.min(t, 1); why += ", short render distance"; } } catch { }
  return { t, why };
}
export function view(p, set) {
  let v = V.get(p.id);
  if (!v) { const h = hint(p); V.set(p.id, v = { p, t: h.t, cap: h.t, why: h.why, used: 0, good: 0, hist: 0, set: set ?? defaults(), press: 0 }); }
  if (set) v.set = set; return v;
}
export const drop = id => V.delete(id);
export const viewers = () => V.values();
export const tierOf = p => { const v = view(p); return v.set.mode === "auto" ? TIERS[v.t] : TIERS.find(x => x.id === v.set.mode) ?? TIERS[2]; };
/** Density for one effect call, or 0 when this viewer's budget is spent. cat: skill | combat | form | cosmetic */
export function allow(v, cat, cost, d2) {
  const T = v.set.mode === "auto" ? TIERS[v.t] : TIERS.find(x => x.id === v.set.mode) ?? TIERS[2]; const k = v.set[cat] ?? 1;
  if (k <= 0 || d2 > T.far * T.far) { M.culled++; return 0; }
  const cap = T.calls * (cat === "cosmetic" ? .5 : cat === "form" ? .7 : 1); if (v.used + cost > cap) { M.culled++; return 0; }
  v.used += cost; M.sent++; const fade = d2 > 400 ? .6 : 1; return clamp(T.q * k * fade * M.scale, .12, 1);
}
export function start() {
  system.runInterval(() => { const t = Date.now(), d = t - last; last = t; acc += d; n++; if (d > worst) worst = d; for (const v of V.values()) { v.used = Math.max(0, v.used - (v.set.mode === "auto" ? TIERS[v.t] : TIERS.find(x => x.id === v.set.mode) ?? TIERS[2]).calls / 5); } }, 1);
  every(40, () => {
    M.mspt = acc / Math.max(1, n); M.worst = worst; acc = n = worst = 0; M.sentS = M.sent / 2; M.culledS = M.culled / 2; M.sent = M.culled = 0;
    const lag = clamp((M.mspt - 52) / 30, 0, 1); M.load = lag; M.scale = 1 - lag * .6;
    for (const v of V.values()) {
      if (v.set.mode !== "auto") continue; const busy = lag > .25 || M.tracked > 70;
      if (busy) { v.good = 0; if (++v.press >= 2 && v.t > 0) { v.t--; v.press = 0; v.why = lag > .25 ? `server tick at ${M.mspt.toFixed(0)} ms` : `${M.tracked} active creatures`; v.lock = now() + 400; } }
      else { v.press = 0; if (++v.good >= 6 && v.t < v.cap && now() > (v.lock ?? 0)) { v.t++; v.good = 0; v.why = "load eased, quality restored"; } }
    }
  }, "perf");
}
