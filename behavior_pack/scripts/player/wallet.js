// Crowns are a virtual currency kept in the profile, so they can never be duplicated through inventories.
import { cnt } from "../core/state.js";
import * as fx from "../fx/fx.js";
import { now } from "../core/util.js";
import { ITEMS_RAR } from "../data/names.js";
export function gold(s, v) { const g = Math.max(0, Math.round(v * (v > 0 ? s.D?.gold ?? 1 : 1))); s.d.gold += g; s.gG = (now() - (s.gS ?? 0) < 60 ? s.gG ?? 0 : 0) + g; s.gS = now(); if (g) cnt(s, "earned", g); return g; }
export function pay(s, v) { v = Math.round(v); if (v < 0 || s.d.gold < v) return false; s.d.gold -= v; s.dirty = true; return true; }
const big = { epic: "loot_epic", legendary: "loot_legend", mythic: "loot_legend", divine: "loot_legend", transcendent: "loot_legend" };
export function awardFx(s, id) { const r = ITEMS_RAR[id.replace("isekai:", "")]; fx.ui(s.p, big[r] ?? "loot", .7, 1); if (big[r]) { fx.p(s.p.dimension, "confetti", { x: s.p.location.x, y: s.p.location.y + 2, z: s.p.location.z }, { c: "#ffd84a" }, "cosmetic"); } }
