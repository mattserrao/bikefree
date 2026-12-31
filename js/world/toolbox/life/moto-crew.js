// A crew on dirt bikes and quads: they come out of a side street, fall in round the rider, weave past close by, pull wheelies, and roar off ahead. [philadelphia, 31 Dec 2026]
//
//   scene "motoCrew": { "fromM", "toM": the ride's metres they are with him, "bikes": 4, "quads": 2, "near": -.2 (how close they come to the road's middle, m right of it (− left); the rider is 1.54 m right), "out": -4.3 (how far out), "colors": [...] }
//   const C = new MotoCrew(parent, cfg, { frameAt: (m) → { x, y, z, fx, fz, rx, rz }, at: () → the ride's metre, night })      C.tick(dt, camera) · C.dispose()
//   planOf(i, n, t, cfg)      where one of them wants to be at time t: { lead: m ahead of the rider, lat }        pure
//   wheelie(t, seed, long)      how far his front wheel is up, 0–1        pure
// They keep to the rider's own pace, so they are as close at 10 km/h as at 50. Nobody comes nearer than "near". Silent. Two draws (each kind of machine with its rider on it), only near their stretch.
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';
import { roadTop } from './relay.js';
import { VehBuilder, PART, vehicleMaterial, setPaint } from './figures/vehicles.js';
import { CLIP, FIT, posedFigure, randomLook } from './figures/people.js';
const cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), ease = (t) => { const k = cl(t); return k * k * (3 - 2 * k); };
export function planOf(i, n, t, { near = -.2, out = -4.3 } = {}) {
  const a = i / n * 6.283, w = .33 + .05 * ((i * 7) % 3), k = .5 + .5 * Math.sin(t * w + a * 1.7), row = i / Math.max(1, n - 1);
  return { lead: -7 + 26 * row + 2.0 * Math.sin(t * .31 + a), lat: out + (near - out) * ease(k) };      // (each keeps his place in the line: they swing across it, never into each other)
}
export function wheelie(t, seed, long = 4.6) { const T = 11 + 7 * seed, u = (t + seed * 31) % T; return u > long ? 0 : ease(u / .7) * ease((long - u) / .8) * (1 + .06 * Math.sin(u * 7)); }
/** the machine and who rides it; wheels turn by the part's own hub        pure but for its colours */
export function machine(quad, seed = 5) {
  const M = new VehBuilder(), R = randomSequence(seed), X = '#1b1c1f', S = '#a7adb4', W = quad ? [[-.44, .29, .60], [.44, .29, .60], [-.46, .29, -.56], [.46, .29, -.56]] : [[0, .35, .76], [0, .33, -.70]];
  for (const [x, r, z] of W) { for (const sd of quad ? [x < 0 ? -1 : 1] : [-1, 1]) M.wheel(x, r, z, r, quad ? .24 : .10, sd, 16); if (!quad) { M.set(X); for (let k = 0; k < 22; k++) { const a = k / 22 * 6.283; M.rbox([x, r + Math.cos(a) * r, z + Math.sin(a) * r], [.085, .022, .042], .004); } } }
  if (quad) {
    M.set('#33363b').rbox([0, .46, 0], [.42, .22, .95], .06); M.set(S); for (const s of [-1, 1]) { M.rod([s * .14, .42, .5], [s * .40, .32, .60], .025, 5); M.rod([s * .14, .42, -.48], [s * .40, .32, -.56], .03, 5); M.rod([s * .30, .30, .38], [s * .30, .30, -.32], .025, 5); }
    M.paint().rbox([0, .70, .30], [.34, .20, .52], .09); for (const s of [-1, 1]) { M.rbox([s * .40, .66, .58], [.34, .05, .50], .02, { rakeF: .1 }); M.rbox([s * .42, .68, -.56], [.36, .05, .54], .02); } M.rbox([0, .68, .78], [.36, .14, .20], .05); M.set(X).rbox([0, .78, -.28], [.27, .10, .66], .04);
    M.set('#fff6dc', PART.HEAD); for (const s of [-1, 1]) M.ellipsoid([s * .12, .70, .89], [.055, .045, .03], 2, 8);
  } else {
    M.set('#33363b').rbox([0, .56, .02], [.22, .30, .34], .06); M.set(S).rod([0, .40, .22], [0, .98, .44], .028, 6).rod([.10, .60, .05], [.13, .74, -.62], .04, 7); M.rod([0, .46, -.12], [0, .33, -.70], .035, 5);
    for (const s of [-1, 1]) { M.set('#c9a23a').rod([s * .075, .35, .76], [s * .075, .98, .47], .022, 6); M.set(S).rod([s * .06, .52, -.14], [s * .06, .33, -.70], .02, 5); }
    M.paint().rbox([0, .74, .76], [.13, .035, .62], .015, { rakeF: .04 }); for (const s of [-1, 1]) { M.rbox([s * .12, .80, .22], [.045, .28, .42], .02, { rakeF: .16 }); M.rbox([s * .10, .78, -.50], [.04, .16, .36], .015); } M.rbox([0, .90, .10], [.18, .12, .34], .05); M.rbox([0, .86, -.78], [.13, .035, .46], .015); M.rbox([0, .98, .60], [.17, .22, .04], .015); M.set(X).rbox([0, .90, -.30], [.15, .07, .74], .03);
    M.set('#fff6dc', PART.HEAD).ellipsoid([0, .97, .63], [.055, .06, .025], 2, 8);
  }
  M.set(X).rod([-.36, 1.04, .38], [.36, 1.04, .38], .016, 6); for (const s of [-1, 1]) M.rod([s * .24, 1.04, .38], [s * .37, 1.04, .37], .024, 6); M.set('#b0201a', PART.TAIL).ellipsoid([0, quad ? .74 : .86, quad ? -.84 : -1.0], [.06, .03, .025], 2, 6);
  const look = { ...randomLook(R, { kids: 0, helmet: true, jackets: 1, sleeves: 1, shirts: [quad ? '#8a2f2a' : '#262a33'] }) }; look.skin = new THREE.Color('#7a5238'); if (look.accent) look.accent = new THREE.Color(quad ? '#e8b21e' : '#d8dade'); look.pants = new THREE.Color(quad ? '#3b4a66' : '#25282c'); look.bits |= FIT.LONG_PANTS | FIT.SLEEVES | FIT.HELMET;
  M.merge(posedFigure(look, CLIP.moto, { lod: 'hi', plain: true }), new THREE.Matrix4().makeTranslation(0, quad ? .0 : .06, 0)); return M.geometry();
}
export class MotoCrew {
  constructor(parent, cfg, { frameAt, at, night }) {
    Object.assign(this, { cfg, frameAt, at }); this.group = new THREE.Group(); this.group.name = 'Movers: the crew'; parent.add(this.group); this.mat = vehicleMaterial(night); const nb = cfg.bikes ?? 4, nq = cfg.quads ?? 2, C = cfg.colors || ['#e8501e', '#1f6fd0', '#f0c020', '#23a05a', '#d8dade', '#c0202c'];
    this.kinds = [[false, nb], [true, nq]].filter(([, n]) => n).map(([quad, n]) => { const g = machine(quad, quad ? 9 : 5); g.setAttribute('iPaint', new THREE.InstancedBufferAttribute(new Float32Array(n * 3).fill(1), 3)); g.setAttribute('iMove', new THREE.InstancedBufferAttribute(new Float32Array(n * 2), 2)); const m = new THREE.InstancedMesh(g, this.mat, n); m.name = quad ? 'Movers: quads' : 'Movers: dirt bikes'; m.frustumCulled = false; m.castShadow = true; this.group.add(m); return { quad, m, n }; });
    this.list = []; let i = 0; for (const K of this.kinds) for (let k = 0; k < K.n; k++, i++) { setPaint(K.m, k, C[i % C.length]); this.list.push({ K, k, i, seed: ((i * 137 + 41) % 97) / 97, off: 0, lat: 0, dist: 0, yaw: 0, up: 0 }); } this.n = this.list.length; this.t = 0; this.gone = null; this.group.visible = false; this.M = new THREE.Matrix4(); this.q = new THREE.Quaternion(); this.e = new THREE.Euler(0, 0, 0, 'YXZ'); this.p = new THREE.Vector3(); this.one = new THREE.Vector3(1, 1, 1);
  }
  tick(dt) {
    const s = this.at?.(), { fromM, toM } = this.cfg; if (s == null) return; const on = s > fromM - 60 && s < toM + 260; if (!on) { this.group.visible = false; this.was = null; return; } dt = Math.min(.1, dt || 0); this.t += dt; const jump = this.was == null || Math.abs(s - this.was) > 40, v = jump || dt <= 0 ? this.v || 7 : (this.v || 7) + (cl((s - this.was) / dt, 0, 25) - (this.v || 7)) * (1 - Math.exp(-dt * 2)); this.v = v; this.was = s; this.group.visible = true;
    if (s > fromM && s < toM) this.with = jump && s > fromM + 60 ? 1 : cl((this.with || 0) + dt * .16); else if (s <= fromM) this.with = 0; this.away = s >= toM ? (this.away || 0) + dt : 0;
    for (const r of this.list) {
      const P = planOf(r.i, this.n, this.t, this.cfg), k = ease(this.with || 0), lead = P.lead * k + (-46 - r.i * 7) * (1 - k) + 5.5 * this.away * this.away * .5 + this.away * 4, lat = P.lat * k + (this.cfg.out ?? -4.3) * (1 - k); if (jump) { r.off = lead; r.lat = lat; }
      const o0 = r.off, l0 = r.lat, st = cl(dt * 2.2); r.off += (lead - r.off) * st; r.lat += (lat - r.lat) * st; const go = v + (dt > 0 ? (r.off - o0) / dt : 0), side = dt > 0 ? (r.lat - l0) / dt : 0; r.dist += go * dt; const m = s + r.off, f = this.frameAt(Math.max(0, m));
      const up = wheelie(this.t, r.seed, r.K.quad ? 3.6 : 5) * cl((go - 2.5) / 3) * cl(k * 3 - 2) * (r.K.quad ? .62 : .80); r.up += (up - r.up) * Math.min(1, dt * 7); const along = Math.atan2(f.fx, f.fz), want = cl(Math.atan2(side, Math.max(3, go)), -.35, .35); r.yaw += (want - r.yaw) * Math.min(1, dt * 5); const zr = r.K.quad ? -.56 : -.70, hub = r.K.quad ? .29 : .33, a = -r.up, bob = .008 * Math.sin(this.t * 31 + r.i) * cl(go / 4);
      // up on the back wheel: turned about its hub, which stays where it is
      this.e.set(a, along - r.yaw, cl(side * .10, -.22, .22)); this.q.setFromEuler(this.e); this.p.set(0, -hub, -zr).applyQuaternion(this.q); const x = f.x + f.rx * r.lat, z = f.z + f.rz * r.lat, back = Math.sin(along - r.yaw), fore = Math.cos(along - r.yaw); r.K.m.setMatrixAt(r.k, this.M.compose(this.p.set(this.p.x + x + back * zr, this.p.y + hub + f.y + roadTop(r.lat) + bob, this.p.z + z + fore * zr), this.q, this.one)); r.K.m.geometry.attributes.iMove.setXY(r.k, r.dist, 0);
    }
    for (const K of this.kinds) { K.m.instanceMatrix.needsUpdate = true; K.m.geometry.attributes.iMove.needsUpdate = true; }
  }
  dispose() { for (const K of this.kinds) { K.m.geometry.dispose(); K.m.dispose(); } this.mat.dispose(); this.group.removeFromParent(); }
}
