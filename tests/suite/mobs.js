// Every scripted attack of every creature is started against a live player, who must be hit by it when standing still.
import { MOBS } from "../data/gen_mobs.js"; import { begin } from "../entities/ai.js"; import { on } from "../core/bus.js"; import { compute, healP } from "../core/stats.js"; import * as st from "../core/status.js";
import { check, heal, hp, kill, log, mob, run, sim, wait } from "./h.js"; import { mobs } from "../core/damage.js";
const hurt = new Map(); on("hurt", (s, src, v) => { hurt.set(s.id, (hurt.get(s.id) ?? 0) + v); });
export default (part, of) => async () => {
  const L = Object.keys(MOBS).filter(k => !MOBS[k].ally).filter((_, i) => i % of === part), lanes = 5, Q = [...L]; let hits = 0, n = 0; const S = []; for (let i = 0; i < lanes; i++) S.push(await sim(`Tgt${part}_${i}`, { lvl: 90, origin: "summoned", at: { x: .5 + i * 90, y: -60, z: .5 } }));
  await run("mobs" + part, [["all", async () => { await Promise.all(S.map(async ({ p, s, at }) => {
    while (Q.length) {
      const id = Q.shift(), D = MOBS[id]; s.d.lvl = D.L; s.d.st = { str: D.L, agi: 0, vit: D.L, int: 0, wis: 0, luk: 0 }; compute(s); await wait(4); let worst = 0, wa = ''; for (const [i, a] of D.acts.entries()) {
        if (hp(p) <= 0) { log('died to', id); p.respawn(); await wait(12); }
        p.teleport(at); st.cleanse(p); s.shield = 0; healP(s, 999); hurt.set(s.id, 0); const r = Math.max(a.r[0] + .5, Math.min(a.r[1] - .5, a.s === "charge" || a.s === "lane" ? 5 : a.s === "nova" || a.s === "disc" || a.s === "cone" ? (a.rad ?? 3) * .6 : 6)); const m = mob(p, id, 0, r, { lv: D.L }); if (!check(`${id} spawns`, m)) continue; m.gcd = 1e12; await wait(4); if (!m.e.isValid) { check(id + " stays alive", false); continue; } m.e.addEffect("weakness", 400, { amplifier: 200, showParticles: false }); try { m.e.teleport({ x: at.x, y: at.y, z: at.z + r }); } catch { } if (a.s === "heal") m.e.getComponent("health").setCurrentValue(m.e.getComponent("health").effectiveMax * .5); const h0 = hp(m.e), c0 = mobs.size; const before = m.ward; await wait(1); begin(m, { ...a, i }, p); let ok = 0; const lim = Math.max(30, a.w) + 60; for (let t = 0; t < lim && !ok; t += 4) { await wait(4); if (hp(p) < 8) healP(s, 999); ok = hurt.get(s.id) > 0 || a.s === "ward" && m.ward > before || a.s === "heal" && m.e.isValid && hp(m.e) > h0 || a.s === "summon" && [...mobs.values()].some(x => x.minion && x.id === a.mob); }
        const fr = (hurt.get(s.id) ?? 0) / p.getComponent('health').effectiveMax; if (fr > worst) { worst = fr; wa = a.s; }
        n++; if (check(`${id} ${a.s}/${a.a}`, ok, `r=${r.toFixed(1)} ${JSON.stringify(a).slice(0, 140)}`)) hits++; kill(m); for (const x of [...mobs.values()]) if (x.minion && (!x.e.isValid || Math.abs(x.e.location.x - at.x) < 40)) kill(x);
      }
      log('worst', id, 'L' + D.L, wa, (worst * 100).toFixed(0) + '%');
    } })); }]]); log("acts", n, "landed", hits);
}; void heal;
