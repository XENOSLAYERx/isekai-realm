import { world } from "@minecraft/server"; import { log, wait } from "./h.js"; import { hold } from "../world/sites.js";
export default () => (async () => { await wait(20); const d = world.getDimension("overworld"); const P = { x: 16, y: 63, z: -663 };
  const q = (n, p, o) => { const t = Date.now(); let r; try { r = d.calculateClosestBiomeFromSeed(p, n, o); } catch (e) { r = String(e); } log(n, JSON.stringify(o), JSON.stringify(r), Date.now() - t, "ms"); };
  for (const n of ["minecraft:ocean", "ocean", "minecraft:deep_ocean", "minecraft:plains", "minecraft:mesa", "minecraft:desert", "minecraft:river", "minecraft:beach"]) { q(n, P); q(n, P, { boundingSize: { x: 420, y: 64, z: 420 } }); await wait(2); }
  await hold("pp", d, { x: 0, y: 0, z: -680 }, { x: 32, y: 0, z: -640 }); log("actual", d.getBiome({ x: 16, y: 63, z: -663 }).id); })();
