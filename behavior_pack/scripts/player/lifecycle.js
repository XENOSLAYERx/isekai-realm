// Join, leave, death, respawn and the shared per-player tick.
import { world, system, GameMode } from "@minecraft/server";
import { after, alive, every, guard, hpOf, isPlayer, now, report, up } from "../core/util.js";
import { all, close, flush, open, sess } from "../core/state.js";
import { compute, expire, healP, maxHp } from "../core/stats.js";
import { drop as dropView } from "../performance/engine.js";
import { flushWorld } from "../core/store.js";
import { mobs } from "../core/damage.js";
import { dismissAll } from "../entities/allies.js";
import { endForm, syncLook } from "../races/races.js";
import * as st from "../core/status.js";
import { emit, on } from "../core/bus.js";
import * as fx from "../fx/fx.js";
import { giveKit } from "./items.js";
import { cnt } from "../core/state.js";
export function enter(p) {
  const s = open(p); s.hb = undefined; s.scene = null; try { p.inputPermissions.setPermissionCategory(2, true); p.inputPermissions.setPermissionCategory(1, true); } catch { } compute(s); syncLook(s); if (s.d.origin) giveKit(s); emit("join", s); return s;
}
export function init() {
  world.afterEvents.playerSpawn.subscribe(guard("spawn", e => {
    const p = e.player; if (e.initialSpawn) { after(10, () => { if (p.isValid) enter(p); }, "enter"); return; } const s = open(p); s.p = p; s.hb = undefined; s.form = null; s.buffs = []; s.shield = 0; s.guard = false; s.combo = 0; s.finNext = false; s.air = 0; s.mpS = 0; compute(s); s.mp = s.D.mp; s.st = s.D.st; syncLook(s); after(4, () => { if (p.isValid) { compute(s); healP(s, 999); emit("respawn", s); } }, "respawn");
  }));
  world.beforeEvents.playerLeave.subscribe(e => { const s = sess(e.player); if (!s) return; try { flush(s, true); } catch (x) { report("leave save", x); } });
  world.afterEvents.playerLeave.subscribe(guard("leave", e => { const s = sess({ id: e.playerId }); if (s) emit("leave", s); dismissAll(e.playerId); close(e.playerId); dropView(e.playerId); }));
  on("playerDie", p => { const s = sess(p); if (!s) return; s.d.deaths++; if (s.form) endForm(s, true); s.buffs = []; s.scene = null; dismissAll(p.id); if (s.d.origin) { const l = Math.round(s.d.gold * .05); s.d.gold -= l; if (l) p.sendMessage(`§7You dropped §6${l}§7 crowns somewhere on the way back.`); } flush(s, true); }, "death");
  system.runInterval(guard("ptick", () => {
    const n = now(); for (const s of all()) {
      const p = s.p; if (!p.isValid || !s.D) continue; if (s.fixHp !== undefined) { const r = s.fixHp; s.fixHp = undefined; const h = hpOf(p); if (h && h.currentValue > 0) h.setCurrentValue(Math.min(h.effectiveMax, Math.max(1, h.effectiveMax * r))); }
      if (!s.d.origin || !alive(p)) continue; expire(s); const calm = n - s.combat > 100; s.mp = Math.min(s.D.mp, s.mp + s.D.mpr * (calm ? .32 : .16)); if (s.D.regen > 0 && (s.rg = (s.rg ?? 0) + 1) % 10 === 0) healP(s, s.D.regen * (calm ? 1 : .5) * .5);
      if ((s.hk = (s.hk ?? 0) + 1) % 5 === 0) { const h = hpOf(p); s.hist.push({ l: { ...p.location }, hp: h?.currentValue ?? 1, mp: s.mp, dim: p.dimension.id }); if (s.hist.length > 10) s.hist.shift(); }
    }
  }), 2);
  let i = 0; every(40, () => { const l = [...all()]; if (l.length) { const s = l[i++ % l.length]; flush(s); s.d.hours += 0; } flushWorld(); }, "autosave");
}
void [GameMode, isPlayer, maxHp, mobs, st, fx, up, cnt];
