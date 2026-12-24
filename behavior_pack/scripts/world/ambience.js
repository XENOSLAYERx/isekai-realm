// Music and coloured air by place. Both are per player, change only on transitions, and obey the player's settings.
import { every, guard, now, dist } from "../core/util.js"; import { all } from "../core/state.js"; import { on } from "../core/bus.js"; import { mobs } from "../core/damage.js"; import { DIMS, at, isTown } from "./sites.js"; import { DUNGEON } from "../data/regions.js";
const DARK = new Set(["crypt", "infernal_pit", "void_scar", "umbraholt", "morrowmere", "velzareth"]), CALM = new Set(["lirathiel", "drakhaven", "oldenreach"]);
/** What this player should hear, and which fog surrounds them. */
export function mood(s) {
  const p = s.p, d = p.dimension.id, boss = [...mobs.values()].some(m => m.boss && m.hurtT !== undefined && now() - m.hurtT < 600 && m.e.isValid && m.e.dimension.id === d && dist(m.e.location, p.location) < 48), x = at(d, p.location, 6); const fog = d === DIMS.threshold ? "threshold" : d === DIMS.spirit ? "spirit" : x && DUNGEON[x.t] ? "d_" + x.t : x && DARK.has(x.t) ? "dusk" : null;
  return { music: boss ? "boss" : d === DIMS.threshold ? s.exam ? "boss" : "threshold" : d === DIMS.spirit ? "wilds" : x ? DARK.has(x.t) ? "dark" : isTown(x) ? CALM.has(x.t) ? "wilds" : "town" : DUNGEON[x.t] ? "dungeon" : null : null, fog };
}
function apply(s) {
  const p = s.p, m = mood(s), v = s.d.set.music ?? .6; if (v <= 0) m.music = null; const key = m.music && `${m.music}|${v}`; if (key !== s.mus) { if (m.music) p.playMusic("isk.music_" + m.music, { fade: 1.5, loop: true, volume: v }); else if (s.mus) p.stopMusic(); s.mus = key; }
  if (m.fog !== s.fog) { if (s.fog !== null) p.runCommand("fog @s remove isk"); if (m.fog) p.runCommand(`fog @s push isekai:${m.fog} isk`); s.fog = m.fog; }
}
export function start() { every(30, () => { for (const s of all()) if (s.p.isValid && s.D) guard("ambience", apply)(s); }, "ambience"); on("leave", s => { s.mus = undefined; s.fog = undefined; }, "ambience.leave"); }
