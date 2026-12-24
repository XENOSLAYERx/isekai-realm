// Standing with each settlement (-100..100). Friends of one power are watched by its rival.
import { REGION, FACTION, RIVAL } from "../data/regions.js"; import { clamp, now } from "../core/util.js"; import { touch } from "../core/state.js"; import { emit } from "../core/bus.js";
export const EXTRA = { guild: { n: "Adventurers' Guild", c: "#6ac8ff" }, veil: { n: "Veil Inquisition", c: "#8a8a9a" } };
const byFac = Object.fromEntries(Object.keys(REGION).map(k => [REGION[k].fac, k]));
export const RANKS = [[-60, "Hunted", "§4"], [-25, "Distrusted", "§c"], [15, "Stranger", "§7"], [35, "Known", "§f"], [60, "Friend", "§a"], [85, "Honoured", "§b"], [101, "Legend", "§6"]];
export const rankOf = v => RANKS.find(r => v < r[0]) ?? RANKS.at(-1);
export const repOf = (s, k) => s.d.rep[k] ?? 0;
export function rep(s, k, v, quiet) {
  if (!k || !v) return 0; const a = repOf(s, k), b = clamp(a + v, -100, 100); s.d.rep[k] = Math.round(b * 10) / 10; touch(s); const R = REGION[k], n = R?.n ?? EXTRA[k]?.n ?? k; if (v > 0 && R) { const r = byFac[RIVAL[R.fac]]; if (r && b > 30) s.d.rep[r] = Math.round(clamp(repOf(s, r) - v * .2, -40, 100) * 10) / 10; }
  const A = rankOf(a), B = rankOf(b); if (A !== B) { s.p.sendMessage(`§8[§bStanding§8] §f${n}§7 now considers you: ${B[2]}${B[1]}`); emit("standing", s, k, B[1]); } else if (!quiet) s.msg = { t: `${v > 0 ? "§a+" : "§c"}${v} §7standing: ${n}`, until: now() + 45 }; return b - a;
}
/** Starting standing depends on who you are. */
export function seedRep(s) { const race = s.d.race; for (const k in REGION) { const F = FACTION[REGION[k].fac]; if (REGION[k].race.includes(race)) s.d.rep[k] = s.d.origin === "reborn" ? 25 : 10; else if (F.like.includes(race)) s.d.rep[k] = 15; } if (s.d.origin === "summoned") { s.d.rep.aldermoor = (s.d.rep.aldermoor ?? 0) + 15; s.d.rep.veil = -40; for (const k of ["velzareth", "morrowmere", "lirathiel"]) s.d.rep[k] = (s.d.rep[k] ?? 0) - 10; } if (["demon", "vampire", "lich", "skeleton"].includes(race)) s.d.rep.aetherreach = (s.d.rep.aetherreach ?? 0) - 15; touch(s); }
