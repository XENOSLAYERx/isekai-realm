// Tiny event bus so systems (quests, uniques, titles, UI) can react without importing each other.
import { guard } from "./util.js";
const m = new Map();
export const on = (ev, fn, where = ev) => { if (!m.has(ev)) m.set(ev, []); m.get(ev).push(guard("bus:" + where, fn)); };
export const emit = (ev, ...a) => { const l = m.get(ev); if (l) for (const f of l) f(...a); };
