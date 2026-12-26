// Groups of runners in training beside a road: they run along with the rider for a stretch on a dirt path of their own, come towards him, are caught up by him, or go round a track. [iten treatment, 26 Dec 2026]
//
//   scene "runGroups": { "paths": [{ "fromM", "toM", "side", "lat": m from the road's middle, 8.4; "wideM": 2.6; "bendM": how far it wanders, .7; "color": "#b0613a", "edge": "#7d4a30" }],
//     "groups": [{ "way": "beside" (fromM, toM: with him all that way, "leadM": the group's middle ahead of him, 7) | "meet" (atM: where he meets them, "pace": their speed against his, .8) | "pass" (atM: where he comes up to them, "pace": .55) | "ring" (at: [lat, lon], "deg": which way its straights lie, "straightM", "radiusM", "yM": the track's own height, "mps": 5.6),
//       "side", "lat": [from, to] m from the road's middle, "count": 12, "longM": how long the group is, 14; "kids": share of children, 0; "dust": "#c0805a": what their feet raise; "shirts", "shorts": colours }] }
//   const G = new RunGroups(parent, cfg, { frameAt, heightAt, toLocal, where: (camera position) → the rider's metre or null, uTime, quality, land })      G.tick(dt, camera) · G.light(sun, sky) · G.dispose()
// Where they are follows from where the rider is alone, eased: they keep any pace, and stand, after a few steps more, when he stands. Nobody runs in his lane. One pool of the game's own figures for all of them, one draw for the paths, one for the dust.
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';
import { SoftPuffs } from '../effects/soft-puffs.js';
import { Crowd, CLIP, clipRate, randomLook } from './figures/people.js';

const ease = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const SKIN = ['#4a2f20', '#5d3b28', '#3e271b', '#6b4632'], SHIRTS = ['#e8402c', '#f2c230', '#1f8f5a', '#2f6fd0', '#f4f1ea', '#e8702a', '#16a0a8', '#d8427a', '#b8e03a'], SHORTS = ['#1a1c20', '#23262e', '#2a3a5c', '#7a1f24', '#1a1c20'];
/** A group's middle for a rider at metre s: { m: the road's metre, run: do they run, back: do they come towards him }        pure */
export function runAt(c, s) {
  if (c.way === 'meet') { const k = c.pace ?? .8, d = Math.max(-420, Math.min(420, c.atM - s)); return { m: c.atM + k * d, run: Math.abs(d) < 419, back: true }; }
  if (c.way === 'pass') { const k = c.pace ?? .55, d = Math.max(-420, Math.min(420, s - c.atM)); return { m: c.atM + k * d, run: Math.abs(d) < 419, back: false }; }
  const lead = c.leadM ?? 7, L = c.toM - c.fromM, wait = c.fromM + 34; if (s <= c.fromM) return { m: wait, run: false, back: false };
  const p = (s - c.fromM) / L, own = lead + 3.5 * Math.sin(p * 9), m = s + 34 + (own - 34) * ease(0, .10, p); return s <= c.toM ? { m, run: true, back: false } : { m: c.toM + own + Math.min(40, (s - c.toM) * .45), run: s < c.toM + 88, back: false };
}
/** where a runner u metres round an oval is, from its middle: [along its straights, across, heading rad from along]        pure */
export function ringAt(u, straight, r) {
  const A = Math.PI * r, L = 2 * (straight + A), h = straight / 2; let q = ((u % L) + L) % L; if (q < straight) return [-h + q, r, 0]; q -= straight; if (q < A) { const t = q / r; return [h + r * Math.sin(t), r * Math.cos(t), -t]; }
  q -= A; if (q < straight) return [h - q, -r, Math.PI]; q -= straight; const t = q / r; return [-h - r * Math.sin(t), -r * Math.cos(t), Math.PI - t];
}
/** where a path runs at metre m: m from the road's middle        pure */
export const pathLat = (p, m) => (p.lat ?? 8.4) + (p.bendM ?? .7) * (Math.sin(m / 23) * .6 + Math.sin(m / 57 + 1) * .4);

export class RunGroups {
  constructor(parent, cfg, { frameAt, heightAt, toLocal, where, uTime, quality = 'balanced', land = () => null }) {
    Object.assign(this, { frameAt, heightAt, where, land }); const low = quality === 'low'; this.group = new THREE.Group(); this.group.name = 'Runners'; parent.add(this.group); this.paths = cfg.paths || []; this.clock = 0;
    if (this.paths.length) this._paths(low);
    this.cap = low ? 26 : 56; this.reach = low ? 110 : 230; this.crowd = new Crowd(this.group, { uTime, name: 'Runners', capacity: this.cap, nearM: low ? 10 : 24, farM: low ? 34 : 70, nearCapacity: Math.ceil(this.cap * .7), shadows: !low });
    this.sets = (cfg.groups || []).map((c, i) => {
      const R = randomSequence(6007 + i * 31), n = Math.max(2, Math.round((c.count ?? 12) * (low ? .5 : 1))), L = (c.longM ?? 14) / 2, [a, b] = c.lat || [7.3, 9.5], P = [];
      for (let q = 0; P.length < n && q < n * 80; q++) { const p = { a: (R() * 2 - 1) * L, b: R() }; if (P.some((o) => Math.abs(o.a - p.a) < 1.25 && Math.abs(o.b - p.b) * (b - a) < .62)) continue; P.push(p); }
      const v = c.way === 'ring' ? c.mps ?? 5.6 : 4.6;
      for (const p of P) { const kid = R() < (c.kids ?? 0), look = randomLook(R, { sporty: true, kids: kid ? 1 : 0, caps: .05, packs: 0, longHair: .12, shirts: c.shirts || SHIRTS, shorts: c.shorts || SHORTS, skin: SKIN, hairs: [0, 0, 0, 1] }); look.g = Math.min(look.g, .9); Object.assign(p, { look, ph: R(), rate: clipRate(CLIP.jog, v * (.94 + .12 * R()), look), sway: R() * 6.28 }); }
      const o = c.way === 'ring' ? toLocal(...c.at) : null; return { c, P, R, m: null, go: 0, o, a: (c.deg ?? 0) * Math.PI / 180 };
    });
    const dusty = this.sets.filter((q) => q.c.dust); if (dusty.length && !low) { this.N = 150; this.dust = new SoftPuffs({ max: this.N, color: dusty[0].c.dust, life: 3.4, wind: [1.2, -.6], alpha: .42, farM: 320, name: 'Runners\u2019 dust' }); this.dust.commit(this.N); for (let k = 0; k < this.N; k++) this.dust.set(k, 0, -999, 0, -99, 0, 1, 0); this.group.add(this.dust.mesh); this.next = 0; this.owe = 0; }
  }
  _paths(low) {
    const P = [], C = [], I = [], U = this.up = [], st = low ? 5 : 2.5, N = 6, mid = new THREE.Color(), rim = new THREE.Color(), c = new THREE.Color();
    for (const p of this.paths) {
      const sg = p.side === 'left' ? -1 : 1, w = (p.wideM ?? 2.6) / 2; mid.set(p.color || '#b0613a'); rim.set(p.edge || '#7d4a30'); let row = -1;
      for (let m = p.fromM; m <= p.toM; m += st) {
        const f = this.frameAt(m), g = this.frameAt(m + 2), h = this.frameAt(Math.max(0, m - 2)), dx = g.x - h.x, dz = g.z - h.z, d = Math.hypot(dx, dz) || 1, fx = dx / d, fz = dz / d, l0 = pathLat(p, m), half = w * (1 + .14 * Math.sin(m / 7.3) + .1 * Math.sin(m / 2.9 + 1)) * Math.min(1, (m - p.fromM) / 9 + .1, (p.toM - m) / 9 + .1), o = P.length / 3;
        for (let i = 0; i <= N; i++) { const t = i / N * 2 - 1, l = (l0 + t * half) * sg, x = f.x - fz * l, z = f.z + fx * l, k = Math.abs(t); const up = k > .99 ? -.07 : .03 + .03 * (1 - k * k); P.push(x, this.heightAt(x, z) + up, z); U.push(up); c.copy(mid).multiplyScalar(1 + .10 * Math.sin(m * .9 + t * 3) * Math.sin(m * .31)).lerp(rim, Math.max(0, k - .35) / .65 * .85); C.push(c.r, c.g, c.b); }
        if (row >= 0) for (let i = 0; i < N; i++) { const a = row + i, b = o + i; if (sg > 0) I.push(a, a + 1, b, b, a + 1, b + 1); else I.push(a, b, a + 1, b, b + 1, a + 1); } row = o;
      }
    }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setIndex(I); g.computeVertexNormals(); if (g.attributes.normal.getY(0) < 0) { for (let i = 0; i < I.length; i += 3) [I[i], I[i + 1]] = [I[i + 1], I[i]]; g.setIndex(I); g.computeVertexNormals(); }
    this.mesh = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .97, metalness: 0 })); this.mesh.name = 'Runners’ path sand'; this.mesh.receiveShadow = true; this.group.add(this.mesh); this.seated = new THREE.Vector3(1e9, 0, 0);
  }
  /** the path lies on the land as it is drawn near the camera, which is finer than the map's heights */
  _seat(cam) {
    const L = this.land(); if (!this.mesh || !L?.has || (L.ready === false) || Math.hypot(cam.x - this.seated.x, cam.z - this.seated.z) < 5) return; const A = this.mesh.geometry.attributes.position, p = A.array; let n = 0;
    for (let i = 0; i < A.count; i++) { const x = p[i * 3], z = p[i * 3 + 2]; if (Math.abs(x - cam.x) > 85 || Math.abs(z - cam.z) > 85 || !L.has(x, z)) continue; p[i * 3 + 1] = L.linAt(x, z) + this.up[i]; n++; }
    if (n) { A.needsUpdate = true; this.seated.copy(cam); }
  }
  _y(x, z) { const L = this.land(); return (L?.has?.(x, z) ? L.linAt(x, z) : this.heightAt(x, z)) + .06; }
  tick(dt, camera) {
    const cam = camera?.position; if (!cam) return; const s0 = this.where?.(cam), s = s0 == null ? null : s0 + 5; this.clock += dt; const all = this._all ||= []; all.length = 0; if (this.dust) this.dust.time += dt; this._seat(cam);
    for (const q of this.sets) {
      const c = q.c; if (c.way === 'ring') {
        if (Math.hypot(q.o.x - cam.x, q.o.z - cam.z) > this.reach + 60) continue; const ca = Math.cos(q.a), sa = Math.sin(q.a);
        for (const p of q.P) { const [u, v, h] = ringAt(this.clock * (c.mps ?? 5.6) + p.a, c.straightM ?? 80, (c.radiusM ?? 30) + p.b * 2.2), x = q.o.x + sa * u + ca * v, z = q.o.z - ca * u + sa * v, dx = sa * Math.cos(h) + ca * Math.sin(h), dz = -ca * Math.cos(h) + sa * Math.sin(h); all.push([Math.hypot(x - cam.x, z - cam.z), p, x, c.yM ?? this._y(x, z), z, Math.atan2(dx, dz), 1]); } continue;
      }
      if (s == null) continue; const near = c.atM ?? Math.max(c.fromM, Math.min(c.toM, s)); if (Math.abs(near - s) > 460) { q.m = null; continue; }
      const h = runAt(c, s), jump = q.m == null || Math.abs(h.m - q.m) > 60, was = jump ? h.m : q.m; q.m = was + (h.m - was) * (jump ? 1 : 1 - Math.exp(-dt * 2.4)); const v = Math.abs(q.m - was) / Math.max(dt, .001); q.go = jump ? +h.run : q.go + ((v > .7 ? 1 : 0) - q.go) * Math.min(1, dt * (v > .7 ? 4 : .3)); const sg = c.side === 'left' ? -1 : 1, [a, b] = c.lat || [7.3, 9.5], path = this.paths.find((p) => (p.side === 'left' ? -1 : 1) === sg && q.m > p.fromM - 20 && q.m < p.toM + 20);
      for (const p of q.P) { const m = Math.max(0, q.m + p.a * (h.back ? -1 : 1) + .5 * Math.sin(this.clock * .31 + p.sway) * q.go), f = this.frameAt(m), mid = path ? pathLat(path, m) - (a + b) / 2 : 0, l = (a + p.b * (b - a) + mid) * sg, x = f.x - f.fz * l, z = f.z + f.fx * l; all.push([Math.hypot(x - cam.x, z - cam.z), p, x, this._y(x, z), z, Math.atan2(f.fx, f.fz) + (h.back ? Math.PI : 0), q.go]); }
      if (this.dust && c.dust && q.go > .4) { this.owe += jump ? 60 : dt * 26; while (this.owe > 1) { this.owe--; const p = q.P[Math.floor(q.R() * q.P.length)], age = jump ? q.R() * 3 : 0, m = Math.max(0, q.m + p.a - (h.back ? -1 : 1) * age * 4), f = this.frameAt(m), l = (a + p.b * (b - a)) * sg, x = f.x - f.fz * l, z = f.z + f.fx * l; this.dust.set(this.next++ % this.N, x, this._y(x, z) + .1, z, this.dust.time - age, .7 + .9 * q.R(), .9 + .9 * q.R(), .4 + .4 * q.R()); } }
    }
    this.dust?.commit(this.N); if (!all.length) { if (this.group.userData.on) { this.crowd.begin(cam); this.crowd.end(); this.group.userData.on = false; } return; } this.group.userData.on = true;
    all.sort((a, b) => a[0] - b[0]); this.crowd.begin(cam); for (let i = 0, n = 0; i < all.length && n < this.cap; i++) { const [d, p, x, y, z, yaw, go] = all[i]; if (d > this.reach) break; n++; this.crowd.add(p.look, x, y, z, yaw, go > .4 ? CLIP.jog : CLIP.idle, p.ph, go > .4 ? p.rate : clipRate(CLIP.idle)); } this.crowd.end();
  }
  light(sun, sky) { this.dust?.light(sun, sky); }
  dispose() { this.crowd.dispose(); this.dust?.dispose(); if (this.mesh) { this.mesh.geometry.dispose(); this.mesh.material.dispose(); } this.group.removeFromParent(); }
}
