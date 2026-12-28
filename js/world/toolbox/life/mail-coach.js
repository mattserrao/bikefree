// An old mail coach and its team of five that come down a mountain road against the rider: small and quick on the bends far above him, then round the next one, past him at a trot, and away below. [tremola treatment, 26 Dec 2026]
//
//   scene "mailCoach": [{ "asset": a kit's model (its nose to −z, y 0 the road), "wheels": [[a kit's wheel (hub at 0, turning about x), z, its radius, x], …], "fromM", "toM": the rider's metres between which it is on its way, "headM": where on the road it is when he is at fromM, "pace": metres it comes down for each metre he rides, 1.4,
//     "lat": its middle, metres left of the road's middle (−) or right (+), −1.9, "scale": 1, "team": { "kind": names in figures/animals.js ANIMALS, one for each horse, "at": [[metres ahead of the coach's middle, metres across], …], "scale": 1.2 } }]
//   const C = new MailCoaches(parent, list, { frameAt, heightAt, kits })      C.tick(dt, camera) · C.dispose()
//     [hardknott, second round, 28 Dec 2026] "keys": [[rider's metre, its own metre], …] in place of headM and pace: old cars that toil up the bends ahead of him; "climbs": true: its nose looks up the road; "lat" may be [[its own metre, metres across], …]: it pulls in where it stops; "name", "gloss": 0–1 lacquer }
// Where it is follows from the rider's metre, never from the clock alone, so it always passes him at the same place and never stands in his lane; when he stops it waits. It keeps the road's own height. Off unless a scene asks. Silent.
import * as THREE from '../../../../vendor/three.js';
import { rider } from '../core/ride-spot.js';
import { animalGeometry, animalMaterial } from './figures/animals.js';

/** The metre of the road where its middle is, for a rider at s        pure */
const through = (K, s) => { if (s <= K[0][0]) return K[0][1]; for (let i = 1; i < K.length; i++) if (s < K[i][0]) return K[i - 1][1] + (K[i][1] - K[i - 1][1]) * (s - K[i - 1][0]) / (K[i][0] - K[i - 1][0]); return K.at(-1)[1]; };
export const coachAt = (c, s) => c.keys ? through(c.keys, s) : c.headM - (c.pace ?? 1.4) * (Math.max(c.fromM, Math.min(c.toM, s)) - c.fromM);
/** The rider's metre where the two meet        pure */
export const meetsAt = (c) => (c.headM + (c.pace ?? 1.4) * c.fromM) / (1 + (c.pace ?? 1.4));
const geoOf = (kits, n) => { const g = kits?.get?.(n); return g?.isBufferGeometry ? g : g?.geometry || null; };

export class MailCoaches {
  constructor(parent, list, { frameAt, kits, heightAt = null, land = () => null }) {
    this.ground = heightAt && ((x, z) => { const D = land(); return D?.has?.(x, z) ? D.linAt(x, z) : heightAt(x, z); });
    this.group = new THREE.Group(); this.group.name = 'Mail coach'; parent.add(this.group); this.frameAt = frameAt; this.mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: list.some((c) => c.gloss) ? .38 : .62, side: THREE.DoubleSide }); this.m = new THREE.Matrix4(); this.q = new THREE.Quaternion(); this.e = new THREE.Euler(0, 0, 0, 'YXZ'); this.v = new THREE.Vector3(); this.k = new THREE.Vector3(); this.c = new THREE.Color();
    this.sets = list.map((c) => {
      const g = geoOf(kits, c.asset); if (!g) return null; const mesh = (o, n) => { const b = new THREE.Mesh(o, this.mat); b.name = n; b.castShadow = b.receiveShadow = true; b.userData.bake = false; b.rotation.order = 'YXZ'; b.frustumCulled = false; this.group.add(b); return b; };
      const body = mesh(g, 'Mail coach body'), wheels = (c.wheels || []).map(([n, z, r, x]) => { const w = geoOf(kits, n); if (!w) return null; const b = new THREE.Mesh(w, this.mat); b.name = 'Mail coach wheel'; b.userData.bake = false; b.castShadow = true; b.position.set(x, r, z); b.userData.r = r; body.add(b); return b; }).filter(Boolean);
      const T = c.team || {}, at = T.at || [], kinds = [].concat(T.kind || 'ponyBay'), clock = { value: 0 }, by = new Map(); at.forEach((p, i) => { const k = kinds[i % kinds.length]; (by.get(k) || by.set(k, []).get(k)).push({ ahead: p[0], across: p[1], ph: (i * .37) % 1 }); });
      const team = [...by].map(([kind, A]) => { const m = animalMaterial(kind, clock), still = (o) => { const was = o.onBeforeCompile, key = o.customProgramCacheKey(); o.onBeforeCompile = (s, r) => { was.call(o, s, r); s.vertexShader = s.vertexShader.replace('if (walking > .5 && uWalk > 0.) {', 'if (false) {'); }; o.customProgramCacheKey = () => `${key}-straight`; }; still(m); still(m.userData.depth);
        const I = new THREE.InstancedMesh(animalGeometry(kind), m, A.length); I.customDepthMaterial = m.userData.depth; I.instanceMatrix.setUsage(THREE.DynamicDrawUsage); I.castShadow = I.receiveShadow = true; I.name = `Mail coach ${kind}`; I.userData.list = A; A.forEach((p, i) => I.setColorAt(i, this.c.setRGB(p.ph, 1, 0))); I.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 14); this.group.add(I); return I; });
      return { c, body, wheels, team, clock, last: null, roll: 0, going: 0 };
    }).filter(Boolean);
  }
  /** a place on the road, m metres along it and l to the right, at its own height */
  at(m, l) { const f = this.frameAt(Math.max(0, m)); const x = f.x - f.fz * l, z = f.z + f.fx * l, off = this.ground ? Math.max(0, Math.min(1, (Math.abs(l) - 2.4) / 1.8)) : 0; return { x, y: off ? f.y + (this.ground(x, z) - f.y) * off : f.y, z }; }      // (off the road it stands on the grass)
  place(S, s, going) {
    const { c } = S, k = c.scale ?? 1, m = coachAt(c, s), way = c.climbs ? -1 : 1, l = Array.isArray(c.lat) ? through(c.lat, m) : c.lat ?? -1.9, on = (q) => (Array.isArray(c.lat) ? through(c.lat, q) : l), a = this.at(m - 1.8 * way, on(m - 1.8 * way)), b = this.at(m + 1.8 * way, on(m + 1.8 * way)), d = Math.hypot(b.x - a.x, b.z - a.z) || 1;
    S.body.position.set((a.x + b.x) / 2, (a.y + b.y) / 2 + .02, (a.z + b.z) / 2); S.body.rotation.set(Math.atan2(a.y - b.y, d), Math.atan2(-(a.x - b.x), -(a.z - b.z)), .012 * Math.sin(m * .9) * Math.min(1, going) + (c.climbs ? Math.atan2(this.at(m, l + .7).y - this.at(m, l - .7).y, 1.4) : 0)); S.body.scale.setScalar(k); for (const w of S.wheels) w.rotation.x = -S.roll * way / (w.userData.r * k);
    const t = c.team?.scale ?? 1.2; for (const I of S.team) { I.userData.list.forEach((p, i) => { const h = this.at(m - p.ahead, l + p.across), n = this.at(m - p.ahead - 1.6, l + p.across); this.e.set(-Math.atan2(n.y - h.y, 1.6), Math.atan2(n.x - h.x, n.z - h.z), 0); this.q.setFromEuler(this.e); I.setMatrixAt(i, this.m.compose(this.v.set(h.x, h.y + Math.abs(Math.sin(S.clock.value * 5 + p.ph * 6)) * .045 * Math.min(1, going), h.z), this.q, this.k.setScalar(t))); I.setColorAt(i, this.c.setRGB(p.ph, going > .1 ? 1 : 0, 0)); }); I.boundingSphere.center.copy(S.body.position); I.instanceMatrix.needsUpdate = true; I.instanceColor.needsUpdate = true; }
  }
  tick(dt, camera) {
    if (!camera) return; const s = rider.ride ?? 0;
    for (const S of this.sets) {
      const { c } = S, on = s > c.fromM - 700 && s < c.toM + (c.keys ? 900 : 250); S.body.visible = on; for (const I of S.team) I.visible = on; if (!on) { S.last = null; continue; }
      const went = S.last == null ? 0 : coachAt(c, S.last) - coachAt(c, s), v = dt > 0 ? Math.abs(went) / dt : 0; S.going += (Math.min(9, v) - S.going) * Math.min(1, dt * 3); if (Math.abs(went) < 60) S.roll += went; S.clock.value += dt * (S.going > .1 ? Math.max(.7, S.going / 1.7) : .25); S.last = s; this.place(S, s, S.going);
    }
  }
  dispose() { for (const S of this.sets) for (const m of S.team) { m.material.userData.depth?.dispose(); m.material.dispose(); m.dispose(); } this.mat.dispose(); this.group.removeFromParent(); }
}
