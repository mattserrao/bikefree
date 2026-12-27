// A small herd that grazes beside the road until the rider is close, then runs along with him for a stretch and turns away over the plain. [chalten treatment, 24 Dec 2026]
//
//   scene "herdRun": [{ "fromM", "toM": the stretch they run, "side", "lat": m from the road's middle, 17, "outLat": where they end, 75, "kind": a name in figures/animals.js ANIMALS, "count": 8, "leadM": how far ahead of the rider, 16, "spreadM": 9, "scale": 1, "smooth": true: near by each wears its grown skin (js/engine/beasts.js) }]
//   const H = new HerdRun(parent, list, { frameAt, heightAt, index, dist, low })      H.tick(dt, camera) · H.dispose()
// Where they are follows from where the rider is alone, eased, so they keep his pace at any speed and stand when he stands. One draw a herd, only within 500 m. Silent.
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';
import { Herds } from './figures/animals.js';

const ease = (t) => { const k = Math.max(0, Math.min(1, t)); return k * k * (3 - 2 * k); };
/** The herd's middle for a rider at s: { m along, lat from the road, run 0–1 how fast against him }        pure */
export function herdAt(c, s) {
  const lead = c.leadM ?? 16, start = c.fromM, near = start - 45, end = c.toM; if (s <= near) return { m: start, lat: c.lat ?? 17, run: 0 };
  const go = near + (start - near) * .55, m = s < go ? start : Math.min(end + lead, Math.max(start, start + (s - go) + (lead - (start - go)) * ease((s - go) / 60))), off = ease((s - end) / 90); return { m: m + off * 25, lat: (c.lat ?? 17) + ((c.outLat ?? 75) - (c.lat ?? 17)) * off, run: s < go ? 0 : off >= 1 ? 0 : 1 };
}
export class HerdRun {
  constructor(parent, list, { frameAt, heightAt, index, dist, low = false }) {
    this.group = new THREE.Group(); this.group.name = 'A running herd'; parent.add(this.group); this.o = { frameAt, heightAt, index, dist }; this.materials = []; this._m = new THREE.Matrix4(); this._e = new THREE.Euler();
    this.sets = list.map((c, i) => {
      const R = randomSequence(4177 + i), n = low ? Math.ceil((c.count || 8) * .6) : c.count || 8, r = c.spreadM || 9, H = new Herds(), clock = { value: 0 }, mats = new Map(), A = [];
      for (let q = 0; A.length < n && q < n * 40; q++) { const a = (R() * 2 - 1) * r, b = (R() * 2 - 1) * r * .5; if (!A.some((p) => Math.hypot(p.a - a, p.b - b) < 2.1)) A.push({ a, b, k: .85 + R() * .3, turn: R() * 6.283 }); }
      for (const p of A) H.add(c.kind || 'vicuna', 0, 0, 0, 0, { walk: true, radius: 0, phase: R() }); const mesh = H.meshes(mats, clock, 'Herd')[0]; for (const m of mats.values()) { this.materials.push(m); m.userData.runs = true; const w = (m.userData.uniforms || {}).uWalk; if (w) w.value = -Math.abs(w.value || .8); }
      mesh.frustumCulled = false; mesh.visible = false; this.group.add(mesh); return { c, A, mesh, clock, m: null, yaw: null };
    });
  }
  tick(dt, camera) {
    const c = camera?.position || camera; if (!c) return; const hit = this.o.index.nearest(c.x, c.z, 60); if (!hit) return; const s = this.o.dist[hit.i] + 5;
    for (const q of this.sets) {
      const on = s > q.c.fromM - 500 && s < q.c.toM + 420; q.mesh.visible = on; if (!on) { q.m = null; continue; }
      const h = herdAt(q.c, s), k = q.m == null || Math.abs(h.m - q.m) > 60 ? 1 : 1 - Math.exp(-dt * 2.2), was = q.m ?? h.m; q.m = was + (h.m - was) * k; q.lat = q.lat == null || k === 1 ? h.lat : q.lat + (h.lat - q.lat) * k; const went = Math.abs(q.m - was); q.clock.value += went * .62; const moving = ease(went / Math.max(dt, .001) / 1.2);
      const sg = q.c.side === 'left' ? -1 : 1, size = q.c.scale || 1;
      q.A.forEach((p, i) => {
        const f = this.o.frameAt(Math.max(0, q.m + p.a)), out = (q.lat + p.b) * sg, x = f.x - f.fz * out, z = f.z + f.fx * out, road = Math.atan2(f.fx, f.fz), away = h.lat > (q.c.lat ?? 17) + 2 ? -.75 * sg : 0; p.yaw = p.yaw == null ? p.turn : p.yaw; const want = road + away; let d = want - p.yaw; d = Math.atan2(Math.sin(d), Math.cos(d)); p.yaw += d * Math.min(1, dt * 3) * moving;
        const y = this.o.heightAt(x, z) - .03 + Math.abs(Math.sin(q.clock.value * 4.4 * p.k + i * 1.7)) * .16 * moving; q.mesh.setMatrixAt(i, this._m.makeRotationY(p.yaw).scale(new THREE.Vector3(size, size, size)).setPosition(x, y, z));
      });
      q.mesh.instanceMatrix.needsUpdate = true;
      if (q.c.smooth) { const f = this.o.frameAt(Math.max(0, q.m)), out = q.lat * sg, S = q.mesh.boundingSphere ||= new THREE.Sphere(); S.center.set(f.x - f.fz * out, f.y, f.z + f.fx * out); S.radius = (q.c.spreadM || 9) + 6; }      // [bealach treatment] (the engine asks where they are before it grows them)
    }
  }
  dispose() { for (const s of this.sets) s.mesh.dispose(); for (const m of this.materials) { m.userData.depth?.dispose(); m.dispose(); } this.group.removeFromParent(); }
}
