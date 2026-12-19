// People on a city's pavements: walking both ways, in ones and twos, some standing. [tokyo marquee, 19 Dec 2026] (owner: "There is a new 'people' model being used
// in this city and again, it's not good at all" — they were pegs built into the pavement's own model, and appeared with it at 80 m)
//
//   "streetPeople": { "zones": [{ fromM, toM, side?: 'left' | 'right', per100: n, walk?: [from, to] (m from the kerb) }], "look": randomLook's options }
//
// The game's own figures, drawn as the race's crowd is at its hand-off (figures/person-light.js): one light at every distance, so nobody brightens as you come near;
// they dissolve in at the reach's edge, 110 m off, where a person is a few pixels tall. One pool, two levels of detail, kept round the camera.
import { Crowd, CLIP, clipRate, randomLook } from './figures/people.js';
import { randomSequence } from '../core/random.js';
import * as THREE from '../../../../vendor/three.js';

export class StreetPeople {
  constructor(parent, landscape, route, uTime, cfg, quality, { avenue = null, crowdAt = null, buildings = [] } = {}) {
    this.group = new THREE.Group(); this.group.name = 'Street people'; parent.add(this.group); this.L = landscape; this.A = avenue; this.end = route.turnS || route.total; this.zones = cfg.zones || []; this.crowdAt = crowdAt;
    const [cap, reach, nearM] = { low: [22, 70, 10], balanced: [64, 110, 16], high: [100, 130, 22], ultra: [130, 150, 28] }[quality] || [64, 110, 16]; this.cap = cap; this.reach = reach;
    this.near = { value: new THREE.Vector4(0, 0, 0, reach - 2) };
    this.crowd = new Crowd(this.group, { uTime, name: 'Street people', capacity: cap, nearM, farM: 45, nearCapacity: Math.ceil(cap * .5), shadows: quality !== 'low', cloth: quality !== 'low', card: { near: this.near, ease: { value: new THREE.Vector2(-2, -1) } } });
    // who they are: fixed for the whole lap, walking to and fro over 160 m of it
    const rand = randomSequence(cfg.seed ?? 77), list = this.list = [];
    for (const z of this.zones) for (const side of z.side ? [z.side === 'left' ? -1 : 1] : [-1, 1]) { const n = Math.round((z.toM - z.fromM) / 100 * z.per100);
      for (let i = 0; i < n; i++) { const s0 = z.fromM + rand() * (z.toM - z.fromM), stand = rand() < .16, dir = rand() < .5 ? 1 : -1, v = 1.05 + rand() * .5, off = (z.walk?.[0] ?? 1.7) + rand() * ((z.walk?.[1] ?? 4.4) - (z.walk?.[0] ?? 1.7)), pair = !stand && rand() < .3, phase = rand();
        for (let k = 0; k <= (pair ? 1 : 0); k++) { const look = randomLook(rand, { kids: .05, caps: .04, packs: .16, skirts: .24, jackets: .4, hoodies: .05, beanies: 0, ...cfg.look }); list.push({ s0, side, dir, v, off: off + k * .62, lag: k * .12, stand, look, phase: (phase + k * .37) % 1, clip: stand ? (rand() < .5 ? CLIP.look : CLIP.idle) : CLIP.walk, z, yaw: rand() * 6.28 }); } } }
    for (const p of list) p.rate = p.stand ? clipRate(p.clip) * (.8 + p.phase * .4) : clipRate(CLIP.walk, p.v, p.look);
    this.t = 0;
  }
  tick(dt, camera, camS = null) {
    this.t += dt; const cam = camera.position || camera; this.near.value.set(cam.x, cam.y, cam.z, this.reach - 2); this.crowd.begin(cam); let n = 0; const s1 = camS ?? this.A?.road(cam.x, cam.z)?.s; if (s1 == null) { this.crowd.end(); return; }
    const R = this.reach, near = this._near ||= []; near.length = 0;
    for (const p of this.list) {
      let d = Math.abs(p.s0 - s1); d = Math.min(d, this.end - d); if (d > R + 85) continue;
      // to and fro: 80 m out, turn, 80 m back
      let s = p.s0, dir = p.dir; if (!p.stand) { const w = (this.t * p.v + p.phase * 320) % 320; s = p.s0 + p.dir * (w < 160 ? w - 80 : 240 - w); dir = w < 160 ? p.dir : -p.dir; }
      if (s < p.z.fromM + 2 || s > p.z.toM - 2 || s < 1 || s > this.end - 1 || this.crowdAt?.(s)) continue;
      const pr = this.A?.profile(s), f = this.L.frameAt(s), lat = p.side * ((p.side < 0 ? pr?.left : pr?.right) ?? 5) + p.side * p.off, y = this.A?.topAt(s, lat) ?? this.L.heightAt(f.x - f.fz * lat, f.z + f.fx * lat), x = f.x - f.fz * lat, z = f.z + f.fx * lat, q = Math.hypot(x - cam.x, z - cam.z); if (q > R) continue;
      near.push([q, p, x, y, z, p.stand ? p.yaw : Math.atan2(f.fx * dir, f.fz * dir)]);
    }
    near.sort((a, b) => a[0] - b[0]); if (near.length > this.cap) this.near.value.w = Math.max(20, near[this.cap - 1][0] - 2);   // (more than the pool holds: they dissolve in nearer, never pop)
    for (const [, p, x, y, z, yaw] of near) { if (n++ >= this.cap) break; this.crowd.add(p.look, x, y, z, yaw, p.clip, p.phase, p.rate); }
    this.crowd.end(); this.count = Math.min(n, this.cap);
  }
  dispose() { this.crowd.dispose(); this.group.removeFromParent(); }
}
