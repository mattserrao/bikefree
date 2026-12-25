// Cliffs and towers of columnar rock, as cooled lava leaves it: columns of every width that lean together in groups, split, break off slanting at all heights, with clefts between them, rubble and fallen drums at the foot. Never a row of equal pipes, never courses of blocks. [hellsgate treatment, 25 Dec 2026]
//
//   scene "columnRock": { "walls": [{ "line": [[lat, lon, how high the rock stands there], …] along the wall's foot, the rock on the RIGHT hand of whoever walks it, "seed", "clefts": metres between two clefts, 90; "row": 0–1 how much broken ground lies at its foot, 1; "rough": 0–1 how torn: thick and thin columns, broken off at every height, ledges, leaning groups, 0 }],
//     "towers": [{ "at": [lat, lon], "highM", "wideM": its longer way across, "deepM": the shorter one, "turnDeg": how it stands (compass, the longer way), "tops": [[along −1…1, across −1…1, 0–1 of its height, 0–1 how broad], …] its summits, "seed" }],
//     "stones": [[lat, lon, radius in metres], …] loose blocks of the same rock lying about, each with a few splinters beside it;
//     "color", "color2": its two reds, "fresh": where it broke lately, "stain": the dark of old water, "dust": what lies on its foot, "grass": on its back, "reachM": drawn so far off, 3200, "phone": its paint's share of brightness on the phone renderer, .1 }
//   const C = new ColumnRock(parent, cfg, { heightAt, toLocal, low, gain: how much brighter it is painted (a renderer without a stone skin of its own) })      C.group · C.tick(dt, camera) · C.dispose()
// The land behind a wall is raised beforehand to about its height (example: tools/hellsgate/ground.py, which reads the same lines). One draw per 150 m of wall and per tower. The engine's skin for it: js/engine/column-skin.js.
import * as THREE from '../../../../vendor/three.js';
import { wave } from './bedrock.js';
import { randomSequence } from '../core/random.js';

const mix = (a, b, t) => a + (b - a) * t, ss = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };

/** a line walked in steps of `step` metres, its corners rounded: [{ x, z, h, u: metres along, fx, fz: the way out of the rock }]        pure */
export function wallPath(pts, step = 1, round = 9) {
  const out = []; let u = 0; for (let i = 0; i + 1 < pts.length; i++) { const [ax, az, ah] = pts[i], [bx, bz, bh] = pts[i + 1], d = Math.hypot(bx - ax, bz - az), n = Math.max(1, Math.round(d / step)); for (let k = 0; k < n; k++) out.push([mix(ax, bx, k / n), mix(az, bz, k / n), mix(ah, bh, k / n)]); } out.push(pts.at(-1).slice());
  const w = Math.round(round / step), S = out.map((_, i) => { const r = Math.min(w, i, out.length - 1 - i); let x = 0, z = 0, h = 0; for (let k = i - r; k <= i + r; k++) { x += out[k][0]; z += out[k][1]; h += out[k][2]; } const n = 2 * r + 1; return [x / n, z / n, h / n]; });
  return S.map(([x, z, h], i) => { const a = S[Math.max(0, i - 3)], b = S[Math.min(S.length - 1, i + 3)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; if (i) u += Math.hypot(x - S[i - 1][0], z - S[i - 1][1]); return { x, z, h, u, i, fx: (b[1] - a[1]) / l, fz: -(b[0] - a[0]) / l }; });
}
/** what a wall is like u metres along: back: how far it stands back (buttress − , alcove +), k: 0–1 of its height, cleft: 0–1 in a cleft, lean: how its columns lean along it, tone        pure */
export function wallShape(u, seed = 0, clefts = 90) {
  const n = Math.floor(u / clefts), one = (i) => { const c = (i + .5 + .32 * wave(i * 1.7, seed + 3)) * clefts, w = 5 + 3.5 * (wave(i * 2.3, seed + 4) + 1); return 1 - ss(w * .35, w, Math.abs(u - c)); }, cleft = Math.max(one(n - 1), one(n), one(n + 1));
  return { back: 3.4 * wave(u / 33, seed) + 1.9 * wave(u / 12, seed + 1) + 7.5 * cleft, k: (.86 + .13 * wave(u / 52, seed + 5) + .08 * wave(u / 19, seed + 6)) * (1 - .30 * cleft), cleft, lean: .13 * wave(u / 44, seed + 7), tone: wave(u / 70, seed + 8) };
}

class Stone {
  constructor() { this.p = []; this.c = []; }
  tri(a, b, c, ca, cb, cc) { this.p.push(...a, ...b, ...c); this.c.push(...ca, ...cb, ...cc); }
  quad(a, b, c, d, ca, cb, cc, cd) { this.tri(a, b, c, ca, cb, cc); this.tri(a, c, d, ca, cc, cd); }
  mesh(name, mat) { if (!this.p.length) return null; const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(this.c, 3)); g.computeVertexNormals(); g.computeBoundingSphere(); const m = new THREE.Mesh(g, mat); m.name = name; m.castShadow = m.receiveShadow = true; m.userData.bake = false; m.userData.engS = 1; return m; }
}

/** One column: o { x, z, y0 (its foot), H (its height over y0), r, face: [fx, fz] the side that is seen (none: all round), lean: [lx, lz] m per m, jointM, paint(t 0–1 up, side) → [r, g, b], top: colour of its broken end, sink } */
function column(B, R, o, low) {
  const n = low ? 5 : R() < .5 ? 7 : 6, a0 = R() * 6.283, A = Array.from({ length: n }, (_, i) => a0 + (i + (R() - .5) * .55) / n * 6.283), K = A.map(() => .80 + .36 * R()), rings = [], step = o.jointM ?? 8, slope = [(R() - .5) * 1.1 + (o.face ? -o.face[0] * .35 : 0), (R() - .5) * 1.1 + (o.face ? -o.face[1] * .35 : 0)];
  let y = -(o.sink ?? 3), r = 1.08, dx = 0, dz = 0; const end = o.H, seam = new Set(); rings.push([y, r, dx, dz]);
  while (y < end - step * .55) {
    y = Math.min(end - .8, y + step * (.55 + .95 * R())); if (y > end - 2.2) break; rings.push([y, r, dx, dz]);
    if (R() < .8) { r = Math.max(.70, Math.min(1.12, r * (.86 + .21 * R()))); dx += (R() - .5) * .34 * o.r; dz += (R() - .5) * .34 * o.r; seam.add(rings.length - 1); rings.push([y + .14 + .3 * R(), r, dx, dz]); }      // (a joint: what stands on it has shifted a little)
  }
  const at = ([h, k, ex, ez], i, up = 0) => { const q = o.r * k * K[i] * (1 - .10 * Math.max(0, h) / Math.max(8, end)), px = Math.cos(A[i]) * q, pz = Math.sin(A[i]) * q, yy = h + up; return [o.x + ex + px + o.lean[0] * yy, o.y0 + yy, o.z + ez + pz + o.lean[1] * yy]; };
  const last = [end, r * .97, dx, dz], tilt = (i) => Math.max(-1.6, Math.min(1.6, (Math.cos(A[i]) * slope[0] + Math.sin(A[i]) * slope[1]) * o.r)), seen = (i) => { if (!o.face) return true; const m = (A[i] + (i + 1 < n ? A[i + 1] : A[0] + 6.283)) / 2; return Math.cos(m) * o.face[0] + Math.sin(m) * o.face[1] > -.32; };
  for (let i = 0; i < n; i++) {
    if (!seen(i)) continue; const j = (i + 1) % n;
    for (let k = 0; k < rings.length; k++) {
      const p = rings[k], q = rings[k + 1] || last, top = !rings[k + 1], ta = Math.max(0, p[0]) / end, tb = q[0] / end, s = seam.has(k), dark = (c) => c.map((v) => v * .42), ca = s ? dark(o.paint(ta, i)) : o.paint(ta, i), cb = o.paint(tb, i); B.quad(at(p, i), at(q, i, top ? tilt(i) : 0), at(q, j, top ? tilt(j) : 0), at(p, j), ca, cb, cb, ca);
    }
  }
  // its broken end: a slanting face with the corners knocked off
  const e = Array.from({ length: n }, (_, i) => at(last, i, tilt(i))), m = [0, 0, 0]; for (const q of e) for (let i = 0; i < 3; i++) m[i] += q[i] / n; const up = o.r * (.12 + .3 * R()), in_ = e.map((q) => [mix(q[0], m[0], .36), mix(q[1], m[1], .36) + up, mix(q[2], m[2], .36)]), mid = [m[0], m[1] + up * 1.15, m[2]], edge = o.paint(1, 0);
  for (let i = 0; i < n; i++) { const j = (i + 1) % n; B.quad(e[i], in_[i], in_[j], e[j], edge, o.top, o.top, edge); B.tri(in_[i], mid, in_[j], o.top, o.top, o.top); }
}
/** a drum of a fallen column, or a block, lying as it fell */
function fallen(B, R, x, y, z, long, r, colA, colB) {
  const n = 5, yaw = R() * 6.283, roll = R() * 6.283, dip = (R() - .5) * .7, d = [Math.cos(yaw) * Math.cos(dip), Math.sin(dip), Math.sin(yaw) * Math.cos(dip)], s = [-Math.sin(yaw), 0, Math.cos(yaw)], t = [-d[1] * s[2], d[0] * s[2] - d[2] * s[0], d[1] * s[0]], cut = [(R() - .5) * .7, (R() - .5) * .7], K = Array.from({ length: n }, () => .82 + .34 * R());
  const ring = (e, q) => K.map((k, i) => { const a = roll + i / n * 6.283, c = Math.cos(a) * r * k, v = Math.sin(a) * r * k, l = e * long / 2 + c * q; return [x + d[0] * l + s[0] * c + t[0] * v, y + d[1] * l + t[1] * v, z + d[2] * l + s[2] * c + t[2] * v]; }), P = ring(-1, cut[0]), Q = ring(1, cut[1]), mid = (W) => W.reduce((m, p) => [m[0] + p[0] / n, m[1] + p[1] / n, m[2] + p[2] / n], [0, 0, 0]), a = mid(P), b = mid(Q);
  for (let i = 0; i < n; i++) { const j = (i + 1) % n, c = i % 2 ? colA : colB; B.quad(P[i], P[j], Q[j], Q[i], c, c, c, c); B.tri(P[j], P[i], a, colA, colA, colA); B.tri(Q[i], Q[j], b, colB, colB, colB); }
}

/** a boulder: a ball cut flat on many sides, its edges a little worn, settled into the ground */
const BALL = {}; const ball = (d) => { if (BALL[d]) return BALL[d]; const p = new THREE.IcosahedronGeometry(1, d).getAttribute('position'); return BALL[d] = Array.from({ length: p.count }, (_, i) => [p.getX(i), p.getY(i), p.getZ(i)]); };
function boulder(B, R, x, y, z, r, col, detail) {
  const cuts = Array.from({ length: 13 }, () => { const a = R() * 6.283, h = R() * 2 - 1, s = Math.sqrt(1 - h * h); return [Math.cos(a) * s, h, Math.sin(a) * s, .62 + .30 * R()]; }), sx = .85 + .45 * R(), sy = .62 + .25 * R(), yaw = R() * 6.283, c = Math.cos(yaw), s = Math.sin(yaw), V = ball(detail);
  const at = (v) => { let q = 1.02; for (const [a, b, d, h] of cuts) { const k = v[0] * a + v[1] * b + v[2] * d; if (k > .05) q = Math.min(q, h / k); } const X = v[0] * q * r * sx, Z = v[2] * q * r; return [x + X * c - Z * s, y + v[1] * q * r * sy, z + X * s + Z * c]; }, paint = (p) => { const k = .78 + .30 * ss(-.4, .8, (p[1] - y) / r); return [col[0] * k, col[1] * k, col[2] * k]; };
  for (let i = 0; i < V.length; i += 3) { const p = at(V[i]), q = at(V[i + 1]), o = at(V[i + 2]); B.tri(p, q, o, paint(p), paint(q), paint(o)); }
}

export class ColumnRock {
  constructor(parent, cfg, { heightAt, toLocal, low = false, gain = 1 }) {
    this.cfg = cfg; this.low = low; this.group = new THREE.Group(); this.group.name = 'Column rock'; parent.add(this.group); this.mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .9, metalness: 0 });
    const dim = gain > 1 ? gain * (cfg.phone ?? .1) : 1, C = (h, d) => new THREE.Color(h || d).multiplyScalar(dim); this.C = { a: C(cfg.color, '#8f4a30'), b: C(cfg.color2, '#a9714c'), fresh: C(cfg.fresh, '#c27a48'), stain: C(cfg.stain, '#3f2b25'), dust: C(cfg.dust, '#a5724c'), grass: C(cfg.grass, '#8f7a3c') };
    const lay = (la, lo) => { const p = toLocal(la, lo); return [p.x, p.z]; };
    (cfg.walls || []).forEach((w, i) => this._wall({ ...w, pts: w.line.map(([la, lo, h]) => [...lay(la, lo), h]) }, i, heightAt)); (cfg.towers || []).forEach((t, i) => this._tower({ ...t, p: lay(...t.at) }, i, heightAt));
    if (cfg.stones?.length) { const R = randomSequence(8311), S = this.C, by = 9; for (let i = 0; i < cfg.stones.length; i += by) { const B = new Stone(); for (const [la, lo, r] of cfg.stones.slice(i, i + by)) { const [x, z] = lay(la, lo); for (let k = 0; k < (low ? 2 : 6); k++) { const a = R() * 6.283, d = k ? r * (.75 + 1.5 * R()) : 0, q = k ? r * (.16 + .42 * R() * R()) : r, X = x + Math.cos(a) * d, Z = z + Math.sin(a) * d, c = S.a.clone().lerp(S.b, R()).multiplyScalar(.80 + .36 * R()), e = c.clone().multiplyScalar(1.10); if (k % 3 === 2) fallen(B, R, X, heightAt(X, Z) + q * .28, Z, q * (1.3 + 1.1 * R()), q, [c.r, c.g, c.b], [e.r, e.g, e.b]); else boulder(B, R, X, heightAt(X, Z) + q * .30, Z, q, [c.r, c.g, c.b], low ? 1 : k ? 1 : 3); } } this._add(B, `Column rock stones ${i / by}`); } }
  }
  _add(B, name) { const m = B.mesh(name, this.mat); if (m) this.group.add(m); }
  /** a column's paint: one tone of its own, darker sides, water stains from the top, dust at the foot */
  _paint(R, warm, tall) {
    const C = this.C, c = C.a.clone().lerp(C.b, Math.max(0, Math.min(1, .45 + .42 * warm + (R() - .5) * .7))); if (R() < .07) c.lerp(C.fresh, .55); const tone = .74 + .42 * R(), run = R() < .42 ? .30 + .45 * R() : 0, long = .25 + .7 * R(), S = [0, 1, 2, 3, 4, 5].map(() => .90 + .18 * R()), o = c.clone();
    return (t, i) => { o.copy(c).multiplyScalar(tone * S[i % 6]); if (run) o.lerp(C.stain, run * ss(1 - long, 1, t)); o.lerp(C.dust, .45 * ss(5, 0, t * tall)); return [o.r, o.g, o.b]; };
  }
  _wall(w, at, heightAt) {
    const low = this.low, P = wallPath(w.pts), end = P.at(-1).u, seed = w.seed ?? at * 13 + 5, clefts = w.clefts ?? 90, R = randomSequence(6101 + seed), C = this.C, PIECE = 150, B = new Map(), into = (u) => { const k = Math.floor(u / PIECE); return B.get(k) || B.set(k, new Stone()).get(k); };
    const spot = (u) => P[Math.max(0, Math.min(P.length - 1, Math.round(u / end * (P.length - 1))))], foot = P.map((p) => heightAt(p.x, p.z)), even = foot.map((_, i) => { let s = 0, n = 0; for (let k = Math.max(0, i - 12); k <= Math.min(foot.length - 1, i + 12); k += 3) { s += foot[k]; n++; } return s / n; }), base = (p) => even[p.i];
    const rough = w.rough ?? 0, rows = low ? [[0, .95, 1.5], [5.5, 1.0, 1.8]] : [[0, .95, 1], [4.4, .98, 1.15], [9.2, 1.06, 1.5]];
    for (const [back, hk, wide] of rows) {
      let u = 0, big = 0, G = null; while (u < end) {
        if (big <= 0) { big = back === 0 ? 2 + Math.floor(R() * 8) : 5 + Math.floor(R() * 11); G = { n: big, out: (R() - .5) * 3.6, k: back === 0 ? .38 + .56 * R() : .80 + .25 * R(), fall: (R() - .5) * (back === 0 ? .5 : .16) }; } if (rough && back === 0 && big === G.n) { G.out += rough * (R() - .35) * 5; G.k *= 1 - rough * .45 * R() * R(); } const slim = wave(u / 23, seed + 11 + back) < -.9 * rough, r = (slim ? .85 + .75 * R() : 1.35 + (1.75 + 2.1 * rough) * R() * R()) * wide, p = spot(u + r * .8), S = wallShape(p.u, seed, clefts), H0 = p.h * S.k * hk * G.k * (1 + G.fall * (big / G.n - .5)); u += r * (1.50 + .22 * R()); big--;
        if (H0 < 4.5 || (H0 < 9 && R() < .55 - H0 * .05)) continue; const broke = R() < (back ? .05 + .10 * rough : .16 + .26 * rough) ? .5 - .18 * rough + (.4 + .18 * rough) * R() : 1, H = Math.max(1.2, H0 * broke * (back === 0 ? .93 + .13 * R() : .975 + .05 * R())), d = -(S.back + back + G.out + (R() - .5) * 1.7), x = p.x + p.fx * d, z = p.z + p.fz * d, in_ = .055 + .05 * R(), side = S.lean * (1 + rough) + (R() - .5) * (.035 + .06 * rough), t = [-p.fz, p.fx], y0 = base(p), top = C.b.clone().lerp(C.dust, .4).lerp(C.grass, back ? .35 * R() : .12).multiplyScalar(1.02);
        column(into(p.u), R, { x, z, y0, H, r, face: [p.fx, p.fz], lean: [-p.fx * in_ + t[0] * side, -p.fz * in_ + t[1] * side], jointM: 4 + 7 * R(), paint: this._paint(R, S.tone, H), top: [top.r, top.g, top.b], sink: 4 }, low);
      }
    }
    // broken ground at its foot: a slope of rubble that climbs into the clefts, drums and blocks lying on it
    const st = low ? 5 : 2.5, N = Math.floor(end / st), row = w.row ?? 1, sec = (i) => {
      const p = spot(i * st), S = wallShape(p.u, seed, clefts), k = Math.min(1, p.h / 14) * row * (.55 + .30 * wave(p.u / 21, seed + 20) + .45 * S.cleft), y = base(p), g = (l) => heightAt(p.x + p.fx * l, p.z + p.fz * l); return [[10.5, -.5], [7.5, .15 + .9 * k], [3.8, .5 + 2.9 * k], [0, 1.0 + 5.4 * k], [-5 - S.back, 1.6 + 8.0 * k]].map(([l, up], j) => { const j2 = j && j < 4 ? .7 * wave(p.u / 2.3 + j * 7, seed + 21) + .5 * wave(p.u / 6.1 + j * 3, seed + 22) : 0; return [p.x + p.fx * (l + j2), j ? Math.max(g(l), y - 1 * (l > 5)) * (l > 3 ? 1 : 0) + (l > 3 ? 0 : y) + up + j2 * .8 : g(l) + up, p.z + p.fz * (l + j2)]; });
    };
    let was = null; for (let i = 0; i <= N; i++) { const now = spot(i * st).h > 1.6 ? sec(i) : null; if (was && now) { const Bk = into(i * st), tone = (j) => { const c = C.dust.clone().lerp(C.a, .25 + .35 * R()).multiplyScalar((.72 + .30 * R()) * (1 - .06 * j)); return [c.r, c.g, c.b]; }; for (let j = 0; j < 4; j++) { const a = tone(j), b = tone(j); Bk.quad(was[j], was[j + 1], now[j + 1], now[j], a, b, b, a); } } was = now; }
    const blocks = Math.round(end / (low ? 6 : 1.0) * row); for (let i = 0; i < blocks; i++) {
      const p = spot(R() * end), S = wallShape(p.u, seed, clefts); if (p.h < 6) continue; const big = R() ** 3, l = 9.5 * R() ** 1.3 - 1, r = .22 + 1.35 * big, x = p.x + p.fx * l, z = p.z + p.fz * l, k = Math.min(1, p.h / 14) * row * (.55 + .30 * wave(p.u / 21, seed + 20) + .45 * S.cleft), y = l > 3 ? heightAt(x, z) + mix(.2, .5 + 2.9 * k, ss(9, 3.8, l)) : base(p) + mix(1 + 5.4 * k, .5 + 2.9 * k, l / 3.8), ca = C.a.clone().lerp(C.b, R()).multiplyScalar(.74 + .4 * R()), cb = ca.clone().multiplyScalar(1.12);
      fallen(into(p.u), R, x, y + r * .32, z, r * (1.6 + 2.6 * R()), r, [ca.r, ca.g, ca.b], [cb.r, cb.g, cb.b]);
    }
    // over its edge: turf and broken rock back to where the land takes over
    was = null; for (let i = 0; i <= N; i++) { const p = spot(i * st), S = wallShape(p.u, seed, clefts), y = base(p) + p.h * S.k * .86, now = p.h > 1.6 ? [low ? 7 : 11.5, 15, 20, 27, 36].map((l, j) => { const x = p.x - p.fx * (l + S.back * .7), z = p.z - p.fz * (l + S.back * .7), g = heightAt(x, z); return [x, j === 4 ? g - 1 : Math.max(g + .15 - .12 * j, Math.min(j ? g + 2.2 : 1e9, y + .06 * l + .5 * wave(p.u / 5 + j * 3, seed + 25))), z]; }) : null;
      if (was && now) { const Bk = into(i * st), tone = () => { const c = C.grass.clone().lerp(C.dust, .3 * R()).multiplyScalar(.85 + .25 * R()); return [c.r, c.g, c.b]; }; for (let j = 0; j < 4; j++) { const a = tone(), b = tone(); Bk.quad(was[j], was[j + 1], now[j + 1], now[j], a, b, b, a); } } was = now; }
    for (const [k, q] of B) this._add(q, `Column rock wall ${at} ${k}`);
  }
  _tower(t, at, heightAt) {
    const low = this.low, seed = t.seed ?? 40 + at * 7, R = randomSequence(7207 + seed), C = this.C, B = new Stone(), [cx, cz] = t.p, a = t.wideM / 2, b = (t.deepM ?? t.wideM) / 2, q = (t.turnDeg ?? 0) * Math.PI / 180, ux = Math.sin(q), uz = -Math.cos(q), vx = -uz, vz = ux, tops = t.tops || [[0, 0, 1, .6]]; let y0 = 1e9; for (let i = 0; i < 12; i++) { const k = i / 12 * 6.283, l = Math.cos(k) * a, m = Math.sin(k) * b; y0 = Math.min(y0, heightAt(cx + ux * l + vx * m, cz + uz * l + vz * m)); }
    const high = (l, m) => { let h = 0; for (const [tl, tm, k, wide] of tops) { const d = Math.hypot(l - tl, (m - tm)) / Math.max(.05, wide); h = Math.max(h, k * (1 - .82 * ss(.35, 1.25, d))); } const rim = Math.hypot(l, m); return h * (1 - .45 * ss(.72, 1.05, rim)); };
    const gap = (low ? 4.4 : 2.7), L = []; for (let i = -Math.ceil(a / gap); i <= a / gap; i++) for (let j = -Math.ceil(b / (gap * .87)); j <= b / (gap * .87); j++) { const l = (i + (j & 1 ? .5 : 0) + (R() - .5) * .5) * gap, m = (j + (R() - .5) * .5) * gap * .87, e = Math.hypot(l / a, m / b); if (e > 1.02) continue; L.push([l, m, e]); }
    for (const [l, m, e] of L) {
      const k = high(l / a, m / b) * (.86 + .22 * R()), H = t.highM * k; if (H < 2) continue; const x = cx + ux * l + vx * m, z = cz + uz * l + vz * m, r = gap * (.56 + .34 * R() * R() + .06), twist = .05 * wave(l / 9, seed + 1), tone = .8 * wave(l / 13 + m / 17, seed + 2), top = C.b.clone().lerp(C.dust, .35).multiplyScalar(1.04);
      const lean = [-(ux * l + vx * m) / Math.max(a, 1) * .10 + ux * twist, -(uz * l + vz * m) / Math.max(a, 1) * .10 + uz * twist]; column(B, R, { x: x - lean[0] * -4, z: z - lean[1] * -4, y0, H, r, face: null, lean, jointM: 4.5 + 7 * R(), paint: this._paint(R, tone, H), top: [top.r, top.g, top.b], sink: 5 }, low);
    }
    // rubble heaped round it
    const n = low ? 14 : 30, ring = (k, j) => { const g = k / n * 6.283, w = [.80, 1.10, 1.36, 1.72][j], up = [.17, .085, .03, 0][j] * t.highM * (.75 + .35 * wave(k % n / 2.1, seed + 5)), l = Math.cos(g) * a * w, m = Math.sin(g) * b * w, x = cx + ux * l + vx * m, z = cz + uz * l + vz * m; return [x, j === 3 ? heightAt(x, z) - .8 : Math.max(heightAt(x, z), y0) + up, z]; };
    for (let k = 0; k < n; k++) for (let j = 0; j < 3; j++) { const c = C.dust.clone().lerp(C.a, .25 + .35 * R()).multiplyScalar(.74 + .28 * R()), v = [c.r, c.g, c.b], A = ring(k, j), D = ring(k + 1, j), E = ring(k, j + 1), F = ring(k + 1, j + 1); B.quad(A, D, F, E, v, v, v, v); }
    for (let i = 0; i < (low ? 14 : 70); i++) { const g = R() * 6.283, w = 1.0 + .75 * R() ** 1.4, l = Math.cos(g) * a * w, m = Math.sin(g) * b * w, x = cx + ux * l + vx * m, z = cz + uz * l + vz * m, r = .4 + 1.6 * R() ** 3, up = Math.max(0, (1.72 - w) / .92) ** 1.5 * .15 * t.highM, c = C.a.clone().lerp(C.b, R()).multiplyScalar(.78 + .4 * R()), v = [c.r, c.g, c.b]; fallen(B, R, x, heightAt(x, z) + up + r * .3, z, r * (1.4 + 2.2 * R()), r, v, v); }
    this._add(B, `Column rock tower ${at}`);
  }
  tick(dt, camera) { const c = camera?.position; if (!c) return; const far = this.cfg.reachM ?? 3200; for (const m of this.group.children) { const s = m.geometry.boundingSphere, d = Math.hypot(s.center.x - c.x, s.center.z - c.z) - s.radius; m.visible = d < (/stones/.test(m.name) ? 380 : far); m.castShadow = d < 420; } }
  dispose() { for (const m of this.group.children) m.geometry.dispose(); this.mat.dispose(); this.group.removeFromParent(); }
}
