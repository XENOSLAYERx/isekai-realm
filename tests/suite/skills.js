// Every active skill, technique, form art and unique art is cast for real against live targets.
import { SK } from "../data/skills.js"; import { UQ } from "../data/uniques.js"; import { FORM, FORMS } from "../data/races.js";
import { cast, setCd } from "../skills/skills.js"; import { grant } from "../skills/uniques.js"; import { compute, healP } from "../core/stats.js"; import { mobs } from "../core/damage.js"; import * as st from "../core/status.js"; import { system } from "@minecraft/server";
import { check, clearMobs, dummy, heal, hp, item, kill, log, look, run, sim, wait } from "./h.js"; import { now } from "../core/util.js"; import { fields } from "../skills/ops.js"; import { count } from "../combat/projectiles.js";
const DMG = new Set(["proj", "strike", "rain", "nova", "cone", "beam", "lane", "chain", "slash", "field", "drain", "devour", "echo", "rush", "leap", "blink", "charges", "swap"]);
export default (part, of) => async () => {
  const { p, s, at } = await sim("Caster" + part, { lvl: 70 }); const list = Object.values(SK).filter(k => k.k === "a").filter((_, i) => i % of === part); const none = []; let n = 0;
  const T = list.map(k => [k.id, async () => {
    clearMobs(); fields.length = 0; p.teleport(at, { rotation: { x: 0, y: 0 } }); s.busy = 0; s.cd.clear(); s.buffs = []; s.hidden = 0; s.form = null; s.d.uq = null; s.u = {}; s.combat = 0; s.d.gold = 5000; s.d.cnt = {}; st.cleanse(p); item(p, k.wt ? `isekai:mythril_${k.id.slice(3).replace("2", "")}` : k.mar ? "isekai:mythril_sword" : "isekai:mythril_staff");
    if (k.uq) { grant(s, k.uq); s.u.ch = 5; s.u.gl = [{ q: { x: at.x, y: at.y, z: at.z + 3 }, el: "fire", dim: p.dimension.id, end: now() + 400 }]; if (k.id === "uq_world_walker_2") s.u.mark = { l: { ...at }, dim: p.dimension.id }; s.d.uq.c = { souls: 12, ess: 50, rg: 3, leg: "goblin_king", last: "goblin_scout" }; } if (k.form) { const f = FORMS.find(f => FORM[f]?.sk.includes(k.id)); s.form = { id: f, end: now() + 900, t0: now() }; }
    else if (!k.uq && !k.wt) s.d.skills = { [k.id]: { l: 5, x: 0 } }; compute(s); s.mp = s.D.mp = Math.max(s.D.mp, 400); s.st = 100; healP(s, 999);
    const soft = k.ops.some(o => ["hire", "devour"].includes(o[0])); const A = await dummy(p, 0, 3.2, soft ? { id: "goblin_scout" } : {}), B = await dummy(p, 1.6, 4.4); await wait(3); look(p, A.e); await wait(2); const a0 = hp(A.e), b0 = hp(B.e); const r = cast(p, k.id); check(k.id + " casts", r, `mp ${s.mp} msg ${s.msg?.t}`); let dealt = 0;
    const want = !['blink', 'purify'].includes(k.id) && JSON.stringify(k.ops).match(/"d":/) || !['blink', 'purify'].includes(k.id) && k.ops.some(o => DMG.has(o[0])); for (let i = 0; i < 26 && !dealt; i++) { await wait(3); if (!A.e.isValid || hp(A.e) < a0 || !B.e.isValid || hp(B.e) < b0) dealt = 1; } if (want && !dealt) none.push(k.id); if (want) check(k.id + " damages", dealt, JSON.stringify(k.ops).slice(0, 160)); else await wait(4); n++; s.busy = 0;
  }]); await run("skills" + part, T); log("skills cast", n, "no damage:", none.join(","));
};
void [UQ, setCd, mobs, system, heal, kill, count];
