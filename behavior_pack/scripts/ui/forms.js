// Thin layer over server-ui. Every menu goes through here, so tests can answer menus with a driver and players who are
// still in another screen (chat, inventory) are retried instead of silently losing the window.
import { ActionFormData, ModalFormData, FormCancelationReason } from "@minecraft/server-ui";
import { alive, report, wait } from "../core/util.js";
import { sess } from "../core/state.js";
import * as fx from "../fx/fx.js";
let drv = null; export const setDriver = f => { drv = f; };
export const ico = k => k ? k.includes("/") ? k : "textures/ui/isekai/" + k : undefined; export const itemIco = id => "textures/items/isekai/" + id.replace("isekai:", "");
async function show(p, f) { for (let i = 0; i < 40; i++) { if (!p.isValid) return { canceled: true }; const r = await f.show(p); if (r.canceled && r.cancelationReason === FormCancelationReason.UserBusy) { await wait(8); continue; } return r; } return { canceled: true }; }
const open = new Set(); export const busy = p => open.has(p.id);
/** menu(p, title, body, [{t, i, f}]) - resolves to the value of the chosen button's f, or undefined when closed.
 *  Body entries may be strings, or {h} header, {l} label, {d:1} divider. */
export async function menu(p, title, body, btns, o = {}) {
  btns = btns.filter(Boolean); const parts = Array.isArray(body) ? body.filter(x => x !== null && x !== undefined && x !== false) : [body]; let i;
  if (drv) i = await drv({ p, kind: "menu", title, body: parts.map(x => typeof x === "string" ? x : x.h ?? x.l ?? "").join("\n"), buttons: btns.map(b => b.t) });
  else { const f = new ActionFormData().title(title); for (const x of parts) { if (typeof x === "string") f.label(x); else if (x.h) f.header(x.h); else if (x.d) f.divider(); else f.label(x.l); } for (const b of btns) { if (b.h) f.header(b.h); const c = ico(b.i); c ? f.button(b.t, c.endsWith(".png") ? c : c) : f.button(b.t); } open.add(p.id); let r; try { r = await show(p, f); } catch (e) { report("form " + title, e); } finally { open.delete(p.id); } i = !r || r.canceled ? undefined : r.selection; }
  if (i === undefined || i === null || !btns[i]) { if (o.must && p.isValid && (sess(p)?.scene || o.always)) { await wait(12); return menu(p, title, body, btns, o); } return undefined; } if (!p.isValid) return undefined; fx.ui(p, "ui_click", .5, 1); return btns[i].f ? await btns[i].f() : i;
}
/** modal(p, title, [{k:"toggle"|"slider"|"drop"|"text"|"label", l, v, min, max, step, items, ph}], submit) -> values or undefined */
export async function modal(p, title, fields, submit = "Confirm") {
  const real = fields.filter(x => x.k !== "label" && x.k !== "header"); if (drv) return drv({ p, kind: "modal", title, fields }); const f = new ModalFormData().title(title).submitButton(submit);
  for (const x of fields) { if (x.k === "toggle") f.toggle(x.l, { defaultValue: !!x.v, tooltip: x.tip }); else if (x.k === "slider") f.slider(x.l, x.min, x.max, { valueStep: x.step ?? 1, defaultValue: x.v, tooltip: x.tip }); else if (x.k === "drop") f.dropdown(x.l, x.items, { defaultValueIndex: x.v ?? 0, tooltip: x.tip }); else if (x.k === "text") f.textField(x.l, x.ph ?? "", { defaultValue: x.v ?? "" }); else if (x.k === "header") f.header(x.l); else f.label(x.l); }
  open.add(p.id); try { const r = await show(p, f); if (r.canceled || !p.isValid) return undefined; const v = r.formValues; return v.length === real.length ? v : v.filter((_, i) => fields[i].k !== "label" && fields[i].k !== "header"); } catch (e) { report("modal " + title, e); } finally { open.delete(p.id); } return undefined;
}
export const confirm = (p, title, body, yes = "Yes", no = "No") => menu(p, title, body, [{ t: yes, f: () => true }, { t: no, i: "m_back", f: () => false }]);
void alive;
