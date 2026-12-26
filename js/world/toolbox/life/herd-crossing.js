// A herd that crosses the road ahead of the rider: it grazes on one side, sets off as he comes, is over well before he is there, and grazes on beyond. [denali treatment, 24 Dec 2026]
//
//   scene "herdCrossing": [{ "atM", "from": "left", "kind": a name in figures/animals.js ANIMALS, or a list (the first the commonest), "count": 16, "fromLat": how far out they start, 26, "toLat": how far beyond they stop, 30, "leadM": it sets off when he is this near, 260, "clearM": the last one is off the road when he is this near, 55, "fileM": how long the file is, 34, "slantM": how far up the road they drift while crossing, 14, "scale": 1, "flock": true (a great many: near by a little plainer), "climbs": true (they stand on the road at the height it has right there: a steep one) }]
//   const H = new HerdCrossing(parent, list, { frameAt, heightAt, uTime, low, land })      H.tick(dt, camera) · H.dispose()
// Its place on the way is tied to the rider's distance, never to the clock alone: however fast he rides, nobody stands in his lane. Once he is far away the herd is back on its first side.
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';
import { animalGeometry, animalMaterial } from './figures/animals.js';

/** Who walks where, metres from the road's middle (− the side they start on)        pure: [{ kind, a: start, b: end, wait: metres the herd goes before this one does, along, drift, ph }] */
export function crossingPlan(c, seed = 1) {
  const R = randomSequence(4111 + seed), n = c.count || 16, kinds = [].concat(c.kind), file = c.fileM ?? 34, from = c.fromLat ?? 26, to = c.toLat ?? 30;
  return Array.from({ length: n }, (_, i) => ({ kind: kinds[i === 0 || R() < .68 ? 0 : Math.floor(R() * kinds.length)], a: -(from + (R() - .3) * 9), b: to + (R() - .4) * 16, wait: file * (i + R() * .7) / n, along: (R() - .5) * 13 + (i % 2 ? 2.4 : -2.4), drift: (c.slantM ?? 14) * (.8 + .4 * R()), ph: R() })).map((q) => ({ ...q, wait: Math.max(0, q.wait + (q.a + from)) }));
}
/** How far the herd has gone when everyone is off the road (6 m beyond its middle)        pure */
export const clearAt = (P) => Math.max(...P.map((q) => q.wait - q.a + 6));
/** How far it must have gone with the rider d metres away        pure */
export const goneAt = (d, lead, clear, len) => Math.max(0, Math.min(1.6, (lead - d) / Math.max(1, lead - clear))) * len;

export class HerdCrossing {
  constructor(parent, list, { frameAt, heightAt, low = false, land = () => null }) {
    this.group = new THREE.Group(); this.group.name = 'Herd crossing'; parent.add(this.group); this.heightAt = heightAt; this.land = land; this.m = new THREE.Matrix4(); this.q = new THREE.Quaternion(); this.e = new THREE.Euler(0, 0, 0, 'YXZ'); this.v = new THREE.Vector3(); this.c = new THREE.Color();
    this.sets = list.map((c, i) => {
      const f = frameAt(c.atM), P = crossingPlan({ ...c, count: low ? Math.ceil((c.count || 16) * .6) : c.count || 16 }, i + 1), sg = c.from === 'right' ? -1 : 1, clock = { value: 0 }, by = new Map(); for (const p of P) (by.get(p.kind) || by.set(p.kind, []).get(p.kind)).push(p);
      const meshes = [...by].map(([kind, L]) => { const m = animalMaterial(kind, clock), still = (o) => { const was = o.onBeforeCompile, key = o.customProgramCacheKey(); o.onBeforeCompile = (s, r) => { was.call(o, s, r); s.vertexShader = s.vertexShader.replace('if (walking > .5 && uWalk > 0.) {', 'if (false) {'); }; o.customProgramCacheKey = () => `${key}-straight`; }; still(m); still(m.userData.depth);   // (they walk a line, not a circle: their places are set here)
        const g = new THREE.InstancedMesh(animalGeometry(kind), m, L.length); g.customDepthMaterial = m.userData.depth; g.instanceMatrix.setUsage(THREE.DynamicDrawUsage); g.castShadow = g.receiveShadow = true; g.name = `Herd crossing ${kind}`; g.userData.list = L; if (c.flock) g.userData.flock = true; L.forEach((p, k) => g.setColorAt(k, this.c.setRGB(p.ph, 0, 0))); g.instanceColor.setUsage(THREE.DynamicDrawUsage); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(f.x, f.y, f.z), 75); this.group.add(g); return g; });
      const road = new Map(), S = { c, f, road: (al) => { const k = Math.round(al); if (!road.has(k)) road.set(k, frameAt(c.atM + k).y); return road.get(k); }, P, sg, clock, meshes, gone: 0, len: clearAt(P), all: Math.max(...P.map((p) => p.wait + p.b - p.a)), speed: 0, last: -1 }; this.place(S); return S;
    });
  }
  /** everyone to their place for S.gone */
  place(S) {
    if (S.gone === S.last) return; S.last = S.gone; const { f, sg } = S, L = this.land(), high = (x, z) => (L?.has?.(x, z) ? L.linAt(x, z) : this.heightAt(x, z)), size = S.c.scale || 1;
    for (const g of S.meshes) { g.userData.list.forEach((p, k) => {
      const way = p.b - p.a, u = Math.max(0, Math.min(way, S.gone - p.wait)), lat = (p.a + u) * sg, al = p.along + p.drift * (u / way), x = f.x + f.fx * al - f.fz * lat, z = f.z + f.fz * al + f.fx * lat, moving = u > 0 && u < way, turn = Math.min(1, u / 3) * 1; let y = high(x, z); if (Math.abs(lat) < 5) y = Math.max(y, (S.c.climbs ? S.road(al) : f.y) + (Math.abs(lat) < 3.6 ? 0 : -.2));
      const dx = f.fx * p.drift / way - f.fz * sg, dz = f.fz * p.drift / way + f.fx * sg, go = Math.atan2(dx, dz), own = p.ph * 6.283, d = Math.atan2(Math.sin(go - own), Math.cos(go - own)), end = Math.max(0, Math.min(1, (way - u) / 3)); this.e.set(0, own + d * turn * (moving || u > 0 ? .25 + .75 * Math.max(end, u >= way ? 0 : end) : 1), 0); this.q.setFromEuler(this.e); g.setMatrixAt(k, this.m.compose(this.v.set(x, y - .02, z), this.q, new THREE.Vector3(size, size, size))); g.setColorAt(k, this.c.setRGB(p.ph, moving ? 1 : 0, 0));
    }); g.instanceMatrix.needsUpdate = true; g.instanceColor.needsUpdate = true; }
  }
  tick(dt, camera) {
    const e = camera?.position || camera; if (!e) return;
    for (const S of this.sets) {
      const { f, c } = S, dx = f.x - e.x, dz = f.z - e.z, d = Math.hypot(dx, dz), behind = dx * f.fx + dz * f.fz < 0, on = d < 900; for (const m of S.meshes) m.visible = on; if (!on) { if (S.gone) { S.gone = 0; this.place(S); } continue; }
      const lead = c.leadM ?? 260, must = behind ? S.all : goneAt(d, lead, c.clearM ?? 55, S.len), was = S.gone, next = Math.min(S.all, Math.max(S.gone + (S.gone > 0 || d < lead ? 1.1 * dt : 0), must)), v = dt > 0 ? (next - was) / dt : 0; S.speed += (Math.min(6, v) - S.speed) * Math.min(1, dt * 3);
      S.gone = next; S.clock.value += dt * (next < S.all && next > 0 ? Math.max(.6, S.speed / .62) : 1); this.place(S);
    }
  }
  dispose() { for (const S of this.sets) for (const m of S.meshes) { m.material.userData.depth?.dispose(); m.material.dispose(); m.dispose(); } this.group.removeFromParent(); }
}
