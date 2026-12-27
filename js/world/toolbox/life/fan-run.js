// Fans who run beside a rider on a climb: they wait at the road's edge, lean in, start off as he comes, run along with him shouting, and step back out of his way before his wheel is there. [alpedhuez treatment, 26 Dec 2026]
//
//   scene "fanRun": [{ "fromM", "toM": the stretch they run, "count": 8, "tops": what they wear (colours), "lat": m from the road's middle while they run, 2.7 }]
//   const F = new FanRun(parent, list, { frameAt, index, dist, uTime, quality })      F.tick(dt, camera) · F.dispose()
// Where each of them is follows from where the rider is alone, so they keep his pace and stand when he stands. Nobody comes nearer to the road's middle than 1.9 m: a bunch of riders has room. One pool, drawn only near the stretch. Silent.
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';
import { Crowd, CLIP, clipRate, randomLook } from './figures/people.js';

const ease = (t) => { const k = Math.max(0, Math.min(1, t)); return k * k * (3 - 2 * k); };
/** One fan for a rider at s: { m along, lat (unsigned), run 0–1 }. p: { m0 where he waits, lead how far ahead he runs, far how many metres he runs, wait, side }        pure */
export function fanAt(p, s, lat = 2.7) {
  const go = p.m0 - p.lead - 9, end = go + p.far; if (s <= go) return { m: p.m0, lat: 3.9 + (Math.max(1.9, lat) - 3.9) * ease((s - go + 60) / 50), run: 0 };      // (he leans in as the rider comes up)
  const t = Math.min(s, end), k = ease((t - go) / 14), back = ease((s - end) / 9), at = Math.max(1.9, lat + (p.wide || 0) * k); return { m: p.m0 + (t - go) * k, lat: at + (4.3 - at) * back, run: s < end ? k : 0 };
}
export class FanRun {
  constructor(parent, list, { frameAt, index, dist, uTime, quality = 'balanced' }) {
    this.group = new THREE.Group(); this.group.name = 'Running fans'; parent.add(this.group); this.o = { frameAt, index, dist }; const low = quality === 'low', n = Math.max(...list.map((c) => c.count || 8)); this.near = { value: new THREE.Vector4(0, 0, 0, 140) }; this.at = null;
    this.crowd = new Crowd(this.group, { uTime, name: 'Running fans', capacity: n, nearM: low ? 9 : 20, farM: 60, nearCapacity: n, shadows: !low, cloth: !low, card: { near: this.near, ease: { value: new THREE.Vector2(-2, -1) } } });
    this.sets = list.map((c, i) => {
      const R = randomSequence(911 + i * 37), P = [], N = Math.max(2, Math.round((c.count || 8) * (low ? .6 : 1))), L = c.toM - c.fromM;
      for (let k = 0; k < N; k++) { const look = randomLook(R, { sporty: true, kids: 0, packs: 0, caps: .4, longHair: .25 }), side = k % 2 ? 1 : -1, m0 = c.fromM + (L - 40) * (k / N) + R() * 6; if (c.tops?.length) look.shirt = new THREE.Color(c.tops[Math.floor(R() * c.tops.length)]); P.push({ m0, side, lead: 2.5 + (k % 3) * 2.6, far: Math.min(L * .6, 34 + R() * 26), wide: R() * .5, phase: R(), look, yaw: null }); }
      return { c, P };
    });
  }
  tick(dt, camera) {
    const c = camera?.position || camera; if (!c) return; const hit = this.o.index.nearest(c.x, c.z, 60); if (!hit) return; const s = this.o.dist[hit.i] + 5, was = this.at ?? s, v = Math.abs(s - was) / Math.max(dt, .001); this.at = Math.abs(s - was) > 40 ? s : was + (s - was) * (1 - Math.exp(-dt * 6)); const at = this.at, moving = ease(v / 1.2);
    const q = this.sets.find((q) => at > q.c.fromM - 130 && at < q.c.toM + 90); if (!q) { if (this.group.visible) { this.crowd.begin(c); this.crowd.end(); this.group.visible = false; } return; } this.group.visible = true; this.near.value.set(c.x, c.y, c.z, 140); this.crowd.begin(c);
    for (const p of q.P) {
      const h = fanAt(p, at, q.c.lat), f = this.o.frameAt(Math.max(0, h.m)), out = h.lat * p.side, x = f.x - f.fz * out, z = f.z + f.fx * out, run = h.run > .15 && moving > .3, along = Math.atan2(f.fx, f.fz), inward = Math.atan2(f.fz * p.side, -f.fx * p.side), want = run ? along : inward; p.yaw ??= want; const d = Math.atan2(Math.sin(want - p.yaw), Math.cos(want - p.yaw)); p.yaw += d * Math.min(1, dt * 7);
      const clip = run ? CLIP.jog ?? CLIP.walk : CLIP.cheer; this.crowd.add(p.look, x, f.y + .03, z, p.yaw, clip, p.phase, clipRate(clip) * (run ? 1.25 : .9 + p.phase * .3));
    }
    this.crowd.end();
  }
  dispose() { this.crowd.dispose(); this.group.removeFromParent(); }
}
