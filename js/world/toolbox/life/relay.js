// A company that grows along a ride: children and grown-ups who wait at the kerb, run or cycle along beside the rider for a stretch, drop back waving, while others take over. [philadelphia, 30 Dec 2026]
//
//   scene "relay": { "count": [[metre, how many are with him], …], "lat": [[metre, nearest, farthest]: m from the road's middle, on both sides], "half": [[metre, half the carriageway]], "mid": [[metre, where the gap for the rider lies, m right of the road's middle]], "bikes": [[metre, share on bicycles 0–1]], "kids": [[metre, share of children]], "clear": [[from, to, side −1 | 1], …] (stretches where that side is left to a trolley or a cart), "kerbM": .15 (the pavement's height), "parked": [[metre, side], …] (cars at the kerb, in order: they go round them),
//     "toM": nobody starts past it, "endM": where the ride ends: there they gather round him, "raceLat": 4.4 or [[metre, 4.4], …] (how far out they keep when others ride there), "look": randomLook's options, "aheadM": 46 (how far ahead of him the farthest run),
//     "steps": { "fromM", "y0": their foot, m above the sea, "at": [[metre, height over it], …] each tread, "ramp": half the width of the ramp between them }: they climb real steps beside a ridden ramp, "top": { "m", "latM", "deepM": how many gather there, "count" },
//     "tight": [[metre, 0–1]]: how far those well before and behind him close in on the road's middle, "round": { "fromM", "spots": [[x, z, y], …] }: past that metre each goes to a place of his own round where the ride ends, nearest first, and turns to him [31 Dec 2026],
//     "first": { "stretches": [[from, to], …], "lat": -2.3, "lead": 7, "hat", "coat", "legs", "skin", "h": .68 } one child on a bicycle that is too big, there again on every stretch }
//   const R = new Relay(parent, cfg, { frameAt: (m) → { x, y, z, fx, fz, rx, rz }, uTime, low, quality, at: () → the ride's metre, others: () → how many ride near him })      R.tick(dt, camera) · R.people (what takes the street's lamp light) · R.dispose()
// Nobody runs faster than he can (a child 5.4 m/s): at speed the runners fall back past the rider and the next are already off, and the bicycles stay. Where he stands they stand and jump. Nobody comes nearer the road's middle than "lat" says. All of it follows from the rider's own metre and pace. Silent.
// Five draws at most: one pool of the game's figures in its levels, their bicycles, the big bicycle.
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';
import { anchor } from '../core/shader-patch.js';
import { inView } from '../core/in-view.js';
import { Crowd, CLIP, CLIP_META, randomLook, FIT, FigBuilder } from './figures/people.js';
import { BIKE } from './figures/rig.js';

/** How high the drawn road stands over the ride's own line, lat m from its middle: it lies a little higher, and falls to both sides        pure */
export const roadTop = (lat) => .101 - Math.min(.046, .0053 * lat * lat);
const cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), ease = (t) => { const k = cl(t); return k * k * (3 - 2 * k); };
/** The value (k: which column) of a table [[metre, a, b, …], …] at metre m        pure */
export function tableAt(T, m, k = 1) { if (!T?.length) return 0; if (m <= T[0][0]) return T[0][k]; for (let i = 1; i < T.length; i++) if (m <= T[i][0]) { const a = T[i - 1], b = T[i], t = (m - a[0]) / Math.max(1e-6, b[0] - a[0]); return a[k] + (b[k] - a[k]) * t; } return T.at(-1)[k]; }
/** Where somebody m along and lat out may be beside the cars parked there ([metre, side], in order): in the road past them or on the pavement behind them, never in one. half: half the carriageway, v: his pace        pure */
export function pastCar(P, m, side, lat, half, v = 0) {
  const a = half - 2.45, b = half + .12; if (lat <= a || lat >= b) return lat; let i = 0, j = P.length; const from = m - 3.3; while (i < j) { const k = (i + j) >> 1; if (P[k][0] < from) i = k + 1; else j = k; }
  for (; i < P.length && P[i][0] < m + 3.3 + v * .7; i++) if (P[i][1] === side) return lat - a < b - lat ? a : b; return lat;
}
/** One step of a runner's own mind. r: { m, v, lead, most }, s and v0: the rider's metre and pace, front: { m, v } the one ahead of him in his lane or null → his new speed        pure */
export function paceOf(r, s, v0, dt, front = null, room = 1.15) {
  const aim = Math.min(r.goal ?? 1e9, s + r.lead); let want = r.state === 'run' ? v0 + cl((aim - r.m) * .45, -2.2, 2.6) : 0; if (r.state === 'run' && v0 < .35 && Math.abs(aim - r.m) < 3.5 || r.goal != null && r.goal - r.m < .6) want = 0;
  if (front) { const gap = front.m - r.m; if (gap < room * 2) want = Math.min(want, front.v + (gap - room) * 1.2); }
  want = cl(want, 0, r.most); return r.v + cl(want - r.v, -4.5 * dt, (r.bike ? 2.6 : 3.4) * dt);
}
/** How high the tread is under someone at metre m on real steps beside a ramp, m over their foot        pure */
export const stepAt = (S, m) => { const T = S.at; if (m < T[0][0]) return 0; let a = 0, b = T.length - 1; while (a < b) { const c = (a + b + 1) >> 1; if (T[c][0] <= m) a = c; else b = c - 1; } return T[a][1]; };

// (aSkin.x: 0 the frame, 1 and 2 the wheels, 3 the cranks; aMask.x: this part takes the bicycle's own colour)
const FRAME_V = '#include <common>\nattribute vec3 iCol; attribute vec2 iTurn; attribute vec4 aSkin; attribute vec4 aMask; uniform vec3 uHub[4]; vec3 bfTurn(vec3 p, float hub) { float a = aSkin.x > 2.5 ? iTurn.y : aSkin.x > .5 ? iTurn.x : 0., c = cos(a), n = sin(a); p -= uHub[int(aSkin.x + .5)] * hub; p = vec3(p.x, p.y * c - p.z * n, p.y * n + p.z * c); return p + uHub[int(aSkin.x + .5)] * hub; }';
/** A bicycle of the seventies for a figure of height 1 in the clip "cycle": high handlebars, a long saddle, small wheels; big: a grown-up's, whose saddle is far too high for him        pure */
export function bicycle(big = false, far = false) {
  const M = new FigBuilder(), R = big ? .40 : .285, [, by, bz] = BIKE.bb, bb = [0, by, bz], re = [0, R, big ? -.56 : -.47], fr = [0, R, big ? .66 : .56], st = [0, big ? .86 : .60, -.24], ht = [0, big ? .84 : .66, .36], hb = [0, big ? .70 : .56, .41], n = far ? 3 : 5, hand = BIKE.bars, CR = '#a9b0b6';
  const part = (color, own = 0, kind = 0) => M.set({ color, b0: kind, mask: [own, 0, 0, 0] }), rod = (a, b, r, k = n) => M.rod(a, b, r, k);
  part('#ffffff', 1); rod(bb, st, .019); rod(st, ht, .018); rod(hb, bb, .021); rod(bb, re, .013); rod(st, re, .012); rod(hb, ht, .024); rod(hb, fr, .015);
  part(CR); const g = big ? .02 : .30; for (const s of [-1, 1]) { rod(ht, [s * .06, hand[1] - g, hand[2] + .03], .010); rod([s * .06, hand[1] - g, hand[2] + .03], [s * hand[0], hand[1] - .01, hand[2] + .02], .010); }
  part('#1c1c1e'); for (const s of [-1, 1]) rod([s * hand[0], hand[1] - .01, hand[2] + .03], [s * hand[0], hand[1] - .015, hand[2] - .09], .016);
  if (big) { rod(st, [0, 1.0, -.28], .013); M.box([0, 1.02, -.30], [.13, .05, .25]); } else { rod(st, [0, .885, -.26], .013); M.box([0, .905, -.36], [.13, .05, .46]); part(CR); for (const s of [-1, 1]) rod(re, [s * .06, 1.16, -.60], .007); rod([-.06, 1.16, -.60], [.06, 1.16, -.60], .007); }
  part('#c01c14'); M.box([0, R + .06, re[2] - R - .01], [.06, .06, .02]);
  [fr, re].forEach((c, i) => { part('#161617', 0, i + 1); M.wheel(c, R - .014, big ? .017 : .021, far ? 9 : 18, 3); part(CR, 0, i + 1); const m = far ? 3 : 6; for (let k = 0; k < m; k++) { const a = k / m * Math.PI, d = [Math.cos(a) * (R - .03), Math.sin(a) * (R - .03)]; rod([0, c[1] + d[0], c[2] + d[1]], [0, c[1] - d[0], c[2] - d[1]], .0035, 3); } rod([-.04, c[1], c[2]], [.04, c[1], c[2]], .02, 5); });
  part('#3a3b3d', 0, 3); for (const s of [1, -1]) { rod([s * .07, by, bz], [s * .07, by + s * BIKE.crank, bz], .012, 4); M.box([s * .12, by + s * BIKE.crank - .012, bz], [.09, .018, .07]); } M.ellipsoid([-.05, by, bz], [.006, .085, .085], 4, far ? 6 : 10);
  const q = M.geometry(); q.userData.hubs = [[0, 0, 0], fr, re, bb]; return q;
}
const l_ = (q) => Math.hypot(q.spot[0] - q.x, q.spot[1] - q.z), cfgSpots = (R) => (R._spots ||= R.cfg.round.spots.map((q, i) => Object.assign([...q], { rank: i / 6, taken: false })));
class Bikes {
  constructor(parent, n, big, name) {
    this.n = n; this.g = bicycle(big); this.col = new THREE.InstancedBufferAttribute(new Float32Array(n * 3), 3); this.turn = new THREE.InstancedBufferAttribute(new Float32Array(n * 2), 2); this.g.setAttribute('iCol', this.col); this.g.setAttribute('iTurn', this.turn);
    this.m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .5, metalness: .15 }); this.m.onBeforeCompile = (s) => { s.uniforms.uHub = { value: this.g.userData.hubs.map((h) => new THREE.Vector3(...h)) }; s.vertexShader = s.vertexShader.replace(anchor('#include <common>'), FRAME_V).replace(anchor('#include <beginnormal_vertex>'), '#include <beginnormal_vertex>\nobjectNormal = bfTurn(objectNormal, 0.);').replace(anchor('#include <begin_vertex>'), 'vec3 transformed = bfTurn(position, 1.);').replace(anchor('#include <color_vertex>'), '#include <color_vertex>\nvColor.rgb *= mix(vec3(1.), iCol, aMask.x);'); }; this.m.customProgramCacheKey = () => 'relay-bike';
    this.mesh = new THREE.InstancedMesh(this.g, this.m, n); this.mesh.name = name; this.mesh.frustumCulled = false; this.mesh.count = 0; this.mesh.castShadow = false; parent.add(this.mesh); this.k = 0; this.M = new THREE.Matrix4(); this.q = new THREE.Quaternion(); this.e = new THREE.Euler(0, 0, 0, 'YXZ'); this.p = new THREE.Vector3(); this.s = new THREE.Vector3();
  }
  begin() { this.k = 0; }
  add(x, y, z, yaw, size, color, roll, crank, wheel) { if (this.k >= this.n) return; const i = this.k++; this.e.set(0, yaw, roll); this.mesh.setMatrixAt(i, this.M.compose(this.p.set(x, y, z), this.q.setFromEuler(this.e), this.s.setScalar(size))); this.col.setXYZ(i, color.r, color.g, color.b); this.turn.setXY(i, wheel, crank); }
  end() { this.mesh.count = this.k; this.mesh.visible = this.k > 0; if (!this.k) return; this.mesh.instanceMatrix.needsUpdate = true; this.col.needsUpdate = this.turn.needsUpdate = true; }
  dispose() { this.g.dispose(); this.m.dispose(); this.mesh.dispose(); }
}
const PAINT = ['#b3261e', '#d9a21c', '#1f5fa8', '#2f7a44', '#c8571a', '#6b3a8a', '#d8d4c8', '#23262b'].map((c) => new THREE.Color(c));
const LOOK = { shirts: ['#8f2f26', '#b98a2e', '#2f4f7a', '#3f6a44', '#5a4436', '#8a4a2a', '#3a3f48', '#6a2f44', '#b9b2a0', '#2a5f66', '#a83a30', '#4a6a8a', '#26304a', '#7a7f88', '#54603a'], pants: ['#2c3a55', '#3a2f28', '#4a4f58', '#5a4630', '#23262c', '#6a5a40'], sleeves: 1, skirts: .1, jackets: .72, hoodies: .16, beanies: .5, caps: .12, packs: 0 };

export class Relay {
  constructor(parent, cfg, { frameAt, uTime, low = false, quality = 'high', at, others = () => 0 }) {
    Object.assign(this, { cfg, frameAt, at, others, low }); this.group = new THREE.Group(); this.group.name = 'Relay company'; parent.add(this.group); this.people = new THREE.Group(); this.people.name = 'Relay: its people'; this.group.add(this.people);
    const cap = this.cap = low ? 46 : quality === 'balanced' ? 100 : 200; this.k = low ? .42 : quality === 'balanced' ? .55 : 1; this.near = { value: new THREE.Vector4(0, 0, 0, 150) }; this.reach = low ? 95 : 150;
    this.crowd = new Crowd(this.people, { uTime, name: 'Relay', capacity: cap, nearM: low ? 9 : 22, farM: low ? 26 : 52, nearCapacity: Math.ceil(cap * .5), shadows: !low, cloth: !low, card: { near: this.near, ease: { value: new THREE.Vector2(-2, -1) } } });
    this.bikes = new Bikes(this.people, Math.ceil(cap * .6), false, 'Relay bicycles'); this.big = cfg.first ? new Bikes(this.people, 1, true, 'The big bicycle') : null;
    this.R = randomSequence(cfg.seed ?? 1976); this.list = []; this.t = 0; this.s = null; this.v0 = 0; this.race = 0; this.owe = 0; this.ahead = cfg.aheadM ?? 46;
    if (cfg.first) { const f = cfg.first, c = (h) => new THREE.Color(h); this.kid = { first: true, bike: true, big: true, side: Math.sign(f.lat ?? -1), lane: Math.abs(f.lat ?? 2.3), lead: f.lead ?? 7, most: 14, phi: 0, roll: 0, turn: 0, seed: .37, look: { h: f.h ?? .68, g: .95, kid: true, bits: FIT.JACKET | FIT.SLEEVES | FIT.LONG_PANTS | FIT.BEANIE, hair: 0, hat: 'beanie', accent: c(f.hat || '#c8201c'), shirt: c(f.coat || '#3d5a86'), pants: c(f.legs || '#4a3a2c'), skin: c(f.skin || '#83543a'), forced: true, styled: true }, paint: c('#7f8a92'), state: 'off', v: 0, m: 0, lat: 0 }; }
  }
  _look(m) { const kid = this.R() < tableAt(this.cfg.kids || [[0, .6]], m); return randomLook(this.R, { ...LOOK, ...this.cfg.look, kids: kid ? 1 : 0 }); }
  /** someone new, at metre m, waiting at the kerb or (run) already on his way */
  _new(m, run, s) {
    const { R, cfg } = this, side = this._shut(m, 1) ? -1 : this._shut(m, -1) ? 1 : R() < .5 ? -1 : 1, a = tableAt(cfg.lat, m, 1), b = tableAt(cfg.lat, m, 2), bike = R() < tableAt(cfg.bikes || [[0, .3]], m), look = this._look(m), n = Math.max(1, Math.floor((b - a) / .82) + 1), i = bike || n < 2 ? 0 : 1 + Math.floor(Math.pow(R(), .85) * (n - 1)) % (n - 1), lead = -1.5 + (this.ahead + 1.5) * Math.pow(R(), 1.15);
    const r = { m, side, i: i || (this.kid && side === this.kid.side && this._stretch(s) && !bike ? 1 : i), bike, look, v: run ? this.v0 : 0, lead: bike ? Math.max(2, lead * .8) : lead, most: bike ? 13.5 : look.kid ? 5.0 + R() * .7 : 5.8 + R() * 1.1, state: run ? 'run' : 'wait', phi: R(), seed: R(), left: (bike ? 420 : 170) + R() * (bike ? 900 : 260), out: 1 + R() * 1.7, paint: PAINT[Math.floor(R() * PAINT.length)], roll: 0, turn: 0, yaw: null }; if (run) r.left *= R();
    if (cfg.endM) r.goal = cfg.endM + 9 - 27 * Math.pow(R(), 1.1); r.lane = a + r.i * .82 + (R() - .5) * .3; r.lat = run ? r.lane : this._kerb(m, r); return r;
  }
  _seed(s) {      // (after a jump: the company as it would be here)
    const n = Math.min(this.cap - 2, Math.round(tableAt(this.cfg.count, s) * this.k)); for (const q of this._spots || []) q.taken = false; this.list = []; for (let i = 0; i < n; i++) { const r = this._new(s, true, s); r.m = s + r.lead; if (r.m > (this.cfg.toM ?? 1e9) + 30) continue; if (!this.list.some((q) => q.side === r.side && Math.abs(q.lane - r.lane) < .7 && Math.abs(q.m - r.m) < (q.bike || r.bike ? 1.9 : 1.1))) this.list.push(r); else if (r.try !== 1 && i < n * 3) { r.try = 1; } }
    const K = this.kid; if (K) { const on = this._stretch(s); K.state = on ? 'run' : 'off'; K.m = s + K.lead; K.lat = K.lane; K.v = this.v0; }
  }
  /** where someone waits, and where he stands after: on the pavement, or before the parked cars where the run is well inside the kerb */
  _kerb(m, r) { const h = tableAt(this.cfg.half, m), o = tableAt(this.cfg.lat, m, 2); return o < h - 1.5 ? o + .15 + .25 * (r.out || 1) : h + (r.out || 1.2); }
  /** a place of his own round the end, the nearest that is still free */
  _place(x, z) { const S = cfgSpots(this); let b = null, bd = 1e9; for (const q of S) { if (q.taken) continue; const d = Math.hypot(q[0] - x, q[1] - z) + q.rank * .5; if (d < bd) { bd = d; b = q; } } if (!b) return null; b.taken = true; return { spot: b }; }
  _shut(m, side) { return !!this.cfg.clear?.some(([a, b, q]) => q === side && m > a - 30 && m < b + 10); }
  _stretch(s) { return (this.cfg.first?.stretches || []).find(([a, b]) => s > a - 60 && s < b); }
  /** the first child: waits at the start of each of his stretches, rides along, and turns off at its end */
  _kid(s, dt) {
    const K = this.kid; if (!K) return; const q = this._stretch(s); if (K.state === 'off') { if (!q) return; K.state = 'wait'; K.m = Math.max(q[0] + 8, s + 30); K.v = 0; K.lat = tableAt(this.cfg.half, K.m) - .5; K.q = q; } if (K.state === 'wait' && K.m - s < K.lead + 5 + this.v0 * 1.6) K.state = 'run'; if (K.state === 'run' && K.q && s > K.q[1]) K.state = 'drop'; if (K.state === 'run' && !K.q) K.q = q; if (K.state !== 'wait' && K.m < s - 12) { K.state = 'off'; K.q = null; }
  }
  tick(dt, camera) {
    const cam = camera?.position || camera, s = this.at?.(); if (!cam || s == null) return; dt = Math.min(.1, dt || 0); this.t += dt; const { cfg } = this, was = this.s; this.s = s;
    if (was == null || Math.abs(s - was) > 40) { this.v0 = this.v0 || 7; this._seed(s); this.v0 = was == null ? 6 : this.v0; for (const r of this.list) r.v = Math.min(r.most, this.v0); } else if (dt > 0) this.v0 += (cl((s - was) / dt, 0, 25) - this.v0) * (1 - Math.exp(-dt * 2.2));
    const v0 = this.v0, slip = was == null || dt <= 0 || Math.abs(s - was) > 40 ? 0 : cl(s - was - v0 * dt, -.6, .6); this.race += ((this.others() > 0 ? 1 : 0) - this.race) * (1 - Math.exp(-dt * .8)); this._kid(s, dt);
    // who is needed: the next wait at the kerb ahead, out of the crowd's reach
    let on = 0; for (const r of this.list) if (r.state !== 'drop') on++; const want = Math.min(this.cap - 2, Math.round(tableAt(cfg.count, s + 40) * this.k)), last = cfg.toM ?? 1e9;
    this.owe = Math.min(6, this.owe + Math.max(0, want - on) * dt * (.25 + v0 * .09)); while (this.owe >= 1 && this.list.length < this.cap - 1) { this.owe--; const m = s + 62 + 40 * this.R(); if (m > last) break; this.list.push(this._new(m, false, s)); }
    if (on > want + 6 && this.R() < dt * 1.5) { const r = this.list[Math.floor(this.R() * this.list.length)]; if (r?.state === 'run') r.state = 'drop'; }
    // each in his lane: who is ahead of whom
    const L = this._by ||= new Map(); for (const a of L.values()) a.length = 0; const all = this._all ||= []; all.length = 0; for (const r of this.list) all.push(r); if (this.kid && this.kid.state !== 'off') all.push(this.kid);
    for (const r of all) if (r.state === 'run') { const k = r.side * (1 + Math.round(r.lane / .82)); (L.get(k) || L.set(k, []).get(k)).push(r); } for (const a of L.values()) a.sort((p, q) => q.m - p.m);
    for (const a of L.values()) for (let i = 0; i < a.length; i++) { a[i].front = i && !a[i - 1].first ? a[i - 1] : null; }
    if (cfg.round) this._me = this.frameAt(Math.min(cfg.endM ?? 1e9, s));
    this.near.value.set(cam.x, cam.y, cam.z, this.reach); this.crowd.begin(cam); this.bikes.begin(); this.big?.begin(); const S = cfg.steps, rl = cfg.raceLat ?? 4.4, far = Array.isArray(rl) ? tableAt(rl, s) : rl;
    for (const r of all) {
      if (r.state === 'wait' && !r.first && r.m - s < r.lead + 4 + v0 * 1.7 && r.m < last) r.state = 'run'; r.v = Math.max(0, paceOf(r, s, v0, dt, r.state === 'run' && !r.first ? r.front : null, r.bike ? 1.9 : 1.1)); const step = Math.max(0, r.v * dt + (r.state === 'run' ? slip * Math.min(1, r.v / Math.max(.5, v0)) : 0)); r.m += step;      // (the rider moves in steps of his own clock: who runs with him takes the same steps, or the company trembles against him)
      if (r.state === 'run' && !r.first) { r.left -= step; if ((r.left < 0 && s < last - 90) || (r.m < s - 4 && s < last - 30 && v0 > r.most)) r.state = 'drop'; }
      if (r.state === 'run' && cfg.clear && this._shut(r.m + 12, r.side)) r.state = 'drop';
      const half = tableAt(cfg.half, r.m), inner0 = tableAt(cfg.lat, r.m, 1), gap = r.m - s, inner = cfg.tight && !this.race ? inner0 * (1 - tableAt(cfg.tight, r.m) * Math.max(ease((gap - 5) / 5), ease((-gap - 2.4) / 2)) * .82 * (r.seed < .62 ? 1 : 0)) : inner0, want0 = inner < inner0 - .02 ? inner + (r.lane - inner0) * .55 : r.lane, lane = Math.max(inner, Math.min(want0, tableAt(cfg.lat, r.m, 2))) + (far - inner) * this.race * (r.lane < far ? 1 : .4), to = r.state === 'run' ? lane + .16 * Math.sin(this.t * .5 + r.seed * 20) : r.state === 'drop' ? this._kerb(r.m, r) : r.lat, dl = cl(to - r.lat, -1, 1) * Math.min(1, dt * 1.6) * cl(.25 + r.v * .3, 0, 1); r.lat += dl;
      const mid = tableAt(cfg.mid || [[0, 0]], r.m) * (r.lat < half - .4 ? 1 : 0); r.mid = (r.mid ?? mid) + (mid - (r.mid ?? mid)) * Math.min(1, dt * 2); const E = cfg.endM ?? 1e9, f = this.frameAt(Math.min(E, r.m)), on_ = Math.max(0, r.m - E); if (on_) { f.x += f.fx * on_; f.z += f.fz * on_; } const out = r.side > 0 ? Math.max(r.lat, Math.min(r.lat + r.mid, half - .35)) : r.lat - r.mid, go = cfg.parked ? pastCar(cfg.parked, r.m, r.side, out, half, r.v) - out : 0, lat0 = (out + (r.dodge = r.dodge == null || dt === 0 ? go : r.dodge + (go - r.dodge) * Math.min(1, dt * 5))) * r.side, lat = lat0; let x = f.x + f.rx * lat, z = f.z + f.rz * lat, free = null;
      if (cfg.round && s > cfg.round.fromM - 24 && r.m > cfg.round.fromM - 14 && !r.first) { free = r.free || (r.free = this._place(x, z)); if (free) { free.x ??= x; free.z ??= z; const [gx, gz] = free.spot, ox = gx - free.x, oz = gz - free.z, l = Math.hypot(ox, oz), go = Math.min(l, dt * Math.min(4.2, .6 + l * 1.1)); free.v = dt > 0 ? go / dt : 0; if (l > .02) { free.x += ox / l * go; free.z += oz / l * go; free.yaw = Math.atan2(ox, oz); } x = free.x; z = free.z; } }
      const d = Math.hypot(x - cam.x, z - cam.z); if (d > this.reach) continue; let y = f.y + roadTop(lat) + (cfg.kerbM ?? .15) * ease((r.lat - half + .25) / .3);
      if (S && r.m > S.fromM - 26 && r.lat > (S.ramp ?? 2)) { const h = S.y0 + stepAt(S, r.m + .1) + .02; r.y = r.y == null || dt === 0 ? h : r.y + (h - r.y) * Math.min(1, dt * 14); y = r.y; }
      if (free) { const gy = free.spot[2]; free.y ??= y; free.y += (gy - free.y) * Math.min(1, dt * (l_(free) < 6 ? 5 : 1.2)); y = free.y; }
      const along = Math.atan2(f.fx, f.fz), drift = dt > 0 ? Math.atan2(dl / dt * r.side, Math.max(1.2, r.v)) : 0, toRider = Math.atan2(-f.rx * r.side - f.fx * .55, -f.rz * r.side - f.fz * .55), wantYaw = free ? (free.v > .7 ? free.yaw : Math.atan2(this._me.x - x, this._me.z - z)) : r.v > .5 ? along - cl(drift, -.6, .6) * (r.v > .5 ? 1 : 0) : r.bike ? along : toRider; r.yaw ??= wantYaw; const dy = Math.atan2(Math.sin(wantYaw - r.yaw), Math.cos(wantYaw - r.yaw)); r.yaw += dy * Math.min(1, dt * 6);
      const h = r.look.h;
      if (r.bike && !(free && free.v < 3)) {
        const loops = Math.min(1.75, r.v / (5.34 * h)); r.phi = (r.phi + loops * dt) % 1; r.wheel = ((r.wheel || 0) + step / ((r.big ? .40 : .285) * h)) % 6.28318; const up = r.big || r.seed > .7, roll = (up ? .07 : .02) * Math.sin(r.phi * 6.28318) * cl(r.v / 3) - (r.v < .4 ? .10 * r.side : 0); r.roll += (roll - r.roll) * Math.min(1, dt * 9);
        if (!inView.sees(x, y + .9, z, 1.6)) continue; this.crowd.add(r.look, x, y, z, r.yaw, up ? CLIP['cycle-stand'] : CLIP.cycle, r.phi, 0, r.roll); (r.big ? this.big : this.bikes).add(x, y, z, r.yaw, h, r.paint, r.roll, r.phi * 6.28318, r.wheel);
      } else {
        const rv = free ? free.v : r.v, clip = rv > 1.9 ? CLIP.jog : rv > .35 ? CLIP.walk : r.state === 'wait' ? (r.seed < .5 ? CLIP.wave : CLIP.cheer) : r.seed < .35 ? CLIP.clap : r.seed < .5 ? CLIP.wave : CLIP.cheer, M = CLIP_META[clip], rate = M.stride ? Math.min(2.15, rv / (M.stride * cl(h, .62, 1.05))) : 1 / M.seconds; r.phi = (r.phi + rate * dt) % 1; if (!M.stride && r.look.kid && r.state !== 'wait') y += .15 * Math.abs(Math.sin(this.t * 5.2 + r.seed * 9));
        this.crowd.add(r.look, x, y, z, r.yaw, clip, r.phi, 0);
      }
    }
    this.crowd.end(); this.bikes.end(); this.big?.end(); for (let i = this.list.length - 1; i >= 0; i--) { const r = this.list[i]; if (r.m < s - (s > last - 60 ? 60 : 13) || r.m > s + 150) { if (r.free) r.free.spot.taken = false; this.list.splice(i, 1); } }
  }
  dispose() { this.crowd.dispose(); this.bikes.dispose(); this.big?.dispose(); this.group.removeFromParent(); }
}
