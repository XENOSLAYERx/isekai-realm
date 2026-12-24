// Action-bar HUD: target frame, recent damage, resources, skill slots. Three density levels; sent only when it changes.
import { bar, clamp, dist, every, hpOf, now, num, roman } from "../core/util.js";
import { SK } from "../data/skills.js"; import { MOBS } from "../data/gen_mobs.js"; import { FORM } from "../data/races.js";
import { all } from "../core/state.js"; import { xpNeed, maxHp } from "../core/stats.js"; import { ehp, info } from "../core/damage.js"; import * as st from "../core/status.js"; import { cdLeft, price } from "../skills/skills.js"; import { busy } from "./forms.js";
import { heading, target } from "../world/travel.js"; import { diag } from "./menus.js";
const G = n => String.fromCharCode(0xe100 + n), ELS = ["fire", "water", "wind", "earth", "lightning", "ice", "light", "darkness", "space", "gravity", "time", "healing", "summoning", "necromancy", "blood", "spirit", "chaos", "physical"];
export const elG = (e, dim) => G((dim ? 0x50 : 0) + Math.max(0, ELS.indexOf(e))); export const IC = { mana: G(0x12), stam: G(0x13), heart: G(0x14), shield: G(0x15), coin: G(0x16), awake: G(0x17), skull: G(0x18), quest: G(0x19), talk: G(0x1a), lock: G(0x1b), party: G(0x1c), guild: G(0x1d) };
/** b: 0 mana 1 stamina 2 health 3 awakening 4 experience */
export function gbar(v, n, b) { v = clamp(v, 0, 1) * n * 4; let s = G(0x4a); for (let i = 0; i < n; i++) s += G(0x30 + b * 5 + clamp(Math.round(v - i * 4), 0, 4)); return s + G(0x4b); }
export function render(s) {
  const p = s.p, D = s.D, n = now(), U = s.d.set.ui, L = []; if (!D) return ""; const t = s.tgt; let shown = false;
  if (t?.isValid && n - s.tgtT < 160 && dist(t.location, p.location) < 48) { const h = hpOf(t); if (h && h.currentValue > 0) { const e = ehp(t), m = info(t), M = MOBS[m?.id], fx = st.list(t).slice(0, 4).map(k => st.NAMES[k]).join("§7 "), c = m ? m.lv > s.d.lvl + 6 ? "§c" : m.lv < s.d.lvl - 8 ? "§8" : "§f" : "§f"; shown = true; L.push(`${M?.boss ? IC.skull : ""}${c}${M?.name ?? t.nameTag ?? "Foe"}${m ? ` §7Lv${m.lv}` : ""} ${gbar(e.v / e.m, U ? 6 : 4, 2)} §f${num(e.v)}${fx ? " " + fx : ""}`); } }
  const H = (s.hits ?? []).filter(h => n - h.t < 24).slice(-4); if (H.length && s.d.set.dmgnum) L.push(H.map(h => (h.crit ? "§6§l" : "§f") + num(h.v) + (h.crit ? "!§r" : "")).join("  ") + (s.rx && n - s.rx.t < 24 ? `  §d${s.rx.n}` : "")); else if (s.msg?.until > n) L.push(s.msg.t); if (H.length && s.d.set.dmgnum && s.msg?.until > n) L.push(s.msg.t);
  if (U >= 1) { const f = s.form ? ` ${IC.awake}§d${Math.ceil((s.form.end - n) / 20)}s` : s.d.forms.length ? ` ${IC.awake}${(s.aw ?? 0) >= 100 ? "§d§lREADY§r" : `§7${Math.floor(s.aw ?? 0)}%`}` : ""; L.push(`${IC.mana}${gbar(s.mp / D.mp, 4, 0)}§b${Math.floor(s.mp)} ${IC.stam}${gbar(s.st / D.st, 3, 1)}${s.shield > 0 ? ` ${IC.shield}§b${Math.ceil(s.shield)}` : ""}${f}`); }
  else L.push(`§b${Math.floor(s.mp)}§7/§b${D.mp} §e${Math.floor(s.st)}`);
  const sl = [], off = p.isSneaking ? 4 : 0, id = p.getComponent("minecraft:equippable")?.getEquipment("Mainhand")?.typeId ?? ""; for (let i = 0; i < 4; i++) { const k = SK[s.d.slots[i + off]]; if (!k) { sl.push("§8" + (i + 1 + off) + "-"); continue; } const c = cdLeft(s, k.id), poor = price(s, k).mp > s.mp, held = id === "isekai:sigil_" + (i + 1); sl.push((held ? "§e>" : "") + elG(k.el, c > 0 || poor) + (c > 0 ? `§7${c > 200 ? Math.ceil(c / 20) : (c / 20).toFixed(1)}` : held && U >= 1 ? `§f${k.n}` : "")); }
  if (U >= 2 || n - s.combat < 300 || id.startsWith("isekai:sigil") || p.isSneaking) L.push(sl.join(" "));
  if (U >= 2) { const b = s.buffs.filter(x => !x.quiet).slice(-3).map(x => `§a${x.n} §7${Math.ceil((x.until - n) / 20)}s`); const me = st.list(p).map(k => st.NAMES[k]); if (b.length || me.length) L.push([...me, ...b].join(" §8| ")); if (n - (s.xpT ?? -99) < 50 && !shown) L.push(`§a+${num(s.xpG)} XP §8${gbar(s.d.xp / xpNeed(s.d.lvl), 5, 4)} §7${s.gG && n - s.gS < 50 ? IC.coin + "§6+" + num(s.gG) : ""}`); }
  const w = target(s); if (w?.p && U >= 1 && (w.d ?? "minecraft:overworld") === p.dimension.id) { const h = heading(p, w.p); L.push(`${IC.quest}§f${h.g} §7${w.n} §b${Math.round(h.d)}m`); } if (s.d.set.diag) L.push(diag(s));
  return L.join("\n");
}
export function start() { every(4, () => { const n = now(); for (const s of all()) { const p = s.p; if (!p.isValid || !s.d.origin || !s.D || s.scene || busy(p)) continue; const t = render(s); if (t !== s.hudT || n - (s.hudN ?? 0) > 30) { s.hudT = t; s.hudN = n; p.onScreenDisplay.setActionBar(t); } } }, "hud"); }
void [bar, roman, maxHp, FORM];
