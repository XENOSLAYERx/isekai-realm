// Display names for every item in the pack, derived from the generated tables.
import { WEAPONS, ARMOR, ACC, USE, MATS, RCODE } from "./gen_items.js";
export const ITEMS_NAME = {}, ITEMS_RAR = {};
for (const T of [WEAPONS, ARMOR, ACC, USE, MATS]) for (const k in T) { ITEMS_NAME[k] = T[k].name; ITEMS_RAR[k] = T[k].rar; }
export const nameOf = id => { const k = id.replace("isekai:", ""); return ITEMS_NAME[k] ?? id.replace("minecraft:", "").replace(/_/g, " ").replace(/\b\w/g, c => c.toUpperCase()); };
export const colOf = id => "§" + (RCODE[ITEMS_RAR[id.replace("isekai:", "")]] ?? "f");
