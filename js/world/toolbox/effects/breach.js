// A whale that throws itself out of the sea beside the road as you come by: up at a slant, a turn onto its side, down in a wall of white water; then its breath, and again. [chapmans treatment, 24 Dec 2026]
//
//   scene "breach": [{ "asset": a kit's model lying level, its head to −z, its middle at 0, 0, 0, "atM": metres along the road, "right": metres right of it (− left), "headDeg": compass way it leaps, "scale", "highM": how high its middle rises over the water, 7,
//     "fromM", "toM": the clock starts when the ride passes fromM (its first leap "firstS" seconds later, 1.5), and there is nothing outside them, "airS": seconds from water to water, 2.7, "restM": between two leaps it lies at the surface, its back this high out of it (left out: it stays under), "everyS": from one leap to the next, 11, "splashM": how high the water goes, 13, "form": "shatter": torn water, not soft puffs [atlantic, second round] }]
//   const B = new Breach(parent, list, { frameAt, kits, whereAt: ({ x, z }) => metres or null, low })      B.tick(dt, eye) · B.dispose()
// Two draws for each, only between fromM and toM. The white water is effects/swell-bursts.js on the whale's own clock.
import * as THREE from '../../../../vendor/three.js';
import { SwellBursts } from './swell-bursts.js';

const UP = 2.7, ease = (k) => k * k * (3 - 2 * k);
/** the whale t seconds after its leap begins: { y, go (m forward), pitch, roll, show }        pure */
export function leapAt(t, high = 7, up = UP) { const u = Math.max(0, Math.min(1, t / up)), s = Math.sin(Math.PI * Math.min(1, u * 1.02)); return { show: t >= 0 && t <= up, y: -6.5 + (high + 6.5) * s, go: -5 + 12 * u, pitch: 1.02 - 1.62 * ease(u), roll: 1.5 * ease(Math.max(0, (u - .3) / .7)) }; }
/** the same whale resting: it rises after its fall, rolls with the swell, and dives before the next leap; clearM: its back over the water        pure */
export function restAt(t, T, up, clearM, size = 1) { const a = (t - up) / (T - up), k = ease(Math.max(0, Math.min(1, (a - .12) / .2))) * (1 - ease(Math.max(0, (a - .86) / .14))); return { show: a > .08, y: clearM - 2.1 * size - 4 * (1 - k) + .35 * Math.sin(t * 1.1) * k, go: 7 + 9 * a, pitch: -.10 + .06 * Math.sin(t * .9) - .55 * (1 - k) * (a > .5 ? 1 : 0), roll: .10 * Math.sin(t * .7) }; }
/** its bursts on one clock of T seconds: out of the water, down on its side (two), its breath        pure */
export const burstsOf = (q) => { const T = q.everyS || 11, H = q.splashM || 13, UP = q.airS || 2.7, at = (s) => 1 - s / T; return [[.35, H * .42, 7, 34, 2.6], [UP - .55, H, 15, 120, 4.2], [UP - .3, H * .55, 24, 90, 4.8], [UP + 4.4, 5.5, 1.6, 22, 1.8]].map(([s, highM, wideM, puffs, sizeM]) => ({ atM: q.atM, right: q.right, y: 0, everyS: T, phase: at(s), highM, wideM, puffs, sizeM, gust: [1.2, -.6], ...(q.form ? { form: q.form } : {}) })); };

export class Breach {
  constructor(parent, list, { frameAt, kits, whereAt, low = false }) {
    this.group = new THREE.Group(); this.group.name = 'Breach'; parent.add(this.group); this.whereAt = whereAt; this.items = []; this.mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .38 });
    for (const q of list) {
      const g = kits?.get?.(q.asset), geo = g?.isBufferGeometry ? g : g?.geometry; if (!geo) continue; const f = frameAt(q.atM), r = q.right || 0, a = (q.headDeg || 0) * Math.PI / 180, o = new THREE.Mesh(geo, this.mat);
      o.name = `Breach ${q.asset}`; o.rotation.order = 'YXZ'; o.scale.setScalar(q.scale || 1); o.castShadow = false; o.userData.bake = false; const water = new SwellBursts(this.group, burstsOf(q), { frameAt, low }); if (q.glow) { water.mesh.material.color.set(q.glow[0]); water.mesh.material.emissive.set(q.glow[0]); water.mesh.material.emissiveIntensity = q.glow[1]; }      /* ([apostles treatment] lit through by a low sun behind it) */ this.group.add(o); this.items.push({ q, o, water, x: f.x - f.fz * r, z: f.z + f.fx * r, dx: Math.sin(a), dz: -Math.cos(a), yaw: -a, t: null });
    }
    this.tick(0);
  }
  tick(dt, eye = null) {
    const p = eye?.position || eye, s = p && this.whereAt ? this.whereAt(p) : null; if (s != null) this.s = s;
    for (const i of this.items) {
      const { q, o, water, x, z, dx, dz, yaw } = i, T = q.everyS || 11, on = this.s != null && this.s >= q.fromM && this.s <= q.toM; if (!on) { i.t = null; o.visible = water.mesh.visible = false; continue; }
      i.t = i.t == null ? T - (q.firstS ?? 1.5) : (i.t + Math.min(.1, dt || 0)) % (T * 1000); water.mesh.visible = true; water.t.value = i.t; const l = q.restM != null && i.t % T > (q.airS || UP) ? restAt(i.t % T, T, q.airS || UP, q.restM, q.scale || 1) : leapAt(i.t % T, q.highM, q.airS || UP); o.visible = l.show; if (!l.show) continue; o.position.set(x + dx * l.go, l.y, z + dz * l.go); o.rotation.set(l.pitch, yaw, l.roll);
    }
  }
  dispose() { this.group.removeFromParent(); this.mat.dispose(); for (const i of this.items) i.water.dispose(); }
}
