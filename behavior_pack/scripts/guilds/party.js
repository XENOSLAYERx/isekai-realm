// Parties of up to four. Membership lives in the profile, so a reconnect puts you back with your friends.
import { world } from "@minecraft/server"; import { all, sess, touch } from "../core/state.js"; import { now, hpOf } from "../core/util.js"; import { on } from "../core/bus.js"; import { menu } from "../ui/forms.js"; import * as fx from "../fx/fx.js";
export const MAX = 4; export const members = id => id ? [...all()].filter(s => s.party === id) : [];
const set = (s, id) => { s.party = id; s.d.party = id; touch(s); };
export function leaveParty(s) { const L = members(s.party); if (!s.party) return; for (const o of L) if (o !== s) o.p.sendMessage(`§8[§bParty§8] §f${s.name}§7 left.`); set(s, null); const r = L.filter(o => o !== s); if (r.length === 1) set(r[0], null); }
export async function invite(s, o) {
  if (!o?.p.isValid || o.party || !o.d.origin) return "They cannot join right now."; const id = s.party ?? `${s.id}:${now()}`; if (members(id).length >= MAX) return "Your party is full."; if (o.inv > now()) return "They are already considering an invitation."; o.inv = now() + 600; s.p.sendMessage(`§8[§bParty§8] §7Invited §f${o.name}§7.`); fx.ui(o.p, "mark", .8, 1.2);
  const y = await menu(o.p, "Party invitation", [`§f${s.name}§7 invites you to a party.`, "§8Party members share kills, experience and party contracts. They cannot hurt each other."], [{ t: "Join", i: "m_party", f: () => 1 }, { t: "Decline", i: "m_back", f: () => 0 }]); o.inv = 0; if (!y || !s.p.isValid || !o.p.isValid) { if (s.p.isValid) s.p.sendMessage(`§8[§bParty§8] §f${o.name}§7 declined.`); return null; } if (o.party || members(id).length >= MAX) return null; if (!s.party) set(s, id); if (s.party !== id) return null; set(o, id); for (const m of members(id)) m.p.sendMessage(`§8[§bParty§8] §f${o.name}§7 joined.`); return null;
}
export async function partyMenu(s, back) {
  const p = s.p, L = members(s.party), free = [...all()].filter(o => o !== s && !o.party && o.d.origin && o.p.isValid && o.p.dimension.id === p.dimension.id); const row = o => { const h = hpOf(o.p); return `§f${o.name} §7Lv ${o.d.lvl} - §c${h ? Math.round(h.currentValue / h.effectiveMax * 100) : 0}%`; };
  return menu(p, "Party", [L.length > 1 ? L.map(row).join("\n") : "§7You are travelling alone. Invite up to three others: kills, experience and party contracts are shared."], [...free.slice(0, 12).map(o => ({ t: `Invite ${o.name}`, i: "m_party", f: async () => { const e = await invite(s, o); if (e) s.msg = { t: "§7" + e, until: now() + 50 }; } })), L.length > 1 && { t: "Leave party", i: "m_lock", f: () => leaveParty(s) }, back && { t: "Back", i: "m_back", f: back }]);
}
export function init() { on("join", s => { s.party = s.d.party ?? null; if (s.party) s.p.sendMessage(`§8[§bParty§8] §7${members(s.party).length > 1 ? "You rejoin your party." : "Your party is not here yet."}`); }, "party.join"); on("ended", s => leaveParty(s), "party.end"); }
void [world, sess];
