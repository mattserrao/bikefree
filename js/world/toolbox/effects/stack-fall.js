// A sea stack that comes down as the ride goes by, as one of the Twelve Apostles did on 3 July 2005: it shivers, dust runs from its joints, its lower beds let go, the rest drops after them into a wall of white water, and a heap of rubble is all that stays. [apostles treatment, 28 Dec 2026]
//
//   scene "stackFall": [{ "asset": a kit's models "<asset>0_vrachosfall" … cut from one stack (tools/apostles/fall.py), all with the stack's own zero, the first the stump that stays; "pieces": [[x, y, z of its middle, half its size, tier 0 the lowest], …] one for each,
//     "atM": metres along the road, "right": metres right of it (− left), "fromM": it stirs when the ride passes this metre, "highM", "wideM": the whole stack's }]
//   const F = new StackFalls(parent, list, { frameAt, kits, whereAt: ({ x, z }) => metres or null, low, gain })      F.tick(dt, eye) · F.dispose()
// It happens once a ride and stands again when the ride goes back before "fromM"; who starts past it finds the rubble. One draw a piece (nine), its water and dust only while they fly (effects/swell-bursts.js).
import * as THREE from '../../../../vendor/three.js';
import { SwellBursts } from './swell-bursts.js';
import { randomSequence } from '../core/random.js';

export const LETS_GO = 2.6, LAST = 18; const G = 5.6, ss = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
/** a piece t seconds after the stack stirs: { out (m from the middle), y (m down from where it stood), turn (radians) }; p: { y its middle's height, r half its size, tier, out m/s, spin }        pure */
export function pieceAt(t, p) {
  const t0 = LETS_GO + p.tier * .30, d = Math.max(0, t - t0), bed = p.r * .10 - p.tier * .8, drop = Math.max(0, p.y - bed), T = Math.sqrt(2 * drop / G), k = Math.min(d, T), shiver = t > 0 && d <= 0 ? .10 * ss(0, LETS_GO, t) * Math.sin(t * 41 + p.tier * 2.3) : 0;      // (it falls until it lies on the rubble)
  const roll = d > T ? 1 - Math.exp(-(d - T) * 1.5) : 0; return { out: p.out * k + shiver + p.out * .30 * roll, y: -Math.min(drop, G / 2 * k * k), turn: p.spin * k + p.spin * .25 * roll };
}
/** when the tier's pieces reach the water        pure */
export const strikes = (p) => LETS_GO + p.tier * .30 + Math.sqrt(2 * Math.max(0, p.y - p.r * .1) / G);

export class StackFalls {
  constructor(parent, list, { frameAt, kits, whereAt, low = false, gain = 1 }) {
    this.group = new THREE.Group(); this.group.name = 'Stack fall'; parent.add(this.group); this.whereAt = whereAt; this.items = [];
    for (const q of list) {
      const f = frameAt(q.atM), r = q.right || 0, x = f.x - f.fz * r, z = f.z + f.fx * r, R = randomSequence(2005), H = q.highM, W = q.wideM, parts = q.pieces.map(([cx, cy, cz, half, tier], i) => {
        const g = kits?.get?.(`${q.asset}${i}_vrachosfall`), geo = g?.isBufferGeometry ? g : g?.geometry; if (!geo) return null; const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .85 }); m.color.setScalar(gain); m.userData.unfall = { value: new THREE.Matrix4() };
        const o = new THREE.Mesh(geo, m), a = Math.atan2(cz, cx); o.name = `Stack fall ${q.asset}${i}_vrachosfall`; o.position.set(x, 0, z); o.userData.bake = false; o.castShadow = o.receiveShadow = true; o.frustumCulled = false; this.group.add(o);
        return { o, m, i, c: new THREE.Vector3(cx, cy, cz), dir: [Math.cos(a), Math.sin(a)], axis: new THREE.Vector3(Math.sin(a), 0, -Math.cos(a)), p: i === 0 ? null : { y: cy, r: half, tier, out: 2.2 + 3.4 * R(), spin: (.10 + .22 * R()) * (R() < .3 ? -1 : 1) } }; }).filter(Boolean);
      if (parts.length < 2) continue; const T = 60, at = (s) => 1 - s / T, falls = parts.filter((k) => k.p).map((k) => strikes(k.p)), first = Math.min(...falls), last = Math.max(...falls), here = (m) => ({ x: x + m, z, fx: 1, fz: 0 });
      const puff = (s, h, wide, puffs, size, east = 0, south = 0) => ({ atM: east, right: south, y: 0, highM: h, wideM: wide, everyS: T, phase: at(s), puffs, sizeM: size, gust: [2.2, -1.2] });
      const sea = new SwellBursts(this.group, [puff(first - .1, H * .42, W * 1.5, 110, 8), puff(first + .4, H * .72, W * 1.7, 230, 12, W * .3), puff(first + 1.1, H * .98, W * 1.7, 260, 14), puff(last, H * .86, W * 2.4, 240, 14, -W * .3, W * .3), puff(last + .8, H * .40, W * 3.6, 170, 13)], { frameAt: here, low });
      const cloud = (s, y, h, wide, puffs, size, east = 0, south = 0) => ({ ...puff(s, h, wide, puffs, size, east, south), y: H * y }), dust = new SwellBursts(this.group, [...[.18, .42, .66, .9].map((k, i) => cloud(.4 + i * .5, k, 4, W * .4, 30, 3.6, (i % 2 ? 1 : -1) * W * .8, W * .3)),
        cloud(LETS_GO + .2, .30, H * .10, W * 1.3, 90, 9), cloud(LETS_GO + .9, .46, H * .12, W * 1.5, 120, 12), cloud(LETS_GO + 1.7, .52, H * .16, W * 1.8, 150, 15), cloud(LETS_GO + 2.6, .40, H * .22, W * 2.2, 150, 17), cloud(LETS_GO + 3.6, .24, H * .30, W * 2.6, 140, 18)], { frameAt: here, low }); dust.mesh.material.color.set('#d9bd93');
      const ringG = new THREE.RingGeometry(.80, 1, 72, 3), ring = new THREE.Mesh(ringG, new THREE.MeshStandardMaterial({ color: '#eef4f4', roughness: 1, transparent: true, opacity: 0, depthWrite: false })); ringG.rotateX(-Math.PI / 2); ring.position.set(x, 1.0, z); ring.name = 'Stack fall wave'; ring.renderOrder = 5; ring.userData.bake = false; this.group.add(ring);
      this.items.push({ q, x, z, parts, sea, dust, ring, first, wide: W, t: null });
    }
    this.tick(0);
  }
  tick(dt, eye = null) {
    const p = eye?.position || eye, s = p && this.whereAt ? this.whereAt(p) : null; if (s != null) this.s = s;
    for (const i of this.items) {
      const { q } = i, was = i.t; if (this.s == null || this.s < q.fromM) i.t = null; else if (i.t == null) i.t = this.s > q.fromM + 260 ? 999 : 0; else i.t += Math.min(.1, dt || 0);
      const t = i.t, fly = t != null && t < 40; i.sea.mesh.visible = i.dust.mesh.visible = fly; if (fly) { i.sea.t.value = t; i.dust.t.value = t; }
      const w = fly ? (t - i.first - .4) / 11 : -1; i.ring.visible = w > 0 && w < 1; if (i.ring.visible) { const R = i.wide * (1.2 + 6.5 * Math.sqrt(w)); i.ring.scale.set(R, 1, R); i.ring.material.opacity = .55 * (1 - w) ** 1.4; }
      if (t === was && t !== undefined && this.set) continue; if (t != null && was != null && was > LAST) continue;
      for (const k of i.parts) this._place(i, k, t ?? -1);
    }
    this.set = true;
  }
  _place(i, k, t) {
    if (!k.p) return; const a = pieceAt(t, k.p), { o, c } = k; o.quaternion.setFromAxisAngle(k.axis, a.turn); const m = V.copy(c).applyQuaternion(o.quaternion); o.position.set(i.x + c.x - m.x + k.dir[0] * a.out, c.y - m.y + a.y, i.z + c.z - m.z + k.dir[1] * a.out); o.updateMatrixWorld(true);
    k.m.userData.unfall.value.copy(o.matrixWorld).invert().premultiply(M.makeTranslation(i.x, 0, i.z).premultiply(this.group.matrixWorld));
  }
  dispose() { for (const i of this.items) { i.sea.dispose(); i.dust.dispose(); i.ring.geometry.dispose(); i.ring.material.dispose(); for (const k of i.parts) k.m.dispose(); } this.group.removeFromParent(); }
}
const V = new THREE.Vector3(), M = new THREE.Matrix4();
