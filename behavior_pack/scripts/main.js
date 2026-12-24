// Entry point: registers everything once. Order matters only where noted.
import { system, world } from "@minecraft/server";
import * as engine from "./performance/engine.js"; import * as damage from "./core/damage.js"; import * as status from "./core/status.js";
import { ownerId, ownerOf } from "./combat/targets.js"; import * as proj from "./combat/projectiles.js"; import * as combat from "./combat/combat.js";
import * as ops from "./skills/ops.js"; import * as skills from "./skills/skills.js"; import * as uniques from "./skills/uniques.js"; import * as races from "./races/races.js";
import * as registry from "./entities/registry.js"; import * as ai from "./entities/ai.js"; import * as allies from "./entities/allies.js";
import * as life from "./player/lifecycle.js"; import * as items from "./player/items.js"; import * as progress from "./player/progress.js"; import * as hud from "./ui/hud.js";
import { MODULES } from "./modules.js"; import { report } from "./core/util.js";
damage.setOwner(ownerId, ownerOf);
for (const m of [engine, damage, status, proj, ops, registry, allies, ai, hud, ...MODULES]) { try { m.start?.(); } catch (e) { report("start", e); } }
for (const m of [skills, uniques, races, combat, items, progress, life, ...MODULES]) { try { m.init?.(); } catch (e) { report("init", e); } }
system.beforeEvents.startup.subscribe(ev => { for (const m of MODULES) try { m.startup?.(ev); } catch (e) { report("startup", e); } });
world.afterEvents.worldLoad.subscribe(() => console.warn("[isekai] ready"));
