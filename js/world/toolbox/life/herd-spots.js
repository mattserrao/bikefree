// Animals at places of their own beside the road, a small group of one kind each: wild boar under the beeches, chamois on the scree, a shepherd's flock and his dog. [ventoux treatment, 23 Dec 2026]
//
//   scene "herdSpots": [{ "atM", "side", "lat": m from the road's middle, "kind": a name in figures/animals.js ANIMALS, or a list (the first the commonest), "count": 6, "spreadM": 8, "walk": the share that moves about, .2, "faceDeg": the way they look (compass; else every way), "scale": 1 (a little over life reads better from the bike) }]
//   const H = new HerdSpots(parent, list, { frameAt, heightAt, uTime, low })      H.tick(dt, camera) · H.dispose()
// Set down once, on the ground, never nearer than 6 m to the road's middle; drawn within 420 m only, one draw a kind. The regions' own herds (regional-herds.js) are chance; these are where the scene says.
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';
import { Herds } from './figures/animals.js';

/** Where they stand        pure: [{ kind, x, z, yaw, walk }] */
export function spotPlaces(c, f, seed = 1) {
  const R = randomSequence(977 + seed), out = [], kinds = [].concat(c.kind), sg = c.side === 'left' ? -1 : 1, n = c.count || 6, r = c.spreadM || 8, face = c.faceDeg == null ? null : Math.PI - c.faceDeg * Math.PI / 180;
  for (let q = 0; out.length < n && q < n * 30; q++) { const a = R() * 6.283, d = Math.sqrt(R()) * r, along = Math.cos(a) * d, out_ = (c.lat || 14) + Math.sin(a) * d * .7; if (out_ < 6) continue; const x = f.x + f.fx * along - f.fz * out_ * sg, z = f.z + f.fz * along + f.fx * out_ * sg; if (out.some((o) => Math.hypot(o.x - x, o.z - z) < 1.15)) continue; out.push({ kind: kinds[R() < .68 ? 0 : Math.floor(R() * kinds.length)], x, z, yaw: face == null ? R() * 6.283 : face + (R() - .5) * 1.1, walk: R() < (c.walk ?? .2) }); }
  return out;
}
/** The first n of them that stand on fairly level ground (on a steep bank or a sharp crest hooves and shadow part from the ground); one on a slope stays where it is. */
export function onLevel(P, heightAt, n) {
  const A = P.map((p, i) => { const y = heightAt(p.x, p.z), h = [[1.6, 0], [-1.6, 0], [0, 1.6], [0, -1.6]].map(([a, b]) => heightAt(p.x + a, p.z + b)), slope = Math.hypot(h[0] - h[1], h[2] - h[3]) / 3.2, crest = Math.abs((h[0] + h[1] + h[2] + h[3]) / 4 - y); return { ...p, i, bad: slope + crest * 3, walk: p.walk && slope < .12 }; });
  const ok = A.filter((p) => p.bad < .38); return (ok.length >= n ? ok : A.sort((a, b) => a.bad - b.bad)).slice(0, n);
}
export class HerdSpots {
  constructor(parent, list, { frameAt, heightAt, uTime, low = false }) {
    this.group = new THREE.Group(); this.group.name = 'Animals at their places'; parent.add(this.group); this.materials = new Map(); this.n = 0;
    this.sets = list.map((c, i) => { const f = frameAt(c.atM), H = new Herds(), P = onLevel(spotPlaces({ ...c, count: (c.count || 6) * 5 }, f, i), heightAt, low ? Math.ceil((c.count || 6) * .6) : c.count || 6); for (const p of P) H.add(p.kind, p.x, heightAt(p.x, p.z) - .03, p.z, p.yaw, { walk: p.walk, radius: 1.6 }); const meshes = H.meshes(this.materials, uTime, 'Herd'); if (c.flock) for (const m of meshes) m.userData.flock = true; for (const m of meshes) { if (c.scale) { const q = new THREE.Matrix4(), k = new THREE.Matrix4().makeScale(c.scale, c.scale, c.scale); for (let j = 0; j < m.count; j++) { m.getMatrixAt(j, q); m.setMatrixAt(j, q.multiply(k)); } } m.visible = false; this.group.add(m); } return { x: P[0]?.x ?? f.x, z: P[0]?.z ?? f.z, meshes }; });
  }
  tick(dt, camera) { if (this.n++ % 12) return; const c = camera?.position || camera; if (!c) return; for (const s of this.sets) { const on = Math.hypot(s.x - c.x, s.z - c.z) < 420; if (s.meshes[0]?.visible !== on) for (const m of s.meshes) m.visible = on; } }
  dispose() { for (const s of this.sets) for (const m of s.meshes) m.dispose(); for (const m of this.materials.values()) { m.userData.depth?.dispose(); m.dispose(); } this.group.removeFromParent(); }
}
