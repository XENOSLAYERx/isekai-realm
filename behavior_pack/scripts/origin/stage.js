// Cutscene toolkit: input lock, cinematic camera, voice lines, temporary actors. A scene ends cleanly if its player leaves.
import { EasingType, InputPermissionCategory as IP, world } from "@minecraft/server";
import { alive, now, report, up, wait } from "../core/util.js"; import { worldDoc, touchWorld } from "../core/store.js";
import { DIMS, get, raise, mark } from "../world/sites.js"; import * as fx from "../fx/fx.js";
class Gone extends Error { }
export class Scene {
  constructor(s, name) { this.s = s; this.p = s.p; this.actors = []; this.id = `${name}:${now()}`; s.scene = this.id; this.lock(true); }
  ok() { if (!this.p.isValid || this.s.scene !== this.id || !alive(this.p)) throw new Gone(); return true; }
  async wait(t) { for (let i = 0; i < t; i += 10) { await wait(Math.min(10, t - i)); this.ok(); } }
  lock(on) { try { const ip = this.p.inputPermissions; for (const c of [IP.Movement, IP.Jump, IP.Sneak]) ip.setPermissionCategory(c, !on); } catch { } }
  /** Camera move. from/to are world positions; t in seconds. */
  cam(loc, face, t = 0, ease = EasingType.InOutSine) { try { this.p.camera.setCamera("minecraft:free", { location: loc, facingLocation: face, ...(t ? { easeOptions: { easeTime: t, easeType: ease } } : {}) }); this.cams = 1; } catch (e) { report("camera", e); } }
  uncam() { if (this.cams) try { this.p.camera.clear(); } catch { } this.cams = 0; }
  title(a, b, inn = 10, stay = 50, out = 16) { this.p.onScreenDisplay.setTitle(a, { subtitle: b, fadeInDuration: inn, stayDuration: stay, fadeOutDuration: out }); }
  /** A spoken line shown as a subtitle, timed to its length. */
  async say(who, text, c = "§f") { this.ok(); this.title(" ", `${c}${text}`, 6, 34 + text.length, 10); if (who) this.p.sendMessage(`§8${who}: §7${text}`); fx.ui(this.p, "ui_talk", .4, .9 + Math.random() * .2); await this.wait(44 + text.length); }
  actor(id, pos, face, name) { try { const e = this.p.dimension.spawnEntity("isekai:" + id, pos, { initialRotation: face ? Math.atan2(-(face.x - pos.x), face.z - pos.z) * 180 / Math.PI : 0 }); e.addTag("isk_actor"); e.nameTag = name ?? ""; e.addEffect("slowness", 20000, { amplifier: 200, showParticles: false }); if (face) e.teleport(pos, { facingLocation: { ...face, y: pos.y + 1.6 } }); this.actors.push(e); return e; } catch (x) { report("actor " + id, x); } }
  end() { for (const a of this.actors) try { if (a.isValid) a.remove(); } catch { } this.actors = []; if (this.p.isValid) { this.uncam(); this.lock(false); } if (this.s.scene === this.id) this.s.scene = null; }
}
/** Runs a scene body; returns true when it finished. */
export async function play(s, name, body) { if (s.scene) return false; const S = new Scene(s, name); try { await body(S); return true; } catch (e) { if (!(e instanceof Gone)) report("scene " + name, e); return false; } finally { S.end(); } }
// ---- the Threshold: one private copy per player who needs it ----------------------------------------------------------------
const held = new Map();
export async function threshold(s) {
  const W = worldDoc(); let i = held.get(s.id); if (i === undefined) { i = 0; const u = new Set(held.values()); while (u.has(i)) i++; held.set(s.id, i); } const k = "th" + i; if (!W.sites[k]) { W.sites[k] = { t: "threshold", k, x: i * 256, y: 40, z: 0, d: DIMS.threshold }; touchWorld(); }
  const x = get(k); for (let n = 0; n < 3 && !x.up; n++) if (!await raise(x, true)) await wait(20); if (!x.up) return null; const m = q => { const r = mark(x, q); return { ...r, pos: r.pos }; }; return { x, arrive: m("arrive"), guide: m("guide"), gate: m("gate") };
}
export const leaveThreshold = s => held.delete(s.id);
/** Waits for the world plan to contain a place. */
export async function planned(k, S) { for (let i = 0; i < 400 && !get(k); i++) { await wait(10); S?.ok(); } return get(k); }
export function sweepActors(dim) { try { for (const e of world.getDimension(dim).getEntities({ tags: ["isk_actor"] })) e.remove(); } catch { } }
void up;
