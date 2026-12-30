// The camera on a win: it leaves its place behind the rider, goes round him on the open side of the road until it looks him in the face, stays with his salute, and comes back.
// Laid over whatever the world's own camera does, so nothing of that changes. Not for an emote played with the button, nor with reduced motion. [fans and animation, 30 Dec 2026]
//
//   const S = new WinSwing()      S.start() · each frame: S.before(camera), the world's camera, S.after(camera, target, rider, dt, groundAt, keep)      keep(p): moves a place back over the road (no walls, no fans)
import * as THREE from '../../../../vendor/three.js';

export const SWING = { inS: 1.3, holdS: 1.9, outS: 1.3, deg: 152, driftDeg: 14, near: .86, upM: 1.35, lookM: 1.22 };
const ease = (x) => { const t = Math.max(0, Math.min(1, x)); return t * t * t * (t * (t * 6 - 15) + 10); };
/** How far round it is (0–1) and how long the whole takes.        pure */
export const swingAt = (t, S = SWING) => (t < S.inS ? ease(t / S.inS) : t < S.inS + S.holdS ? 1 : 1 - ease((t - S.inS - S.holdS) / S.outS));
export const swingS = (S = SWING) => S.inS + S.holdS + S.outS;

/** A place no farther than most m from the road's middle. at(x, z) → { pos, fwd } of the road beside it, or null.        pure */
export function overRoad(p, at, most = 3.1) { const q = at(p.x, p.z); if (!q) return p; const L = Math.hypot(q.fwd.x, q.fwd.z) || 1, rx = -q.fwd.z / L, rz = q.fwd.x / L, lat = (p.x - q.pos.x) * rx + (p.z - q.pos.z) * rz, d = Math.max(-most, Math.min(most, lat)) - lat; p.x += rx * d; p.z += rz * d; return p; }

export class WinSwing {
  constructor() { this.t = null; this.own = new THREE.Vector3(); this.look = new THREE.Vector3(); this.kept = false; }
  start() { if (typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches) return false; if (this.t == null) this.t = 0; return true; }
  get on() { return this.t != null; }
  /** The world's camera goes on from where it was itself. */
  before(camera) { if (this.kept) { camera.position.copy(this.own); this.kept = false; } }
  after(camera, target, rider, dt, groundAt = null, keep = null) {
    if (this.t == null) return; this.t += Math.min(dt, .1); if (this.t >= swingS()) { this.t = null; return; }
    const k = swingAt(this.t), a = -(SWING.deg + SWING.driftDeg * Math.min(1, this.t / swingS())) * Math.PI / 180 * k; this.own.copy(camera.position); this.kept = true;
    const x = camera.position.x - rider.x, y = camera.position.y - rider.y, z = camera.position.z - rider.z, c = Math.cos(a), s = Math.sin(a), r = 1 + (SWING.near - 1) * k + .25 * Math.sin(Math.PI * k) * (1 - k);
    camera.position.set(rider.x + (x * c + z * s) * r, rider.y + y + (SWING.upM - y) * k, rider.z + (-x * s + z * c) * r); keep?.(camera.position); const g = groundAt?.(camera.position.x, camera.position.z); if (g != null && camera.position.y < g + .7) camera.position.y = g + .7;
    this.look.set(rider.x, rider.y + SWING.lookM, rider.z).lerp(target, 1 - Math.min(1, k * 1.6)); camera.lookAt(this.look);
  }
}
/** A win's salute on a world's rider, and the camera round him: → was there a rider to play it. */
export function celebrate(world, name) { const ok = world.rider?.emote?.(name, { force: true, slow: .66 }) || false; if (ok) (world.winSwing ||= new WinSwing()).start(); return ok; }
