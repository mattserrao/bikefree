// Something thrown to the rider from the roadside, which he catches: a vendor's orange. [philadelphia, 30 Dec 2026]
//
//   scene "catches": [{ "atM": the metre at which it leaves the thrower's hand, "lat", "leadM", "upM": his hand: m right of the road's middle (− left), m ahead of the rider then, m above the road, "color": "#ee7f1a", "sizeM": .045, "seconds": 1.05, "look": randomLook's options }]
//   const C = new Catches(parent, list, { frameAt: (m) → { x, y, z, fx, fz, rx, rz }, uTime, at: () → the ride's metre, hand: (v) → the rider's left hand in the world, take: () → he reaches for it })      C.tick(dt, camera) · C.people · C.dispose()
//   flight(k, from, to, up)      where it is at share k of its flight        pure
// It is set off by the ride's metre and always comes to where the rider's hand is then, whatever his pace, in a race too, and if he stops while it is in the air. Two draws, only near it. Silent.
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';
import { Crowd, CLIP, randomLook } from '../life/figures/people.js';
export const flight = (k, a, b, up = 1.1) => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k + 4 * up * k * (1 - k), a[2] + (b[2] - a[2]) * k];
export class Catches {
  constructor(parent, list, { frameAt, uTime, at, hand, take }) {
    Object.assign(this, { frameAt, at, hand, take }); this.group = new THREE.Group(); this.group.name = 'Thrown to the rider'; parent.add(this.group); this.people = new THREE.Group(); this.group.add(this.people); this.crowd = new Crowd(this.people, { uTime, name: 'Throwers', capacity: 2, nearM: 30, shadows: false });
    this.g = new THREE.IcosahedronGeometry(1, 2); this.v = new THREE.Vector3(); this.was = null;
    this.items = list.map((c, i) => { const m = new THREE.Mesh(this.g, new THREE.MeshStandardMaterial({ color: c.color || '#ee7f1a', roughness: .55, emissive: c.color || '#ee7f1a', emissiveIntensity: .42 })); m.scale.setScalar(c.sizeM ?? .045); m.name = 'Thrown'; m.visible = false; m.castShadow = false; this.group.add(m); return { c, m, t: null, held: 0, look: randomLook(randomSequence(441 + i * 7), { kids: 0, caps: 1, packs: 0, jackets: 1, skirts: 0, ...c.look }) }; });
  }
  tick(dt, camera) {
    const s = this.at?.(), cam = camera?.position || camera; if (s == null || !cam) return; const was = this.was ?? s; this.was = s; this.crowd.begin(cam);
    for (const q of this.items) {
      const c = q.c, hm = c.atM + (c.leadM ?? 9); if (s < c.atM - 140 || s > c.atM + 60) { q.m.visible = false; q.t = null; q.held = 0; continue; }
      const f = this.frameAt(hm), lat = c.lat ?? -3.2, up = c.upM ?? 1.45, x = f.x + f.rx * lat, z = f.z + f.rz * lat; q.hand ||= [f.x + f.rx * (lat - Math.sign(lat) * .35), f.y + up, f.z + f.rz * (lat - Math.sign(lat) * .35)];
      const yaw = Math.atan2(-f.rx * Math.sign(lat) - f.fx * .8, -f.rz * Math.sign(lat) - f.fz * .8), T = c.seconds ?? 1.05; if (q.t == null && was < c.atM && s >= c.atM && s - was < 40) q.t = 0;
      this.crowd.add(q.look, x, f.y + (c.kerbM ?? .15), z, yaw, q.t == null || q.t > 2.2 ? CLIP.chat : CLIP.wave, .3, null);
      if (q.t == null) { q.m.visible = s < c.atM; if (q.m.visible) q.m.position.set(...q.hand); continue; }      // (in his hand until then)
      q.t += dt; const k = Math.min(1, q.t / T); if (!this.hand(this.v)) { q.m.visible = false; continue; } if (!q.took && q.t > T - .5) { q.took = true; this.take?.(); } if (k < 1) q.m.position.set(...flight(k, q.hand, [this.v.x, this.v.y, this.v.z], .75)); else q.m.position.copy(this.v); q.m.rotation.x = q.t * 7; q.m.visible = q.t < T + 1.5; if (!q.m.visible) q.took = false;
    }
    this.crowd.end();
  }
  dispose() { this.crowd.dispose(); for (const q of this.items) q.m.material.dispose(); this.g.dispose(); this.group.removeFromParent(); }
}
