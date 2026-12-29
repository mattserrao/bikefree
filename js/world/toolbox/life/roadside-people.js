// People at one place beside any road, town or not: at a stall's tables, on a bank, in a river up to the waist, at a finish. [pico de águila treatment, 23 Dec 2026]
//
//   scene "roadsidePeople": [{ "atM", "side": "left" | "right", "lat": m from the road's middle, or [from, to], "alongM": how far they spread each way along the road, 5, "count": 8,
//     "pose": "mixed" | "sit" | "cheer" | "talk" | "swim", "face": "road" | "away" | "around" (each other's middle), "seatM": how high they sit, .45, "deepM": how deep they stand in the water, .7, "roadYM": the floor they stand on, m over the road there (a deck, a terrace), "at": [lat, lon] with "yM" (the ground there, m above the sea), "faceDeg" (the way "road" lies) and "lat": [9, 15]: a place on the map, not by the road [siena treatment]; "lamps": the share of them who hold a lantern [sleepy hollow treatment]; dance: they stand in a ring that goes round; "cap": a full square's worth of people at once, where one place asks for more than the usual 90–150 (the furthest are flat cards) [siena treatment], "kids": share, .12, "look": randomLook's options }]
//     [sleepy hollow, third round] "knots": true: they stand in twos to fours close together, a gap between one knot and the next; "follow": true: who stands within 13 m turns after the rider as he goes by; "pose": "stroll": they walk up and down their stretch, some of them in pairs, and turn about at its ends; "up": the floor's height over the ground (a pavement) }
//   const P = new RoadsidePeople(parent, list, { frameAt, heightAt, waterAt, near, uTime, quality, land })      P.tick(dt, camera) · P.dispose()
// The game's own figures in one pool, lit as the race's crowd is (figures/person-light.js); they dissolve in at the reach's edge. Nobody within 4.4 m of the road's middle, nobody in a river unless he swims. Silent.
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';
import { Crowd, CLIP, clipRate, randomLook } from './figures/people.js';

export const POSES = {
  mixed: [['chat', .3], ['idle', .2], ['look', .2], ['hips', .1], ['photo', .08], ['phone', .06], ['crossed', .06]], sit: [['sit', 1]], cheer: [['cheer', .38], ['clap', .34], ['wave', .16], ['photo', .12]],
  talk: [['chat', .7], ['idle', .2], ['hips', .1]], swim: [['wave', .22], ['idle', .3], ['chat', .28], ['look', .2]], photo: [['photo', .6], ['look', .4]],
  greet: [['wave', .34], ['clap', .24], ['cheer', .18], ['idle', .12], ['chat', .12]], dance: [['cheer', .45], ['clap', .35], ['wave', .2]],      // [sleepy hollow treatment] (nobody holds a telephone)
};
const pick = (r, table) => { for (const [c, w] of table) { r -= w; if (r <= 0) return c; } return table[0][0]; };
/** How far the ground beside a road lies under the road's surface, d m from its middle: it is brought up to it, whatever the map's height there        pure */
export const verge = (d) => (d < 4.9 ? .04 + .12 * Math.max(0, d - 3.9) : d < 8 ? .16 + .084 * (d - 4.9) : .42 + .077 * (d - 8));
/** One place's people: where each stands along (m from atM) and out from the road's middle, at least .7 m from the next, and which way he looks (radians off "towards the road")        pure */
export function group(c, rand) {
  const [a, b] = Array.isArray(c.lat) ? c.lat : [c.lat - 1.2, c.lat + 1.2], L = c.alongM ?? 5, out = [], sit = c.pose === 'sit', gap = sit ? .62 : .7;
  for (let k = 0, tries = 0; k < (c.count ?? 8) && tries < 600; tries++) {
    const s = (rand() * 2 - 1) * L, l = Math.max(4.4, a + rand() * (b - a)); if (out.some((q) => Math.hypot(q.s - s, q.l - l) < gap)) continue;
    const turn = (rand() - .5) * (c.face === 'around' ? .5 : .9), mid = (a + b) / 2, yaw = c.face === 'away' ? Math.PI + turn : c.face === 'around' ? Math.atan2(-s, l - mid) + turn : turn;
    out.push({ s, l, yaw, clip: pick(rand(), POSES[c.pose] || POSES.mixed), kid: rand() < (c.kids ?? .12), phase: rand() }); k++;
  }
  return out;
}

/** [sleepy hollow, third round] the same people in knots: each knot's middle at least 1.7 m from the next one's, its people an arm's length apart, turned half to one another, half to the road (all the way to one another when they talk)        pure */
export function knots(c, rand) {
  const [a, b] = Array.isArray(c.lat) ? c.lat : [c.lat - 1.2, c.lat + 1.2], L = c.alongM ?? 5, want = c.count ?? 8, out = [], K = [];
  for (let tries = 0; out.length < want && tries < 500; tries++) {
    const s = (rand() * 2 - 1) * L, l = Math.max(5, a + .4 + rand() * Math.max(.1, b - a - .8)), n = Math.min(want - out.length, 1 + Math.floor(rand() * 3.4)), r = n < 2 ? 0 : n < 3 ? .40 : .56; if (K.some((q) => Math.hypot(q.s - s, q.l - l) < 1.0 + q.r + r)) continue; K.push({ s, l, r });
    const t0 = rand() * 6.283, talk = c.pose === 'talk' || c.face === 'around';
    for (let k = 0; k < n; k++) { const t = t0 + k / n * 6.283 + (rand() - .5) * .3, ds = Math.cos(t) * r, dl = Math.sin(t) * r, w = (rand() - .5) * .35, inwards = Math.atan2(-ds, dl), yaw = n < 2 ? w : talk ? inwards + w : Math.max(-.75, Math.min(.75, ds * 1.1)) * (rand() < .5 ? 1 : -.4) + w; out.push({ s: s + ds, l: l + dl, yaw, clip: pick(rand(), POSES[c.pose] || POSES.mixed), kid: k > 0 && rand() < (c.kids ?? .12) * 1.4, phase: rand() }); }
  }
  return out;
}
/** [sleepy hollow, third round] people who walk: where each begins, his pace, and how far out he keeps; every other one has company at his side        pure */
export function strollers(c, rand) {
  const [a, b] = c.lat, L = c.alongM ?? 20, out = []; for (let k = 0; out.length < (c.count ?? 6); k++) { const o = { s: (rand() * 2 - 1) * L, l: a + rand() * Math.max(0, b - a - .6), dir: rand() < .5 ? 1 : -1, v: .85 + .35 * rand(), clip: 'stroll', kid: false, phase: rand(), yaw: 0 }; out.push(o); if (rand() < .55 && out.length < (c.count ?? 6)) out.push({ ...o, l: o.l + .62, kid: rand() < (c.kids ?? .12) * 2, phase: rand() }); }
  return out;
}

export class RoadsidePeople {
  constructor(parent, list, { frameAt, heightAt, toLocal = null, waterAt = null, near = null, uTime, quality = 'balanced', land = null }) {
    this.group = new THREE.Group(); this.group.name = 'Roadside people'; parent.add(this.group); this.land = land; const [cap, reach, nearM, share] = { low: [30, 90, 9, .5], balanced: [90, 150, 15, 1], high: [130, 180, 20, 1], ultra: [150, 200, 26, 1] }[quality] || [90, 150, 15, 1]; this.cap = cap; this.reach = reach;
    if (quality !== 'low') this.cap = Math.max(cap, ...list.map((c) => Math.round((c.cap ?? 0) * (quality === 'balanced' ? .6 : 1)))); this.near = { value: new THREE.Vector4(0, 0, 0, reach - 2) }; const rand = randomSequence(4711); this.people = [];
    this.crowd = new Crowd(this.group, { uTime, name: 'Roadside people', capacity: this.cap, nearM, farM: 45, nearCapacity: Math.ceil(cap * .5), shadows: quality !== 'low', cloth: quality !== 'low', card: { near: this.near, ease: { value: new THREE.Vector2(-2, -1) } } });
    for (const c of list) { const sg = c.side === 'left' ? -1 : 1, swim = c.pose === 'swim'; const walk = c.pose === 'stroll'; for (const q of (walk ? strollers : c.knots ? knots : group)({ ...c, count: Math.max(1, Math.round((c.count ?? 8) * share)) }, rand)) {
      const F = c.at && toLocal ? this._spot(c, toLocal) : null, f = F || frameAt(c.atM + q.s), x = f.x - f.fz * sg * q.l + (F ? F.fx * q.s : 0), z = f.z + f.fx * sg * q.l + (F ? F.fz * q.s : 0); if (near?.(x, z, 4.2)) continue; const g0 = F ? c.yM : c.roadYM != null ? f.y + c.roadYM : heightAt(x, z), low = f.y + .12 - verge(q.l), floor = c.roadYM == null && !F && !swim && q.l < 10.5 && g0 > low - 1.1 ? low : -1e9, g = Math.max(g0, floor), w = waterAt?.(x, z) ?? -Infinity, wet = w > g - .3; if (wet !== swim && c.roadYM == null && !F) continue;
      const look = randomLook(rand, { packs: swim || c.pose === 'sit' ? 0 : .1, caps: .16, jackets: 0, hoodies: 0, shorts: .5, kids: q.kid ? 1 : 0, ...(c.look || {}) }), clip = CLIP[q.clip] ?? CLIP.idle;
      this.people.push({ x, z, g, floor, set: c.roadYM != null || !!F, y: swim ? w - (c.deepM ?? .7) * (q.kid ? .65 : 1) : g - (q.clip === 'sit' ? .45 - (c.seatM ?? .45) : 0), swim, yaw: Math.atan2(f.fz * sg, -f.fx * sg) - sg * q.yaw, look, clip, lamp: c.lamps && !q.kid && rand() < c.lamps && q.clip !== 'cheer' && q.clip !== 'clap', follow: !!c.follow, turn: 0, up: c.up || 0, ring: c.pose === 'dance' ? { x: 0, z: 0, r: 0, w: .32 + .1 * (c.atM % 3), s: q.s, l: q.l - (c.lat[0] + c.lat[1]) / 2, c: c } : null, phase: q.phase, rate: clipRate(clip) * (.8 + q.phase * .4) }); const me = this.people.at(-1); if (c.up) { me.y += c.up; } if (walk) { const P = []; for (let e = -(c.alongM ?? 20) - .1; e <= (c.alongM ?? 20) + 2; e += 2) { const h = frameAt(c.atM + e); P.push([h.x - h.fz * sg * q.l, h.z + h.fx * sg * q.l, h.fx, h.fz, Math.max(heightAt(h.x - h.fz * sg * q.l, h.z + h.fx * sg * q.l), h.y + .12 - verge(q.l))]); } me.walk = { P, s: q.s + (c.alongM ?? 20), L: (c.alongM ?? 20) * 2, dir: q.dir, v: q.v, face: q.dir }; me.rate = clipRate(clip, q.v, look); this._step(me, 0); } if (me.ring) { const k = this.people.filter((p) => p.ring?.c === c), mid = (c.lat[0] + c.lat[1]) / 2, m = frameAt(c.atM); me.ring.x = m.x - m.fz * sg * mid; me.ring.z = m.z + m.fx * sg * mid; me.ring.r = Math.max(1.9, c.count * .115 + .7); me.ring.a = (k.length - 1) / Math.max(1, Math.round((c.count ?? 8) * share)) * 6.283; } } }
    this.t = 0; const L = this.people.filter((p) => p.lamp).length; if (L) this._lamps(L);
  }
  /** one who walks: on along his line, about at its end within a second and a half (face goes from 1 to −1 while he stands on the spot) */
  _step(p, dt) {
    const w = p.walk; if (w.face === w.dir) { w.s += w.dir * w.v * dt; if (w.s > w.L || w.s < 0) { w.s = Math.max(0, Math.min(w.L, w.s)); w.dir = -w.dir; } } else w.face = w.dir > w.face ? Math.min(w.dir, w.face + dt * 1.4) : Math.max(w.dir, w.face - dt * 1.4);
    const k = Math.min(w.P.length - 2, Math.floor(w.s / 2)), t = w.s / 2 - k, A = w.P[k], B = w.P[k + 1], y = A[4] + (B[4] - A[4]) * t; p.x = A[0] + (B[0] - A[0]) * t; p.z = A[1] + (B[1] - A[1]) * t; p.floor = y; p.g = y + (p.lift || 0); p.y = p.g + p.up; p.yaw = Math.atan2(A[2], A[3]) + (1 - w.face) * Math.PI / 2;
  }
  /** [sleepy hollow treatment] a small lantern in the hand of those who hold one: one draw */
  _lamps(n) {
    const V = [], K = [], ring = (r0, y0, r1, y1, g) => { for (let i = 0; i < 6; i++) { const a = i / 6 * 6.283, b = (i + 1) / 6 * 6.283, q = (r, t, y) => [Math.cos(t) * r, y, Math.sin(t) * r]; for (const p of [q(r0, a, y0), q(r1, a, y1), q(r1, b, y1), q(r0, a, y0), q(r1, b, y1), q(r0, b, y0)]) { V.push(...p); K.push(g); } } }; ring(.085, 0, .085, .17, 1); ring(.115, .17, .01, .27, 0); ring(.10, -.03, .10, 0, 0); ring(.012, .27, .012, .40, 0);
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(V, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(K.flatMap((k) => k ? [1.15, .56, .16] : [.05, .042, .034]), 3)); this.lamps = new THREE.InstancedMesh(g, new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.DoubleSide }), n); this.lamps.name = 'Hand lanterns'; this.lamps.frustumCulled = false; this.lamps.count = 0; this.group.add(this.lamps); this._m = new THREE.Matrix4();
  }
  /** [siena treatment] a place on the map instead of beside the road: a frame whose "road" lies 12 m before it, looked at along faceDeg */
  _spot(c, toLocal) { const o = toLocal(...c.at), a = (c.faceDeg ?? 0) * Math.PI / 180, nx = Math.sin(a), nz = -Math.cos(a); return { x: o.x + nx * 12, z: o.z + nz * 12, y: c.yM, fx: -nz, fz: nx }; }
  tick(dt, camera) {
    const cam = camera?.position || camera; if (!cam) return; if (camera.matrixWorld) { const e = camera.matrixWorld.elements, l = Math.hypot(e[8], e[10]) || 1; this._fx = -e[8] / l; this._fz = -e[10] / l; } this.t += Math.min(.1, dt || 0); this.near.value.set(cam.x, cam.y, cam.z, this.reach - 2); const G = this.land?.(), all = this._near ||= []; all.length = 0;
    for (const p of this.people) { if (p.ring) { const a = p.ring.a + this.t * p.ring.w; p.x = p.ring.x + Math.cos(a) * p.ring.r; p.z = p.ring.z + Math.sin(a) * p.ring.r; p.yaw = Math.atan2(-Math.cos(a), -Math.sin(a)) - .5; } const d = Math.hypot(p.x - cam.x, p.z - cam.z); if (d > this.reach) continue; if (p.walk) this._step(p, Math.min(.1, dt || 0)); if (p.follow) { const x = cam.x + (this._fx || 0) * 4.6, z = cam.z + (this._fz || 0) * 4.6, r = Math.hypot(p.x - x, p.z - z); let want = 0; if (r < 13) { want = Math.atan2(x - p.x, z - p.z) - p.yaw; want -= Math.round(want / 6.2832) * 6.2832; want = Math.abs(want) > 2.2 ? 0 : Math.max(-1.05, Math.min(1.05, want)) * Math.min(1, (13 - r) / 4); } p.turn += Math.max(-1.7 * dt, Math.min(1.7 * dt, want - p.turn)); } if (!p.set && !p.swim && d < 90 && G?.ready && G.has(p.x, p.z)) { const y = Math.max(p.floor, G.linAt(p.x, p.z)), up = y - p.g; if (Math.abs(up) < 2.5) { p.y += up; p.g = y; if (p.walk) p.lift = y - p.floor; } } all.push([d, p]); }
    if (!all.length) { if (this.group.visible) { this.crowd.begin(cam); this.crowd.end(); this.group.visible = false; } return; } this.group.visible = true;
    all.sort((a, b) => a[0] - b[0]); if (all.length > this.cap) this.near.value.w = Math.max(20, all[this.cap - 1][0] - 2); this.crowd.begin(cam); let n = 0; for (let i = 0; i < Math.min(this.cap, all.length); i++) { const p = all[i][1]; this.crowd.add(p.look, p.x, p.y, p.z, p.yaw + p.turn, p.clip, p.phase, p.rate); if (p.lamp && this.lamps) { const h = p.look.h || 1, up = p.clip === CLIP.wave ? .62 : .60, c = Math.cos(p.yaw + p.turn), s = Math.sin(p.yaw + p.turn), r = -.30 * h, f = .10; this.lamps.setMatrixAt(n++, this._m.makeTranslation(p.x + c * r + s * f, p.y + up * h - .06, p.z - s * r + c * f)); } } this.crowd.end(); if (this.lamps) { this.lamps.count = n; this.lamps.instanceMatrix.needsUpdate = true; }
  }
  dispose() { this.lamps?.geometry.dispose(); this.lamps?.material.dispose(); this.crowd.dispose(); this.group.removeFromParent(); }
}
