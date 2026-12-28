// The television's cameras for your own view: beside the track, from above, just ahead of your wheel, low beside your cranks, each for some seconds, the background soft. After the finish of a
// ride for a few seconds, or for as long as you like (the camera "TV" in the pause menu, or the V key). [velodrome, 28 Dec 2026]
//
//   nextShot(s, last, k)       which picture follows at track metre s: 'front' | 'over' | 'side' | 'low'     pure
//   new Director(world)        .mode null | 'finish' | 'tv' · finish(seconds) · aim(rider, flat, dt) puts world.camera, returns { focus, aper }
import * as THREE from '../../../vendor/three.js';
import { trackAt, surfaceAt, bankAt, LAP_M, BRIDGE_S, TRACK } from '../../velodrome/track.js';

const W = TRACK.width / 2, ORDER = ['front', 'side', 'over', 'low', 'side'], wrap = (x) => ((x % LAP_M) + LAP_M) % LAP_M, near = (s, m) => { const d = Math.abs(wrap(s) - wrap(m)); return Math.min(d, LAP_M - d); };
export const SHOT = { front: 6.5, over: 6, low: 5.5, side: 9, finishS: 11 };
/** The trackside cameras: { m (track metre), d (right of the line), h }. Low by the barrier, from the infield as a rule; in the bends' middle high up; one under the tunnel's ceiling. */
export const CUTS = [[70, 1, 1.5], [150, 1, 2.6], [245, 1, 1.4], [330, 1, 2.0], [430, -1, 1.7], [520, 1, 2.4], [620, 1, 1.5], [715, 1, 2.8], [800, 1, 1.4], [905, -1, 1.7], [992, 0, 3.6]].map(([m, side, h]) => {
  const turn = bankAt(m).turn || 1, d = side ? side * turn * (W + .75) : 2.9; return { m, d, h }; });
/** Nothing from above where the bridge or the tunnel's roof is in the way. */
export function nextShot(s, last, k) { for (let i = 0; i < ORDER.length; i++) { const q = ORDER[(k + i) % ORDER.length]; if (q === last) continue; if (q === 'over' && (near(s, 0) < 95 || near(s, BRIDGE_S) < 95)) continue; return q; } return 'front'; }
export class Director {
  constructor(world) { this.w = world; this.mode = null; this.left = 0; this.shot = null; this.t = 0; this.k = 0; this.look = new THREE.Vector3(); this.p = new THREE.Vector3(); this.out = { focus: 5, aper: 0 }; }
  finish(s = SHOT.finishS) { if (this.mode === 'tv') return; this.mode = 'finish'; this.left = s; this.shot = null; this.k = 0; }
  set(on) { this.mode = on ? 'tv' : null; this.shot = null; this.w._camInit = false; }
  /** s: track metre; r: where he is; v: his speed. */
  aim(s, r, v, dt) {
    if (this.mode === 'finish' && (this.left -= dt) <= 0) { this.mode = null; this.w._camInit = false; return null; } this.t -= dt; const c = this.w.camera; let cut = false;
    if (this.shot === 'side') { const g = wrap(s - this.cam.m); if (g > 9 && g < LAP_M / 2) this.t = 0; } if (!this.shot || this.t <= 0) {
      this.shot = nextShot(s, this.shot, this.k++); this.t = SHOT[this.shot]; cut = true; if (this.shot === 'side') { const ahead = Math.max(16, v * 3.2), L = CUTS.filter((q) => q.d && wrap(q.m - s) > ahead).sort((a, b) => wrap(a.m - s) - wrap(b.m - s)); this.cam = L[0]; if (wrap(this.cam.m - s) > ahead + v * 6 + 40) this.cam = this.beside(s + ahead + 8); this.t = 30; } }
    const T = trackAt(s), at = (m, d, h) => { const e = Math.max(-W, Math.min(W, d)), q = surfaceAt(m, e, {}), t = trackAt(m); return this.p.set(q.x - t.hz * (d - e), q.y + h, q.z + t.hx * (d - e)); }, want = (x, y, z) => { if (cut) this.look.set(x, y, z); else { const k = 1 - Math.exp(-dt * 10); this.look.x += (x - this.look.x) * k; this.look.y += (y - this.look.y) * k; this.look.z += (z - this.look.z) * k; } }; let fov = 40, aper = 1; const age = 6 - this.t;
    if (this.shot === 'front') { c.position.copy(at(s + 4.6, .9, .85)); want(r.x, r.y + .95, r.z); fov = 40; aper = .9; }
    else if (this.shot === 'over') { c.position.copy(at(s - 3.2 + age * .5, -1.2, 8.6)); want(r.x + T.hx * 2.2, r.y + .5, r.z + T.hz * 2.2); fov = 42; aper = .35; }
    else if (this.shot === 'low') { c.position.copy(at(s + 1.5 - age * .22, 2.5, .42)); want(r.x, r.y + .72, r.z); fov = 46; aper = .8; }
    else { c.position.copy(at(this.cam.m, this.cam.d, this.cam.h)); want(r.x, r.y + .95, r.z); fov = Math.max(9, Math.min(44, 2 * Math.atan(2.0 / c.position.distanceTo(this.look)) * 57.3)); aper = 1.5; }
    if (Math.abs(c.fov - fov) > .01) { c.fov = fov; c.updateProjectionMatrix(); } c.lookAt(this.look); this.w.camTarget.copy(this.look); this.w.camBackM = 1.5; this.cut = cut; this.out.focus = c.position.distanceTo(r); this.out.aper = aper; return this.out;
  }
  /** A camera inside the track at any metre. */
  beside(m) { const q = CUTS.filter((c) => c.d).sort((a, b) => near(a.m, m) - near(b.m, m))[0]; return { m: wrap(m), d: q.d, h: 1.5 }; }
}
