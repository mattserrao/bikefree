// People at one place beside any road, town or not: at a stall's tables, on a bank, in a river up to the waist, at a finish. [pico de águila treatment, 23 Dec 2026]
//
//   scene "roadsidePeople": [{ "atM", "side": "left" | "right", "lat": m from the road's middle, or [from, to], "alongM": how far they spread each way along the road, 5, "count": 8,
//     "pose": "mixed" | "sit" | "cheer" | "talk" | "swim", "face": "road" | "away" | "around" (each other's middle), "seatM": how high they sit, .45, "deepM": how deep they stand in the water, .7, "roadYM": the floor they stand on, m over the road there (a deck, a terrace), "at": [lat, lon] with "yM" (the ground there, m above the sea), "faceDeg" (the way "road" lies) and "lat": [9, 15]: a place on the map, not by the road [siena treatment]; "cap": a full square's worth of people at once, where one place asks for more than the usual 90–150 (the furthest are flat cards) [siena treatment], "kids": share, .12, "look": randomLook's options }]
//   const P = new RoadsidePeople(parent, list, { frameAt, heightAt, waterAt, near, uTime, quality, land })      P.tick(dt, camera) · P.dispose()
// The game's own figures in one pool, lit as the race's crowd is (figures/person-light.js); they dissolve in at the reach's edge. Nobody within 4.4 m of the road's middle, nobody in a river unless he swims. Silent.
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';
import { Crowd, CLIP, clipRate, randomLook } from './figures/people.js';

export const POSES = {
  mixed: [['chat', .3], ['idle', .2], ['look', .2], ['hips', .1], ['photo', .08], ['phone', .06], ['crossed', .06]], sit: [['sit', 1]], cheer: [['cheer', .38], ['clap', .34], ['wave', .16], ['photo', .12]],
  talk: [['chat', .7], ['idle', .2], ['hips', .1]], swim: [['wave', .22], ['idle', .3], ['chat', .28], ['look', .2]], photo: [['photo', .6], ['look', .4]],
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

export class RoadsidePeople {
  constructor(parent, list, { frameAt, heightAt, toLocal = null, waterAt = null, near = null, uTime, quality = 'balanced', land = null }) {
    this.group = new THREE.Group(); this.group.name = 'Roadside people'; parent.add(this.group); this.land = land; const [cap, reach, nearM, share] = { low: [30, 90, 9, .5], balanced: [90, 150, 15, 1], high: [130, 180, 20, 1], ultra: [150, 200, 26, 1] }[quality] || [90, 150, 15, 1]; this.cap = cap; this.reach = reach;
    if (quality !== 'low') this.cap = Math.max(cap, ...list.map((c) => Math.round((c.cap ?? 0) * (quality === 'balanced' ? .6 : 1)))); this.near = { value: new THREE.Vector4(0, 0, 0, reach - 2) }; const rand = randomSequence(4711); this.people = [];
    this.crowd = new Crowd(this.group, { uTime, name: 'Roadside people', capacity: this.cap, nearM, farM: 45, nearCapacity: Math.ceil(cap * .5), shadows: quality !== 'low', cloth: quality !== 'low', card: { near: this.near, ease: { value: new THREE.Vector2(-2, -1) } } });
    for (const c of list) { const sg = c.side === 'left' ? -1 : 1, swim = c.pose === 'swim'; for (const q of group({ ...c, count: Math.max(1, Math.round((c.count ?? 8) * share)) }, rand)) {
      const F = c.at && toLocal ? this._spot(c, toLocal) : null, f = F || frameAt(c.atM + q.s), x = f.x - f.fz * sg * q.l + (F ? F.fx * q.s : 0), z = f.z + f.fx * sg * q.l + (F ? F.fz * q.s : 0); if (near?.(x, z, 4.2)) continue; const g0 = F ? c.yM : c.roadYM != null ? f.y + c.roadYM : heightAt(x, z), low = f.y + .12 - verge(q.l), floor = c.roadYM == null && !F && !swim && q.l < 10.5 && g0 > low - 1.1 ? low : -1e9, g = Math.max(g0, floor), w = waterAt?.(x, z) ?? -Infinity, wet = w > g - .3; if (wet !== swim && c.roadYM == null && !F) continue;
      const look = randomLook(rand, { packs: swim || c.pose === 'sit' ? 0 : .1, caps: .16, jackets: 0, hoodies: 0, shorts: .5, kids: q.kid ? 1 : 0, ...(c.look || {}) }), clip = CLIP[q.clip] ?? CLIP.idle;
      this.people.push({ x, z, g, floor, set: c.roadYM != null || !!F, y: swim ? w - (c.deepM ?? .7) * (q.kid ? .65 : 1) : g - (q.clip === 'sit' ? .45 - (c.seatM ?? .45) : 0), swim, yaw: Math.atan2(f.fz * sg, -f.fx * sg) - sg * q.yaw, look, clip, phase: q.phase, rate: clipRate(clip) * (.8 + q.phase * .4) }); } }
  }
  /** [siena treatment] a place on the map instead of beside the road: a frame whose "road" lies 12 m before it, looked at along faceDeg */
  _spot(c, toLocal) { const o = toLocal(...c.at), a = (c.faceDeg ?? 0) * Math.PI / 180, nx = Math.sin(a), nz = -Math.cos(a); return { x: o.x + nx * 12, z: o.z + nz * 12, y: c.yM, fx: -nz, fz: nx }; }
  tick(dt, camera) {
    const cam = camera?.position || camera; if (!cam) return; this.near.value.set(cam.x, cam.y, cam.z, this.reach - 2); const G = this.land?.(), all = this._near ||= []; all.length = 0;
    for (const p of this.people) { const d = Math.hypot(p.x - cam.x, p.z - cam.z); if (d > this.reach) continue; if (!p.set && !p.swim && d < 90 && G?.ready && G.has(p.x, p.z)) { const y = Math.max(p.floor, G.linAt(p.x, p.z)), up = y - p.g; if (Math.abs(up) < 2.5) { p.y += up; p.g = y; } } all.push([d, p]); }
    if (!all.length) { if (this.group.visible) { this.crowd.begin(cam); this.crowd.end(); this.group.visible = false; } return; } this.group.visible = true;
    all.sort((a, b) => a[0] - b[0]); if (all.length > this.cap) this.near.value.w = Math.max(20, all[this.cap - 1][0] - 2); this.crowd.begin(cam); for (let i = 0; i < Math.min(this.cap, all.length); i++) { const p = all[i][1]; this.crowd.add(p.look, p.x, p.y, p.z, p.yaw, p.clip, p.phase, p.rate); } this.crowd.end();
  }
  dispose() { this.crowd.dispose(); this.group.removeFromParent(); }
}
