// Inventory helpers that never lose items: anything that does not fit is dropped at the player's feet.
import { ItemStack } from "@minecraft/server";
import { report } from "./util.js";
const inv = p => p.getComponent("minecraft:inventory")?.container;
export function count(p, id) { const c = inv(p); let n = 0; if (c) for (let i = 0; i < c.size; i++) { const s = c.getItem(i); if (s?.typeId === id) n += s.amount; } return n; }
export function take(p, id, n) { if (count(p, id) < n) return false; const c = inv(p); for (let i = 0; i < c.size && n > 0; i++) { const s = c.getItem(i); if (s?.typeId !== id) continue; const k = Math.min(n, s.amount); n -= k; if (k === s.amount) c.setItem(i); else { s.amount -= k; c.setItem(i, s); } } return true; }
export function giveStack(p, st) { const c = inv(p); const rest = c ? c.addItem(st) : st; if (rest) p.dimension.spawnItem(rest, p.location); }
export function give(p, id, n = 1) { try { const m = new ItemStack(id, 1).maxAmount; while (n > 0) { const k = Math.min(n, m); giveStack(p, new ItemStack(id, k)); n -= k; } return true; } catch (e) { report("give " + id, e); return false; } }
export const free = p => { const c = inv(p); return c ? c.emptySlotsCount : 0; };
export { inv };
