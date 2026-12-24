// Two server runs on one world: what the first writes, the second must find.
import { world } from "@minecraft/server"; import { check, eq, log, run, wait } from "./h.js"; import { worldDoc, touchWorld, flushWorld } from "../core/store.js"; import { get, list } from "../world/sites.js";
export default (a = 0) => () => run("persist" + a, [
  a === 0 && ["write", async () => { for (let i = 0; i < 200 && list().length < 5; i++) await wait(5); const W = worldDoc(); W.cfg.eventEvery = 55; W.cfg.diff = 1.3; W.hist.push(["marker", 1, 1]); touchWorld(); flushWorld(); const x = get("aldermoor"); world.setDynamicProperty("t:ald", JSON.stringify([x?.x, x?.z])); check("sites planned", list().length >= 5, list().length); }],
  a === 1 && ["read", async () => { const W = worldDoc(); eq("setting", W.cfg.eventEvery, 55); eq("strength", W.cfg.diff, 1.3); check("history", W.hist.some(h => h[0] === "marker")); const x = get("aldermoor"); eq("towns do not move", JSON.stringify([x?.x, x?.z]), world.getDynamicProperty("t:ald")); log("sites", list().length); }],
].filter(Boolean));
