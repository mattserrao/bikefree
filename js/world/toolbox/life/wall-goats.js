// Goats that come leaping down a wall of rock from ledge to ledge as the rider draws near, gather on the road well ahead of him, run on before him and turn off to graze. [sacalobra treatment, 26 Dec 2026]
//
//   scene "wallGoats": [{ "fromM": the rider's metre when the first one jumps, "overM": how many metres of riding until the last has, 40; "toM": the metre where they leave the road, "paths": [[[metre, metres right of the road's middle, height over the sea], …], …] each from its place high on the wall down to the road's edge,
//     "kind": a name in figures/animals.js ANIMALS, or a list; "leadM": the nearest runs so far ahead of the rider, 17; "longM": how long the band is, 34; "out": [where they end, metres right of the road (minus: left), how far they scatter], [-9, 5]; "dropM": metres of riding for one goat's way down, 26; "scale": 1.05 }]
//   const G = new WallGoats(parent, list, { frameAt, heightAt, where: (camera position) → the rider's metre or null, low, land })      G.tick(dt, camera) · G.dispose()
// Where each one is follows from where the rider is alone: they wait when he waits, and none is ever nearer than leadM ahead. One draw a kind. Silent.
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';
import { animalGeometry, animalMaterial } from './figures/animals.js';

const ss = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); }, mix = (a, b, t) => a + (b - a) * t;
/** One goat for a rider at metre s: { m: the road's metre, lat, y: a height of its own or null (on the ground), run: 0–1, leap: 0–1 in the air }. g: { path, at: when it jumps, slot: metres ahead of the rider, side: its place across the road, out }        pure */
export function goatAt(c, g, s) {
  const P = g.path, drop = c.dropM ?? 26, k = (s - g.at) / drop, last = P[P.length - 1]; if (k <= 0) return { m: P[0][0], lat: P[0][1], y: P[0][2], run: 0, leap: 0 };
  if (k < 1) {      // (a stand on each ledge, then a leap to the next)
    const n = P.length - 1, u = k * n, i = Math.min(n - 1, Math.floor(u)), f = ss(.34, 1, u - i), a = P[i], b = P[i + 1], up = 4 * f * (1 - f) * (.5 + .10 * Math.abs(a[2] - b[2])); return { m: mix(a[0], b[0], f), lat: mix(a[1], b[1], f), y: mix(a[2], b[2], f) + up, run: f > .02 && f < .98 ? 1 : 0, leap: f > .02 && f < .98 ? 1 : 0 };
  }
  // on the road: from where it landed it falls in at its place ahead of him; it never waits for him to catch up
  const t = s - g.at - drop, own = s + g.slot, m = Math.max(last[0], own), on = ss(0, 14, Math.max(t, m - last[0])), off = ss(c.toM - g.slot * .55, c.toM - g.slot * .55 + 34, s);
  if (off >= 1) return { m: g.end, lat: g.out, y: null, run: 0, leap: 0 };
  return { m: mix(m, g.end, off * off), lat: mix(mix(last[1], g.side, on), g.out, off), y: null, run: m > last[0] + .01 || off > 0 ? 1 : 0, leap: 0 };
}

export class WallGoats {
  constructor(parent, list, { frameAt, heightAt, where, low = false, land = () => null }) {
    Object.assign(this, { frameAt, heightAt, where, land }); this.group = new THREE.Group(); this.group.name = 'Wall goats'; parent.add(this.group); this._m = new THREE.Matrix4(); this._q = new THREE.Quaternion(); this._e = new THREE.Euler(0, 0, 0, 'YXZ'); this._v = new THREE.Vector3(); this._s = new THREE.Vector3(); const col = new THREE.Color();
    this.sets = (list || []).map((c, i) => {
      const R = randomSequence(7411 + i * 31), kinds = [].concat(c.kind || 'goatBrown'), paths = c.paths.filter((_, j) => !low || j % 2 === 0), n = paths.length, lead = c.leadM ?? 17, long = c.longM ?? 34, [out, wide] = c.out || [-9, 5], clock = { value: 0 };
      const G = paths.map((path, j) => { const f = n > 1 ? j / (n - 1) : 0, slot = lead + long * f; return { path, at: c.fromM + (c.overM ?? 40) * (1 - f) + (R() - .5) * 5, slot, side: (R() * 2 - 1) * 2.3, end: c.toM + slot * .45 + 12 + (R() - .5) * 16, out: out + (R() * 2 - 1) * wide, kind: kinds[j % kinds.length], ph: R(), turn: R() * 6.283, k: .86 + .3 * R() }; });
      const by = new Map(); for (const g of G) (by.get(g.kind) || by.set(g.kind, []).get(g.kind)).push(g);
      const meshes = [...by].map(([kind, L]) => { const mat = animalMaterial(kind, clock); mat.userData.runs = true; const w = (mat.userData.uniforms || {}).uWalk; if (w) w.value = -Math.abs(w.value || .8); const g = new THREE.InstancedMesh(animalGeometry(kind), mat, L.length); g.customDepthMaterial = mat.userData.depth; g.instanceMatrix.setUsage(THREE.DynamicDrawUsage); L.forEach((p, k) => g.setColorAt(k, col.setRGB(p.ph, 1, 0))); g.castShadow = g.receiveShadow = true; g.frustumCulled = false; g.name = `Wall goats ${kind}`; g.userData.list = L; g.visible = false; this.group.add(g); return g; });
      return { c, meshes, clock, s: null };
    });
  }
  _put(g, p) { const f = this.frameAt(Math.max(0, p.m)), x = f.x - f.fz * p.lat, z = f.z + f.fx * p.lat; let y = p.y; if (y == null) { const L = this.land(); y = L?.has?.(x, z) ? L.linAt(x, z) : this.heightAt(x, z); if (Math.abs(p.lat) < 5) y = Math.max(y, f.y - (Math.abs(p.lat) < 3.4 ? 0 : .2)); } return { x, y, z, f }; }
  tick(dt, camera) {
    const c = camera?.position; if (!c) return; const s0 = this.where?.(c), s = s0 == null ? null : s0 + 5;
    for (const S of this.sets) {
      const on = s != null && s > S.c.fromM - 360 && s < S.c.toM + 220; for (const g of S.meshes) g.visible = on; if (!on) { S.s = null; continue; }
      const jump = S.s == null || Math.abs(s - S.s) > 40, was = jump ? s : S.s; S.s = was + (s - was) * (jump ? 1 : 1 - Math.exp(-dt * 6)); const went = S.s - was; S.clock.value += Math.max(0, went) * .30 + dt * .02; const size = S.c.scale ?? 1.05; let any = 0;
      for (const g of S.meshes) {
        const U = g.material.userData.uniforms, fast = Math.abs(U.uWalk.value) * 8.976; g.userData.list.forEach((q, i) => {
          const p = goatAt(S.c, q, S.s), e = goatAt(S.c, q, S.s + 1.2), a = this._put(q, p), b = this._put(q, e), dx = b.x - a.x, dz = b.z - a.z, far = Math.hypot(dx, dz); if (p.run) any++;
          const go = far > .05 ? Math.atan2(dx, dz) : null; if (jump || q.yaw == null) q.yaw = go ?? q.turn; if (go != null && !jump) q.yaw += Math.atan2(Math.sin(go - q.yaw), Math.cos(go - q.yaw)) * Math.min(1, dt * 7); const beat = (S.clock.value + q.ph * 97) * fast, tilt = p.leap ? Math.max(-.7, Math.min(.5, -(e.y - p.y) * .22)) : p.run ? Math.sin(beat + .4) * .09 : 0;
          this._e.set(tilt, q.yaw, 0); this._q.setFromEuler(this._e); g.setMatrixAt(i, this._m.compose(this._v.set(a.x, a.y - .02 + (p.run && !p.leap ? (.5 + .5 * Math.sin(beat + 1.9)) * .16 : 0), a.z), this._q, this._s.setScalar(size * q.k)));
        }); g.instanceMatrix.needsUpdate = true; }
      const gal = any ? 1 : 0; S.gal = jump ? gal : (S.gal || 0) + (gal - (S.gal || 0)) * Math.min(1, dt * 2.5); for (const g of S.meshes) if (g.material.userData.uniforms.uGallop) g.material.userData.uniforms.uGallop.value = S.gal;
    }
  }
  dispose() { for (const S of this.sets) for (const g of S.meshes) { g.material.userData.depth?.dispose(); g.material.dispose(); g.dispose(); } this.group.removeFromParent(); }
}
