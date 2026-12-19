// The people at a route's placed models: keepers and customers of stalls, friends round a fire, passengers in a carriage. [people v2, 19 Dec 2026]
// (owner: "People built into scenery", on every map) They were pegs of cylinders in the models themselves; tools/people/lift_people.py took those out and left their places
// (geometry.userData.people). Here the game's own figures stand there, dressed for the place and the weather, and dissolve in at the reach's edge.
//
//   const spots = sceneSpots(kits, list, yOf)      [{ x, y, z, yaw, seat }]   list: the placed models ({ asset, x, z, rot, scale })
//   new ScenePeople(parent, spots, uTime, quality) · .tick(camera) · .dispose()
import * as THREE from '../../../../vendor/three.js';
import { Crowd, CLIP, FIT, clipRate, randomLook } from './figures/people.js';
import { randomSequence } from '../core/random.js';

export function sceneSpots(kits, list, yOf) {
  const out = [];
  for (const q of list) {
    const P = kits.get?.(q.asset)?.userData.people; if (!P) continue; const a = (q.rot || 0) * Math.PI / 180, c = Math.cos(a), s = Math.sin(a), k = q.scale || 1, y = yOf(q);
    for (const [x, h, z, deg, kind] of P) out.push({ x: q.x + (x * c + z * s) * k, y: y + h * k, z: q.z + (-x * s + z * c) * k, yaw: a + deg * Math.PI / 180, seat: kind === 'c' });
  }
  return out;
}
const STAND = ['idle', 'look', 'chat', 'idle', 'phone', 'look', 'photo', 'wave'];
export class ScenePeople {
  constructor(parent, spots, uTime, quality) {
    const [cap, reach] = { low: [16, 70], balanced: [48, 120], high: [80, 140], ultra: [80, 160] }[quality] || [48, 120], R = randomSequence(1907); this.cap = cap; this.reach = reach; this.near = { value: new THREE.Vector4(0, 0, 0, reach - 2) };
    this.group = new THREE.Group(); this.group.name = 'People at the scenery'; parent.add(this.group);
    this.list = spots.map((p) => { const look = randomLook(R, { kids: p.seat ? 0 : .08, packs: .12 }), clip = CLIP[p.seat ? 'sit' : STAND[Math.floor(R() * STAND.length)]] ?? CLIP.idle; if (clip === CLIP.phone || clip === CLIP.photo) look.bits |= FIT.PROP; return { ...p, look, clip, phase: R(), rate: clipRate(clip) * (.85 + R() * .3), yaw: p.yaw + (R() - .5) * .4 }; });
    this.crowd = new Crowd(this.group, { uTime, name: 'Scenery people', capacity: Math.min(cap, this.list.length), nearM: 18, farM: 45, nearCapacity: Math.min(16, this.list.length), shadows: quality !== 'low', card: { near: this.near, ease: { value: new THREE.Vector2(-2, -1) } } });
  }
  tick(camera) {
    const cam = camera.position || camera, near = this._n ||= []; near.length = 0; for (const p of this.list) { const d = Math.hypot(p.x - cam.x, p.y - cam.y, p.z - cam.z); if (d < this.reach) near.push([d, p]); }
    if (!near.length && this.group.visible === false) return; this.group.visible = near.length > 0; near.sort((a, b) => a[0] - b[0]);
    this.near.value.set(cam.x, cam.y, cam.z, near.length > this.cap ? Math.max(12, near[this.cap - 1][0] - 2) : this.reach - 2);
    this.crowd.begin(cam); for (const [, p] of near) this.crowd.add(p.look, p.x, p.y, p.z, p.yaw, p.clip, p.phase, p.rate); this.crowd.end();
  }
  dispose() { this.crowd.dispose(); this.group.removeFromParent(); }
}
