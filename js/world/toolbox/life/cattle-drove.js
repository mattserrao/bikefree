// Cattle driven down a mountain road against the rider: seen from below as a slow file on the bends above him, then met head-on; they draw in to one side as he comes, pass him one behind the other, and spread over the road again behind him. [bealach treatment, 26 Dec 2026]
//
//   scene "cattleDrove": [{ "fromM", "toM": the rider's metres between which they are on their way, "headM": where on the road the first one stands when he is at fromM, "gapM": from one to the next, 6.5, "pace": metres they come down for each metre he rides, .12, "side": the side they draw in to, "left", "lat": how far from the road's middle there, 4,
//     "kind": a name in figures/animals.js ANIMALS, or a list (the first the commonest), "count": 34, "roomM": they are at the side when he is this near, 75, "scale": 1, "dogs": how many collies go with them, 2 }]
//     [crownrange treatment] a mob of sheep: "abreast": so many walk side by side, 1; "wideM": how far across the road the mob spreads, 5.2; "closeM": from one to the next across, once they have drawn in, .85; "with": [{ "kind", "back": metres behind the head, "lat": how far from the road's middle }] riders and others who go beside it }]
//   const D = new CattleDrove(parent, list, { frameAt, heightAt, low, land })      D.tick(dt, camera) · D.dispose()
// Where each one is follows from the rider's metre, never from the clock alone: at any speed nobody stands in his lane, and when he stops they stop too.
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';
import { rider } from '../core/ride-spot.js';
import { animalGeometry, animalMaterial } from './figures/animals.js';

const ez = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
/** Who goes in the drove, first to last        pure: [{ kind, back: metres behind its head, lane: where across the open road, off: its own place in the file, ph, dog }] */
export function droveOf(c, seed = 1) {
  const R = randomSequence(5021 + seed), kinds = [].concat(c.kind), gap = c.gapM ?? 6.5, n = c.count ?? 34, k = c.abreast ?? 1, wide = c.wideM ?? 5.2, near = c.closeM ?? .85, L = Array.from({ length: n }, (_, i) => ({ kind: i === 0 || R() < .5 ? kinds[0] : kinds[Math.floor(R() * kinds.length)], back: (Math.floor(i / k) + (R() - .5) * (k > 1 ? .9 : .45)) * gap, lane: k > 1 ? ((i % k + .5) / k - .5) * wide + (R() - .5) * .5 : (i % 2 ? 1 : -1) * (.5 + R() * 1.1), off: (k > 1 ? (i % k) * near : 0) + (R() - .5) * .35, ph: R() }));
  for (const w of c.with || []) L.push({ kind: w.kind, back: w.back, lane: 0, at: w.lat, off: 0, ph: R() });
  for (let i = 0; i < (c.dogs ?? 2); i++) L.push({ kind: 'collie', dog: true, back: gap * (n / k) * (i + .8) / (c.dogs ?? 2), lane: (i % 2 ? 1 : -1) * 2.1, off: .5, ph: R() }); return L;
}
/** The metre of the road and the place across it (+ right) of one of them, for a rider at s        pure */
export function droveAt(c, q, s) {
  const m = c.headM + q.back - (c.pace ?? .12) * (Math.max(c.fromM, Math.min(c.toM, s)) - c.fromM), sd = c.side === 'right' ? 1 : -1, room = c.roomM ?? 75, d = m - s, aside = d > 0 ? ez(room * 2, room, d) : ez(-60, -30, d); return { m, lat: q.at != null ? sd * q.at : q.lane * (1 - aside) + sd * ((c.lat ?? 4) + q.off) * aside, aside };
}

export class CattleDrove {
  constructor(parent, list, { frameAt, heightAt, low = false, land = () => null }) {
    this.group = new THREE.Group(); this.group.name = 'Cattle drove'; parent.add(this.group); Object.assign(this, { frameAt, heightAt, land, m: new THREE.Matrix4(), q: new THREE.Quaternion(), e: new THREE.Euler(0, 0, 0, 'YXZ'), v: new THREE.Vector3(), k: new THREE.Vector3(), c: new THREE.Color() });
    this.sets = list.map((c, i) => {
      const L = droveOf(low ? { ...c, count: Math.ceil((c.count ?? 34) * .6), gapM: (c.gapM ?? 6.5) / .6 } : c, i + 1), clock = { value: 0 }, by = new Map(), no = {}; for (const p of L) { const k = no[p.kind] = (no[p.kind] || 0) + 1, key = `${p.kind} ${Math.floor((k - 1) / ((c.abreast ?? 1) > 1 ? 11 : 6))}`; (by.get(key) || by.set(key, []).get(key)).push(p); }      // (six to a mesh: only those close by wear their finest coat)
      const meshes = [...by.values()].map((A) => { const kind = A[0].kind, m = animalMaterial(kind, clock), still = (o) => { const was = o.onBeforeCompile, key = o.customProgramCacheKey(); o.onBeforeCompile = (s, r) => { was.call(o, s, r); s.vertexShader = s.vertexShader.replace('if (walking > .5 && uWalk > 0.) {', 'if (false) {'); }; o.customProgramCacheKey = () => `${key}-straight`; }; still(m); still(m.userData.depth);      // (they walk a line, not a circle: their places are set here)
        const g = new THREE.InstancedMesh(animalGeometry(kind), m, A.length); g.customDepthMaterial = m.userData.depth; g.instanceMatrix.setUsage(THREE.DynamicDrawUsage); g.castShadow = g.receiveShadow = true; g.name = `Cattle drove ${kind}`; g.userData.list = A; if ((c.abreast ?? 1) > 1) g.userData.flock = true; A.forEach((p, k) => g.setColorAt(k, this.c.setRGB(p.ph, 0, 0))); g.instanceColor.setUsage(THREE.DynamicDrawUsage); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 60); g.visible = false; this.group.add(g); return g; });
      const f = frameAt(c.headM); return { c, clock, meshes, len: Math.max(...L.map((p) => p.back)), x: f.x, z: f.z, last: null, going: 0 };
    });
  }
  place(S, s, going) {
    const L = this.land(), size = S.c.scale ?? 1; for (const g of S.meshes) { let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9, y0 = 0; g.userData.list.forEach((p, i) => {
      const { m, lat, aside } = droveAt(S.c, p, s), f = this.frameAt(Math.max(0, m)), b = this.frameAt(Math.max(0, m - 2.2)), x = f.x - f.fz * lat, z = f.z + f.fx * lat, bx = b.x - b.fz * lat, bz = b.z + b.fx * lat, land = L?.has?.(x, z) ? L.linAt(x, z) : this.heightAt(x, z), y = Math.abs(lat) < 5.4 ? Math.max(f.y - ez(2, 3.4, Math.abs(lat)) * .14, Math.min(land, f.y + .1)) : land, k = size * (p.dog ? .82 : 1);
      this.e.set(-Math.atan2(b.y - f.y, 2.2), Math.atan2(bx - x, bz - z) + Math.sin(p.ph * 40 + m * .3) * .07 * (1 - aside), 0); this.q.setFromEuler(this.e); g.setMatrixAt(i, this.m.compose(this.v.set(x, y - .01, z), this.q, this.k.set(k, k, k))); g.setColorAt(i, this.c.setRGB(p.ph, going > .1 ? 1 : 0, 0)); x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, z); z1 = Math.max(z1, z); y0 = y; });
      g.boundingSphere.center.set((x0 + x1) / 2, y0, (z0 + z1) / 2); g.boundingSphere.radius = Math.hypot(x1 - x0, z1 - z0) / 2 + 8; g.instanceMatrix.needsUpdate = true; g.instanceColor.needsUpdate = true; }
  }
  tick(dt, camera) {
    const e = camera?.position || camera; if (!e) return; const s = rider.ride ?? 0;
    for (const S of this.sets) {
      const { c } = S, on = s > c.fromM - 900 && s < c.toM + 500 && Math.hypot(S.x - e.x, S.z - e.z) < 2600; for (const g of S.meshes) g.visible = on; if (!on) { S.last = null; continue; }
      const went = S.last == null ? 0 : Math.abs(Math.max(c.fromM, Math.min(c.toM, s)) - Math.max(c.fromM, Math.min(c.toM, S.last))) * (c.pace ?? .12), v = dt > 0 ? went / dt : 0; S.going += (Math.min(1.5, v) - S.going) * Math.min(1, dt * 3); S.clock.value += dt * (S.going > .1 ? Math.max(.55, S.going / .62) : 1); S.last = s; this.place(S, s, S.going);
    }
  }
  dispose() { for (const S of this.sets) for (const m of S.meshes) { m.material.userData.depth?.dispose(); m.material.dispose(); m.dispose(); } this.group.removeFromParent(); }
}
