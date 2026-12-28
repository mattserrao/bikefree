// A cohort on the march beside the road: ranks in step, shields on the left arm, javelins over the shoulder, a standard bearer and a centurion with a red crest at their head. [hardknott, second round, 28 Dec 2026]
//
//   scene "marchingColumn": [{ "path": [[metre of the ride, metres right of the road (− left)], …] the way they march, "count": 48, "abreast": 3, "gapM": 1.5 from rank to rank, "wideM": .95 from file to file, "atM": how many metres of the way the head has done when the rider comes within "fromM" of it, 12; "fromM": 420, "mps": 1.5,
//     "gear", "crest", "standard": models of the scene's kits worn over the figure (y 0 its feet, facing +z), "tunic": "#a8321f", "farM": 700 }]
//   const C = new MarchingColumns(parent, list, { frameAt, heightAt, kits, uTime, quality, land })      C.tick(dt, camera) · C.dispose()
// The game's own figures walk inside the gear; one pool of them, one draw for the gear. They start when the rider comes near, march at their own pace, and stand at the end of their way. Far from him they stand at its beginning again. Off unless a scene asks. Silent.
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';
import { rider } from '../core/ride-spot.js';
import { Crowd, CLIP, clipRate, FIT, randomLook } from './figures/people.js';
import { along } from './camel-train.js';

const geoOf = (kits, n) => { const g = kits?.get?.(n); return g?.isBufferGeometry ? g : g?.geometry || null; };
/** where man i of a column marches: his rank behind the head and his file        pure: { back, across } */
export const manAt = (i, abreast, gapM, wideM) => ({ back: Math.floor(i / abreast) * gapM, across: ((i % abreast) - (abreast - 1) / 2) * wideM });

export class MarchingColumns {
  constructor(parent, list, { frameAt, heightAt, kits, uTime, quality = 'balanced', land = () => null }) {
    const low = quality === 'low'; this.group = new THREE.Group(); this.group.name = 'Marching column'; parent.add(this.group); this.heightAt = heightAt; this.land = land; this.mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .55, metalness: .1, side: THREE.DoubleSide });
    this.o = { m: new THREE.Matrix4(), q: new THREE.Quaternion(), e: new THREE.Euler(0, 0, 0, 'YXZ'), v: new THREE.Vector3(), s: new THREE.Vector3(1, 1, 1) }; let cap = 0;
    this.sets = list.map((c, k) => {
      const L = c.path.map(([s, r]) => { const f = frameAt(s); return { x: f.x - f.fz * r, z: f.z + f.fx * r }; }); let u = 0; L.forEach((q, i) => { if (i) u += Math.hypot(q.x - L[i - 1].x, q.z - L[i - 1].z); q.u = u; });
      const n = Math.round((c.count ?? 48) * (low ? .6 : 1)), R = randomSequence(1201 + k * 17), men = Array.from({ length: n }, (_, i) => { const look = randomLook(R, { sporty: true, kids: 0, caps: 0, packs: 0, longHair: 0, shirts: [c.tunic || '#a8321f'], shorts: [c.tunic || '#a8321f'], skin: ['#d9a683', '#c48d66', '#b57a55', '#dfb08e'], hairs: [0, 0, 0, 1] }); look.h = .97 + .04 * R(); look.g = .95 + .1 * R(); look.bits |= FIT.SKIRT; return { look, ...manAt(i, c.abreast ?? 3, c.gapM ?? 1.5, c.wideM ?? .95), off: (R() - .5) * .10 }; });
      const over = (name, count) => { const g = name && geoOf(kits, name); if (!g) return null; const I = new THREE.InstancedMesh(g, this.mat, count); I.name = 'Marching gear'; I.instanceMatrix.setUsage(THREE.DynamicDrawUsage); I.castShadow = I.receiveShadow = true; I.frustumCulled = false; I.userData.bake = false; this.group.add(I); return I; };
      cap += n + 2; return { c, L, len: u, men, gear: over(c.gear, n + 2), crest: over(c.crest, 1), standard: over(c.standard, 1), lead: [0, 1].map((i) => ({ look: { ...men[i].look }, back: -2.6 - i * 1.5, across: i ? -.5 : .5 })), u: null, go: 0, step: 0 };
    });
    this.crowd = new Crowd(this.group, { uTime, name: 'Marching men', capacity: cap, nearM: low ? 10 : 30, farM: low ? 40 : 110, nearCapacity: Math.ceil(cap * .8), shadows: !low });
  }
  _y(x, z) { const L = this.land(); return L?.has?.(x, z) ? L.linAt(x, z) : this.heightAt(x, z); }
  tick(dt, camera) {
    const cam = camera?.position; if (!cam) return; const s = rider.ride ?? 0, o = this.o; let any = false; const A = [];
    for (const S of this.sets) {
      const { c } = S, near = c.path[0][0], d = Math.hypot(S.L[0].x - cam.x, S.L[0].z - cam.z), on = d < (c.farM ?? 700) + S.len; for (const g of [S.gear, S.crest, S.standard]) if (g) g.visible = on; if (!on) { S.u = null; continue; } any = true;
      if (S.u == null) S.u = c.atM ?? 12; const go = d < (c.fromM ?? 420) || s > near ? 1 : 0, end = S.u >= S.len - .5; S.go += ((go && !end ? 1 : 0) - S.go) * Math.min(1, dt * 2); const v = (c.mps ?? 1.5) * S.go; S.u = Math.min(S.len, S.u + v * Math.min(dt, .2)); S.step += v * dt;
      let n = 0; for (const p of [...S.lead, ...S.men]) {
        const u = S.u - 6 - p.back + (p.off || 0), q = along(S.L, u), x = q.x - q.dz * p.across, z = q.z + q.dx * p.across, y = this._y(x, z) + .02, yaw = Math.atan2(q.dx, q.dz), bob = .022 * Math.abs(Math.sin(S.step * 4.1)) * S.go; A.push([Math.hypot(x - cam.x, z - cam.z), p, x, y, z, yaw, S.go, S.step]);
        if (S.gear) { o.e.set(0, yaw, .025 * Math.sin(S.step * 4.1) * S.go); o.q.setFromEuler(o.e); const h = p.look.h || 1; o.m.compose(o.v.set(x, y + bob, z), o.q, o.s.setScalar(h)); S.gear.setMatrixAt(n, o.m); if (n === 0) S.crest?.setMatrixAt(0, o.m); if (n === 1) S.standard?.setMatrixAt(0, o.m); } n++;
      }
      for (const g of [S.gear, S.crest, S.standard]) if (g) g.instanceMatrix.needsUpdate = true;
    }
    if (!any) { if (this.on) { this.crowd.begin(cam); this.crowd.end(); this.on = false; } return; } this.on = true; A.sort((a, b) => a[0] - b[0]); this.crowd.begin(cam);
    for (const [, p, x, y, z, yaw, go, step] of A) this.crowd.add(p.look, x, y, z, yaw, go > .3 ? CLIP.walk : CLIP.idle, go > .3 ? (step / 1.16) % 1 : .2, go > .3 ? 0 : clipRate(CLIP.idle)); this.crowd.end();
  }
  dispose() { this.crowd.dispose(); for (const S of this.sets) for (const g of [S.gear, S.crest, S.standard]) g?.dispose(); this.mat.dispose(); this.group.removeFromParent(); }
}
