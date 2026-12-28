// The land, made in the background. This worker builds the route's own landscape (the same heights the houses, walls and
// bridges stand on: toolbox/landscape/real-terrain.js) and hands back tiles 256 m square with 2 m cells: the real shape,
// with gullies, ledges and rough ground worn into it wherever nothing is built, plus sun, sky, shoreline and cover.
import { makeRealCoastLandscape } from '../world/toolbox/landscape/real-terrain.js';
import { makeProjection } from '../world/geo.js';
import { makeRouteIndex } from '../world/toolbox/core/geo.js';
import { bank, kerb, under, narrowAt } from './shoulder.js';
import { bedDrop } from '../world/toolbox/core/road-bank.js';
import { denseRoad } from '../world/toolbox/core/road-align.js';

let L = null, T = null, P = null, sun = [0, 1, 0], seg = null, segY = null, segT = null, segGrid = null, houses = null, crowd = null, city = false, far = null, O = null, sea = -1e9;
const ss = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const F16 = (() => { const f = new Float32Array(1), u = new Uint32Array(f.buffer); return (v) => { f[0] = v; const x = u[0], s = (x >>> 16) & 0x8000, e = ((x >>> 23) & 255) - 112; if (e <= 0) return s; if (e > 30) return s | 0x7bff; return s | (e << 10) | ((x >>> 13) & 1023); }; })();
const hash = (i, j) => { let h = (i * 374761393 + j * 668265263) | 0; h = Math.imul(h ^ (h >>> 13), 1274126177); return h ^ (h >>> 16); };
const vn = (x, y) => { const i = Math.floor(x), j = Math.floor(y), f = x - i, g = y - j, u = f * f * (3 - 2 * f), v = g * g * (3 - 2 * g), H = (a, b) => (hash(a, b) & 65535) / 65535; return (H(i, j) * (1 - u) + H(i + 1, j) * u) * (1 - v) + (H(i, j + 1) * (1 - u) + H(i + 1, j + 1) * u) * v; };
/** Gullies and spurs that run straight down the slope (gx, gz), at wavelength w and finer. → about −1 … 1, spurs up */
const SN = new Float32Array(5121), EX = new Float32Array(2050); for (let i = 0; i < 5121; i++) SN[i] = Math.sin(i / 4096 * 2 * Math.PI); for (let i = 0; i < 2050; i++) EX[i] = Math.exp(-2 * i / 256);   // (sine, and e^−2x to x = 8: this is where a tile's time goes)
function gully(x, z, gx, gz, w, oct) {
  let dx = gz, dz = -gx, a = .5, f = 1 / w, r = 0, hx = 0, hz = 0; const l = Math.hypot(dx, dz) || 1, k = Math.min(1, l * 1.4) / l * 1.5; dx *= k; dz *= k;
  for (let o = 0; o < oct; o++) {
    const X = x * f, Z = z * f, i = Math.floor(X), j = Math.floor(Z), ux = dx + hz * .9, uz = dz - hx * .9; let va = 0, vs = 0, wa = 0;
    for (let b = -1; b < 2; b++) for (let c = -1; c < 2; c++) { const h = hash(i + c, j + b), px = X - i - c - (h & 255) / 512, pz = Z - j - b - ((h >>> 8) & 255) / 512, d = (px * px + pz * pz) * 256; if (d >= 2048) continue; const n = d | 0, e = EX[n] + (EX[n + 1] - EX[n]) * (d - n), m = (px * ux + pz * uz) * 4096, q = Math.floor(m), g = m - q, u = q & 4095; wa += e; va += (SN[u + 1024] + (SN[u + 1025] - SN[u + 1024]) * g) * e; vs -= (SN[u] + (SN[u + 1] - SN[u]) * g) * e; }
    r += (va / wa) * a; hx += (vs * ux / wa) * a; hz += (vs * uz / wa) * a; a *= .46; f *= 2.03;
  }
  return r;
}
const base = (x, z) => { const h = T.at(x, z); if (!far || (x > T.x0 + 300 && x < T.x1 - 300 && z > T.z0 + 300 && z < T.z1 - 300)) return h; const k = Math.min(ss(0, 300, x - T.x0), ss(0, 300, T.x1 - x), ss(0, 300, z - T.z0), ss(0, 300, T.z1 - z)); return h * k + far(x, z) * (1 - k); };
/** The worn-in detail at a place, before the masks: g the slope there. */
function detail(x, z, h, gx, gz, big) {
  const sl = Math.hypot(gx, gz), st = ss(.12, .75, sl), A = O.wear * (1 - .55 * ss(O.snow - 100, O.snow + 150, h)); const k = (3 + 15 * st) * A * ss(.05, .3, sl); let d = k > .01 ? (gully(x, z, gx, gz, 190, big ? 2 : 4) - .22) * k : 0;
  if (!big) { d += (vn(x / 23, z / 23) - .5) * 1.5 * (.35 + st) * O.rough + (vn(x / 7.3, z / 7.3) - .5) * .55 * (.3 + st) * O.rough; }
  if (O.ledge > 0) { const S = O.ledgeM * (1 + .3 * vn(x / 310, z / 310)), y = (h + d) / S + (vn(x / 90, z / 90) - .5) * .8, f = y - Math.floor(y), t = ss(.30, .70, f); d += (t - f) * S * .85 * O.ledge * ss(.45, .95, sl) * (1 - .9 * ss(O.snow - 160, O.snow + 60, h)); }
  return d;
}
function roadSegs(x0, z0, x1, z1, r) { const out = [], C = 64, seen = new Set(); for (let i = Math.floor((x0 - r) / C); i <= Math.floor((x1 + r) / C); i++) for (let j = Math.floor((z0 - r) / C); j <= Math.floor((z1 + r) / C); j++) for (const k of segGrid.get(i * 65536 + j) || []) if (!seen.has(k)) { seen.add(k); out.push(k); } return out; }
/** The road's height on piece k beside (x, z). */
const segAt = (k, x, z) => { const a = k * 4, dx = seg[a + 2] - seg[a], dz = seg[a + 3] - seg[a + 1], t = Math.max(0, Math.min(1, ((x - seg[a]) * dx + (z - seg[a + 1]) * dz) / (dx * dx + dz * dz || 1))); return segY[k * 2] + (segY[k * 2 + 1] - segY[k * 2]) * t; };
const segD2 = (k, x, z) => { const a = k * 4, ax = seg[a], az = seg[a + 1], dx = seg[a + 2] - ax, dz = seg[a + 3] - az, t = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz || 1))), u = ax + dx * t - x, v = az + dz * t - z; return u * u + v * v; };

function light(x, z, h, o, k) {                                             // the sun past the land, and how much sky is open
  let vis = 1; const f = Math.hypot(sun[0], sun[2]) || 1, sx = sun[0] / f, sz = sun[2] / f, te = sun[1] / f;
  for (let t = 45; t < 9000 && vis > -1; t *= 1.17) { const e = (h + 5 + t * te - base(x + sx * t, z + sz * t)) / (t * .035 + 5); if (e < vis) vis = e; if (h + t * te > O.top) break; }
  let sky = 0; for (let a = 0; a < 8; a++) { const c = Math.cos(a * .7854 + .3), s = Math.sin(a * .7854 + .3); let m = 0; for (let t = 18; t < 700; t *= 1.9) m = Math.max(m, (base(x + c * t, z + s * t) - h) / t); sky += 1 / (1 + m * m); }
  o[k] = 255 * ss(-1, 1, vis); o[k + 1] = 255 * sky / 8;
}

/** How bare the land is: its cover says so, or (where that is not known) its height above the trees. Pasture, heath and wood above the treeline stay green. */
const bareAt = (v) => Math.max(v.lc === 7 || v.lc === 8 ? .9 : 0, v.ice ? 1 : 0, (v.alpine || 0) * (v.lc ? .15 : 1));
const N = 128, C = 2, W = N + 2, GN = 37, S = 8, MN = 34;
const cub = (t) => [.5 * (-t + 2 * t * t - t ** 3), .5 * (2 - 5 * t * t + 3 * t ** 3), .5 * (t + 4 * t * t - 3 * t ** 3), .5 * (-t * t + t ** 3)], K = [0, .25, .5, .75].map(cub);
/** A tile's own land, any one place of it on demand (the tiles beside it ask for places too): i, j count 2 m cells from 1 at its corner. */
class Patch {
  constructor(ti, tj) { this.x0 = ti * 256 - 2048; this.z0 = tj * 256 - 2048; const { x0, z0 } = this; this.segs = roadSegs(x0, z0, x0 + 256, z0 + 256, 48); this.near = this.segs.length > 0; this.H = new Float32Array(W * W).fill(NaN); this.road = new Float32Array(W * W).fill(this.near ? NaN : 40); this.lay = this.near ? new Float32Array(W * W).fill(NaN) : null; this.g = new Float32Array(GN * GN).fill(NaN); this.mask = new Float32Array(MN * MN).fill(NaN); this.wet = new Float32Array(MN * MN); this.veg = []; this.by = []; }
  /** The road's pieces that can be within 40 m of a cell: worked out once for each block of 16 by 16. */
  _by(i, j) { const k = (j >> 4) * 9 + (i >> 4); let l = this.by[k]; if (l) return l; const x = this.x0 + ((i >> 4) * 16 + 7) * C, z = this.z0 + ((j >> 4) * 16 + 7) * C; l = this.by[k] = this.segs.filter((q) => segD2(q, x, z) < 4100); return l; }
  /** m to the road's middle (40: that or more); lay: the height of the bank beside it. */
  dist(i, j) { const k = j * W + i; let r = this.road[k]; if (r === r) return r; const x = this.x0 + (i - 1) * C, z = this.z0 + (j - 1) * C; let d = 1600, b = -1; for (const q of this._by(i, j)) { const e = segD2(q, x, z); if (e < d) { d = e; b = q; } } r = this.road[k] = Math.sqrt(d); if (b >= 0 && d < 121) { const e = slim && segS && b < segS.length ? r / slim(segS[b]) : r; this.lay[k] = segAt(b, x, z) + .12 - (segT[b] ? kerb : bank)(e) - under(e); } return r; }
  // the landscape itself: every cell by the road, every 8 m elsewhere (its own data is 10 m) with a smooth curve between
  _g(q) { let v = this.g[q]; if (v === v) return v; const x = this.x0 + (q % GN - 2) * S, z = this.z0 + (Math.floor(q / GN) - 2) * S; return this.g[q] = this.near ? L.heightAt(x, z) : base(x, z); }
  smooth(i, j) { const a = i + 7, b = j + 7, gi = a >> 2, gj = b >> 2, u = K[a & 3], v = K[b & 3]; let r = 0; for (let m = 0; m < 4; m++) { if (!v[m]) continue; const q = (gj - 1 + m) * GN + gi - 1; r += v[m] * (u[0] ? u[0] * this._g(q) + u[1] * this._g(q + 1) + u[2] * this._g(q + 2) + u[3] * this._g(q + 3) : this._g(q + 1)); } return r; }   // (grid index 2 is x0; i = 1 is x0)
  _m(k) { let m = this.mask[k]; if (m === m) return m; const x = this.x0 + (k % MN - 1) * 8 + 3, z = this.z0 + (Math.floor(k / MN) - 1) * 8 + 3, v = this.veg[k] = L.vegetationAt ? L.vegetationAt(x, z) : { forest: 0, scrub: .3 }, d = L.shore ? L.shore.sample(x, z) ?? 300 : 300;
    m = ss(4, 26, Math.abs(d)); if (v.lc === 10) m *= .12; else if (v.lc === 5 || v.lc === 13 || v.lc === 4) m *= .4;
    const b = houses.get(Math.floor(x / 32) * 65536 + Math.floor(z / 32)); if (b) for (const [bx, bz, br] of b) m *= ss(br + 3, br + 22, Math.hypot(bx - x, bz - z)); return this.mask[k] = m; }
  lerpM(i, j) { const u = Math.max(0, Math.min(32.99, (i * 2 + 3) / 8)), v = Math.max(0, Math.min(32.99, (j * 2 + 3) / 8)), a = u | 0, b = v | 0, p = u - a, q = v - b, k = b * MN + a; return (this._m(k) * (1 - p) + this._m(k + 1) * p) * (1 - q) + (this._m(k + MN) * (1 - p) + this._m(k + MN + 1) * p) * q; }
  h(i, j) {
    const k = j * W + i; let h = this.H[k]; if (h === h) return h; const x = this.x0 + (i - 1) * C, z = this.z0 + (j - 1) * C, d = this.dist(i, j); h = d < 40 ? L.heightAt(x, z) : this.smooth(i, j); if (d > 3.6 && d < 11 && this.lay[k] > h && h > this.lay[k] - 1.05) h += (this.lay[k] - h) * ss(11, 9, d);
    if (O.seat && d > 3.2 && d < 10 && h > this.lay[k]) h = this.lay[k] + (h - this.lay[k]) * ss(5.2, 10, d);   // [denali treatment] (land that lies higher than the shoulder begins beyond it, or its 2 m cells cut the road's edge into steps)
    const c = ss(O.clear0, O.clear1, d), m = c > 0 ? this.lerpM(i, j) * c : 0; if (m > .004) { const i1 = Math.min(W - 1, i + 4), i0 = Math.max(0, i - 4), j1 = Math.min(W - 1, j + 4), j0 = Math.max(0, j - 4), gx = (this.smooth(i1, j) - this.smooth(i0, j)) / ((i1 - i0) * C), gz = (this.smooth(i, j1) - this.smooth(i, j0)) / ((j1 - j0) * C); h += detail(x, z, h, gx, gz, false) * m; }
    this.H[k] = h; return this.H[k];
  }
}
const patches = new Map(), patch = (ti, tj) => { const key = ti * 65536 + tj; let p = patches.get(key); if (p) return p; if (patches.size > 48) patches.delete(patches.keys().next().value); patches.set(key, p = new Patch(ti, tj)); return p; };
/** The land at a place of the 2 m lattice (counted from −2048 m), whichever tile it is in. */
const rawAt = (gi, gj) => patch(gi >> 7, gj >> 7).h((gi & 127) + 1, (gj & 127) + 1);

// ---------- nothing laid on the land is ever under it ----------
// What is laid (the road; the lanes, pavements and paths beside it) as points: x, y, z. Each grid the ground is drawn with (2 m
// cells by the rider, 4, 8, 16, 32 and 64 m further off) bridges over a cut or a shelf in its own way, so each has its own
// heights: a corner is let down just as far as the point under its triangles needs.
class Laid { constructor() { this.p = []; this.g = new Map(); } add(x, y, z) { const k = Math.floor(x / 64) * 65536 + Math.floor(z / 64), n = this.p.length; this.p.push(x, y, z); (this.g.get(k) || this.g.set(k, []).get(k)).push(n); } }
let wallFeet = null, fineLaid = null, farLaid = null, bored = [], slim = null, segS = null;
const CLEAR = { 2: .08, 4: .12, 8: .2, 16: .35, 32: .6, 64: 1 };
/** How far each corner (i0 … i0 + nx, j0 … j0 + nz) of the lattice with cells of c m goes down; at(i, j): the land there. ox: the lattice's origin. */
function letDown(set, c, i0, j0, nx, nz, at, ox = 0, oz = ox) {
  const D = new Float32Array(nx * nz), m = CLEAR[c], P = set.p, X0 = ox + (i0 - 1) * c, X1 = ox + (i0 + nx) * c, Z0 = oz + (j0 - 1) * c, Z1 = oz + (j0 + nz) * c, put = (i, j, e, w) => { i -= i0; j -= j0; if (w > 0 && i >= 0 && j >= 0 && i < nx && j < nz) { const k = j * nx + i, v = e * w; if (v > D[k]) D[k] = v; } };
  const cell = (list) => { for (const q of list) { const x = P[q], y = P[q + 1] - m, z = P[q + 2]; if (x <= X0 || x >= X1 || z <= Z0 || z >= Z1) continue; const u = (x - ox) / c, v = (z - oz) / c, i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j, h1 = at(i + 1, j), h2 = at(i, j + 1);
    if (a + b < 1) { const w = 1 - a - b, e = w * at(i, j) + a * h1 + b * h2 - y; if (e > 0) { const t = e / (w * w + a * a + b * b); put(i, j, t, w); put(i + 1, j, t, a); put(i, j + 1, t, b); } } else { const w = a + b - 1, e = w * at(i + 1, j + 1) + (1 - a) * h2 + (1 - b) * h1 - y; if (e > 0) { const t = e / (w * w + (1 - a) ** 2 + (1 - b) ** 2); put(i + 1, j + 1, t, w); put(i, j + 1, t, 1 - a); put(i + 1, j, t, 1 - b); } }
    if (c === 2) { const h0 = at(i, j), h3 = at(i + 1, j + 1), p = cub(a), q = cub(b); let r = 0; for (let n = 0; n < 4; n++) for (let m = 0; m < 4; m++) r += p[m] * q[n] * at(i + m - 1, j + n - 1); const e = Math.max(Math.min(r, Math.max(h0, h1, h2, h3) + .05), (h0 * (1 - a) + h1 * a) * (1 - b) + (h2 * (1 - a) + h3 * a) * b) - y; if (e > 0) for (const [m, n] of [[0, 0], [1, 0], [0, 1], [1, 1]]) put(i + m, j + n, e, 1.1); } } };   // (by the rider the cells are curved, not two flat halves)
  const A0 = Math.floor(X0 / 64), A1 = Math.floor(X1 / 64), B0 = Math.floor(Z0 / 64), B1 = Math.floor(Z1 / 64); if ((A1 - A0) * (B1 - B0) > set.g.size) for (const list of set.g.values()) cell(list); else for (let a = A0; a <= A1; a++) for (let b = B0; b <= B1; b++) { const l = set.g.get(a * 65536 + b); if (l) cell(l); } return D;
}
/** [milford treatment, 23 Dec 2026] The mountain over a tunnel of bare rock (scene mountainRoad.tunnels[].hewn): the landscape cuts it open along the road like any road; here it is put back, from a few metres inside each mouth, never thinner than a roof over the bore. */
function putBack() {
  const cut = L.heightAt, g = new Map(), key = (x, z) => Math.floor(x / 48) * 65536 + Math.floor(z / 48); for (const q of bored) { const k = q[0] * 4, i = key(seg[k], seg[k + 1]); (g.get(i) || g.set(i, []).get(i)).push(q); }
  L.heightAt = (x, z) => { let d = 1600, b = null; for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) for (const q of g.get(key(x + i * 48, z + j * 48)) || []) { const e = segD2(q[0], x, z); if (e < d) { d = e; b = q; } } const h = cut(x, z); if (!b) return h; const a = b[0] * 4, dx = seg[a + 2] - seg[a], dz = seg[a + 3] - seg[a + 1], m = b[1] + ((x - seg[a]) * dx + (z - seg[a + 1]) * dz) / (Math.hypot(dx, dz) || 1), w = ss(3, 13, Math.min(m - b[2], b[3] - m)), own = Math.max(T.at(x, z), segY[b[0] * 2] + 12 - 14 * ss(9, 34, Math.sqrt(d))); return h + (own - h) * w; };
}
/** [denali treatment, 24 Dec 2026] The road that runs on past the route's end (O.on: x, y, z every few metres): the land is cut and filled to it and kept under it, as under the road that is ridden. n: the ridden road's pieces, before it in seg. */
function roadPast(n) {
  const p = O.on, m = p.length / 3 - 1, s = new Float64Array((n + m) * 4), y = new Float32Array((n + m) * 2), t = new Uint8Array(n + m), own = L.heightAt; s.set(seg.subarray(0, n * 4)); y.set(segY.subarray(0, n * 2)); t.set(segT.subarray(0, n));
  for (let i = 0; i < m; i++) { const k = n + i, q = i * 3; s.set([p[q], p[q + 2], p[q + 3], p[q + 5]], k * 4); y[k * 2] = p[q + 1]; y[k * 2 + 1] = p[q + 4]; const key = Math.floor(p[q] / 64) * 65536 + Math.floor(p[q + 2] / 64); (segGrid.get(key) || segGrid.set(key, []).get(key)).push(k); }
  seg = s; segY = y; segT = t; const ax = p[3] - p[0], az = p[5] - p[2];
  L.heightAt = (x, z, ...r) => { const h = own(x, z, ...r); if ((x - p[0]) * ax + (z - p[2]) * az < 0) return h; let d = 3600, b = -1; for (let k = n; k < n + m; k++) { const e = segD2(k, x, z); if (e < d) { d = e; b = k; } } if (b < 0) return h; const dy = segAt(b, x, z) - .14 - h; return h + dy * (1 - ss(6.1, 10.1 + Math.abs(dy) * 1.8, Math.sqrt(d))); };
}
/** faces: three corners each, of what is laid beside the road (land.js laidFaces). */
function layDown(n, faces) {
  fineLaid = new Laid(); farLaid = new Laid(); const both = (x, y, z) => { fineLaid.add(x, y, z); farLaid.add(x, y, z); };
  const under = new Set(bored.map((q) => q[0])), N1 = seg.length / 4, on = N1 - (O.on ? O.on.length / 3 - 1 : 0); for (let k = 0; k < N1; k++) { if (k >= n && k < on || under.has(k)) continue; const a = k * 4, dx = seg[a + 2] - seg[a], dz = seg[a + 3] - seg[a + 1], l = Math.hypot(dx, dz); if (!(l > 0)) continue; const m = Math.max(1, Math.ceil(l / 2)); for (let q = 0; q < m; q++) { const t = q / m, y = segY[k * 2] + (segY[k * 2 + 1] - segY[k * 2]) * t + .12; const w = slim && k < n ? slim(segS[k]) : 1; for (const f of [-3.45, -1.75, 0, 1.75, 3.45]) { const d = f * w; both(seg[a] + dx * t - dz / l * d, y - .015 * Math.abs(d), seg[a + 1] + dz * t + dx / l * d); } } }
  if (wallFeet) for (const q of wallFeet()) both(...q);
  if (!faces?.length) return; const seen = [new Map(), new Map()], once = (m, r, x, y, z) => { const k = Math.floor(x / r) * 1048576 + Math.floor(z / r), v = m.get(k); if (v !== undefined && v <= y + .04) return false; m.set(k, y); return true; };
  for (let f = 0; f < faces.length; f += 9) { const [ax, ay, az, bx, by, bz, cx, cy, cz] = faces.subarray(f, f + 9), m = Math.max(1, Math.ceil(Math.max(Math.hypot(bx - ax, bz - az), Math.hypot(cx - ax, cz - az), Math.hypot(cx - bx, cz - bz)) / 1.2)); for (let i = 0; i <= m; i++) for (let j = 0; j <= m - i; j++) { const u = i / m, v = j / m, w = 1 - u - v, x = ax * w + bx * u + cx * v, y = ay * w + by * u + cy * v, z = az * w + bz * u + cz * v; if (once(seen[0], .5, x, y, z)) fineLaid.add(x, y, z); if (once(seen[1], 1.2, x, y, z)) farLaid.add(x, y, z); } }
}

function tile(ti, tj) {
  const T = patch(ti, tj), x0 = T.x0, z0 = T.z0, H = new Float32Array(N * N), full = new Float32Array(W * W), info = new Uint16Array(N * N * 4), I0 = ti * N, J0 = tj * N;
  // 8 m: light, shoreline, cover
  const M = 32, li = new Uint8Array(M * M * 4), sh = new Uint16Array(M * M), cv = new Uint8Array(M * M * 4), wet = T.wet;
  for (let j = 0; j < MN; j++) for (let i = 0; i < MN; i++) {
    const x = x0 + (i - 1) * 8 + 3, z = z0 + (j - 1) * 8 + 3, h = base(x, z), k = j * MN + i; T._m(k); const v = T.veg[k], d = L.shore ? L.shore.sample(x, z) ?? 300 : 300;
    const ring = (base(x + 26, z) + base(x - 26, z) + base(x, z + 26) + base(x, z - 26)) / 4; wet[k] = Math.max(0, Math.min(1, (ring - h) / 7 + (v.valley || 0) * .35));
    if (i > 0 && j > 0 && i < 33 && j < 33) { const q = (j - 1) * M + i - 1; light(x, z, h, li, q * 4); sh[q] = F16(Math.max(-300, Math.min(300, d))); cv[q * 4] = 255 * (v.forest || 0); cv[q * 4 + 1] = 255 * (v.moist ?? .5); cv[q * 4 + 2] = 255 * bareAt(v); cv[q * 4 + 3] = L.pavedAt?.(x, z) || (v.lc === 10 && (city || crowd.get(Math.floor(x / 32) * 65536 + Math.floor(z / 32)) > 2 || houses.get(Math.floor(x / 32) * 65536 + Math.floor(z / 32))?.some(([bx, bz, br]) => Math.hypot(bx - x, bz - z) < br + 15) || T.segs.some((k) => segT[k] && segD2(k, x, z) < 900))) ? 255 :   /* (the maps call a road through open country built-up: only by a house, or among a few, is it) */ v.lc === 5 ? 170 : v.lc === 4 || v.lc === 13 ? 100 : v.lc === 12 && O.tea ? 40 : 0; }
  }
  const lerp = (A, i, j) => { const u = Math.max(0, Math.min(32.99, (i * 2 + 3) / 8)), v = Math.max(0, Math.min(32.99, (j * 2 + 3) / 8)), a = u | 0, b = v | 0, p = u - a, q = v - b, k = b * 34 + a; return (A[k] * (1 - p) + A[k + 1] * p) * (1 - q) + (A[k + 34] * (1 - p) + A[k + 35] * p) * q; };
  const D = letDown(fineLaid, 2, I0 - 1, J0 - 1, W, W, rawAt, -2048); for (let j = 0; j < W; j++) for (let i = 0; i < W; i++) { const k = j * W + i; full[k] = (i && j && i <= N && j <= N ? T.h(i, j) : rawAt(I0 + i - 1, J0 + j - 1)) - D[k]; }
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const k = (j + 1) * W + i + 1, q = j * N + i; H[q] = full[k]; info[q * 4] = F16((full[k + 1] - full[k - 1]) / 4); info[q * 4 + 1] = F16((full[k + W] - full[k - W]) / 4); info[q * 4 + 2] = F16(lerp(wet, i + 1, j + 1)); info[q * 4 + 3] = F16(Math.min(40, T.dist(i + 1, j + 1)) / 40); }
  // the same land for the ground's wider cells further off: 4, 8, 16 and 32 m, one after the other
  const wide = new Float32Array(5440); let o = 0; for (let l = 1; l < 5; l++) { const n = N >> l, e = letDown(farLaid, C << l, I0 >> l, J0 >> l, n, n, (i, j) => rawAt(i << l, j << l), -2048); for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) wide[o + j * n + i] = Math.min(H[(j << l) * N + (i << l)], T.h((i << l) + 1, (j << l) + 1) - e[j * n + i]); o += n * n; }
  return { H, wide, info, li, sh, cv };
}
/** A tile's light alone (another sun). */
function lightTile(ti, tj) { const M = 32, li = new Uint8Array(M * M * 4), x0 = ti * 256 - 2048 + 3, z0 = tj * 256 - 2048 + 3; for (let j = 0; j < M; j++) for (let i = 0; i < M; i++) { const x = x0 + i * 8, z = z0 + j * 8; light(x, z, base(x, z), li, (j * M + i) * 4); } return li; }
/** The far land, a strip at a time, so that no tile waits long behind it: 64 km square with 64 m cells (strips 0–15), its middle 16 km again with 32 m cells (16–23), its light and cover every 128 m (24–31). x0, z0: its corner. */
function farStrip(x0, z0, k) {
  const big = k < 16, n = big ? 1024 : 512; if (k > 23) { const I = new Uint8Array(512 * 64 * 4), o = [0, 0], j0 = (k - 24) * 64; for (let j = 0; j < 64; j++) for (let i = 0; i < n; i++) { const x = x0 + (i * 2 + .5) * 64, z = z0 + ((j + j0) * 2 + .5) * 64, h = base(x, z), q = (j * n + i) * 4; light(x, z, h, o, 0); I[q] = o[0]; I[q + 1] = o[1]; const v = L.vegetationAt(x, z); I[q + 2] = 255 * (O.farWoods && v.lc > 0 && v.lc < 4 ? Math.max(v.forest, .92 * (1 - ss(1.7, 2.5, v.slope))) : v.forest || 0); /* (far-crowns.js: a mapped wood covers its steep slopes too) */ I[q + 3] = 255 * bareAt(v); } return I; }
  const c = big ? 64 : 32, r = 64 / c, e = r + 1, X = big ? x0 : x0 + 24576, Z = big ? z0 : z0 + 24576, j0 = (big ? k : k - 16) * 64, w = n + 2 * e, B = new Float32Array(w * (64 + 2 * e)), v = n + 2, H = new Float32Array(v * 66), out = new Float32Array(n * 64);
  for (let j = 0; j < 64 + 2 * e; j++) for (let i = 0; i < w; i++) B[j * w + i] = base(X + (i - e) * c, Z + (j0 + j - e) * c);
  for (let j = 0; j < 66; j++) for (let i = 0; i < v; i++) { const q = (j + r) * w + i + r, h = B[q]; H[j * v + i] = h > sea + 2 ? h + detail(X + (i - 1) * c, Z + (j0 + j - 1) * c, h, (B[q + r] - B[q - r]) / 128, (B[q + r * w] - B[q - r * w]) / 128, true) * .8 : h; }
  const D = letDown(farLaid, c, 0, j0, n, 64, (i, j) => H[(j - j0 + 1) * v + i + 1], X, Z); for (let j = 0; j < 64; j++) for (let i = 0; i < n; i++) out[j * n + i] = H[(j + 1) * v + i + 1] - D[j * n + i]; return out;
}

globalThis.onmessage = ({ data: m }) => {
  try {
    if (m.t === 'init') {
      const route = { ...m.route, scene: m.scene }, proj = makeProjection(m.origin[0], m.origin[1]), index = makeRouteIndex(route, proj); O = m.opts; city = !!m.scene.cityBlocks && !m.scene.cityBlocks.leave; P = proj; sun = m.sun; sea = m.sea;
      L = makeRealCoastLandscape(m.scene, proj, index, route); T = L.terrain; const [dr, di] = denseRoad(route, index), n = dr.dist.length - 1; seg = new Float64Array(n * 4); segY = new Float32Array(n * 2); segT = new Uint8Array(n); const towns = m.opts.towns || [], half = route.turnS || 1e12; segGrid = new Map(); bored = []; const bores = (m.scene.mountainRoad?.tunnels || []).filter((q) => q.hewn);
      for (let k = 0; k < n; k++) { seg.set([di.xs[k], di.zs[k], di.xs[k + 1], di.zs[k + 1]], k * 4); const s = dr.dist[k], t = s > half ? 2 * half - s : s; segT[k] = towns.some(([a, b]) => t >= a - 6 && t <= b + 6) ? 1 : 0; segY[k * 2] = dr.ele[k]; segY[k * 2 + 1] = dr.ele[k + 1]; if (m.scene.bankedTrack) { segY[k * 2] -= bedDrop(m.scene, s); segY[k * 2 + 1] -= bedDrop(m.scene, dr.dist[k + 1]); }      /* [monza] */ { const b = bores.find((q) => { const [a, z] = q.hewn.hillM || [q.fromM, q.toM]; return t > a + 5 && t < z - 5; }); if (b) { bored.push([k, t, ...(b.hewn.hillM || [b.fromM, b.toM])]); continue; } }      // ([wuling treatment] hewn.hillM: [from, to] where the hill stands over the bore, when a front of stone is built before it)
       const key = Math.floor(di.xs[k] / 64) * 65536 + Math.floor(di.zs[k] / 64); (segGrid.get(key) || segGrid.set(key, []).get(key)).push(k); }
      slim = narrowAt(m.scene.road?.narrow); segS = slim ? dr.dist : null; if (O.on?.length > 3) roadPast(n);
      if (bored.length) putBack();
      // [transfagarasan treatment] groundMesh.wallFeet: along the terraces the ground's wide cells far off are let down to the foot of the wall too; without it they reach from the road over the wall's face in points
      const G = m.scene.groundMesh, legs = G?.wallFeet ? G.terraces || [] : []; wallFeet = legs.length ? () => { const out = []; for (let k = 0; k < (dr.turnIdx || n); k++) { const s = dr.dist[k]; if (!legs.some(([a, b]) => s > a && s < b)) continue; const a = k * 4, dx = seg[a + 2] - seg[a], dz = seg[a + 3] - seg[a + 1], l = Math.hypot(dx, dz) || 1; for (let t = 0; t < 1; t += 2 / Math.max(2, l)) for (const sd of [-1, 1]) for (const f of [5.6, 6.4, 7.6]) { const x = seg[a] + dx * t - dz / l * f * sd, z = seg[a + 1] + dz * t + dx / l * f * sd, y = L.heightAt(x, z); if (segY[k * 2] + (segY[k * 2 + 1] - segY[k * 2]) * t - y > 1.4) out.push([x, y + .5, z]); } } return out; } : null;
      layDown(dr.turnIdx || n, m.faces); patches.clear(); houses = new Map(); crowd = new Map(); for (let i = 0; i < m.houses.length; i += 3) { const [x, z, r] = m.houses.subarray(i, i + 3), R = r + 22; { const a = Math.floor(x / 32), b = Math.floor(z / 32); for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) { const k = (a + i) * 65536 + b + j; crowd.set(k, (crowd.get(k) || 0) + 1); } } for (let a = Math.floor((x - R) / 32); a <= Math.floor((x + R) / 32); a++) for (let b = Math.floor((z - R) / 32); b <= Math.floor((z + R) / 32); b++) { const key = a * 65536 + b; (houses.get(key) || houses.set(key, []).get(key)).push([x, z, r]); } }
      if (m.farLand) { const f = m.farLand, H = new Int16Array(Uint8Array.from(atob(f.h), (c) => c.charCodeAt(0)).buffer), n = f.n, ky = 110540, kx = 111320 * Math.cos((f.center[0] * Math.PI) / 180), low = m.scene.sea;
        far = (x, z) => { const { lat, lon } = proj.toLatLon(x, z), u = Math.max(0, Math.min(n - 1.001, ((lon - f.center[1]) * kx) / f.cellM + (n - 1) / 2)), v = Math.max(0, Math.min(n - 1.001, (n - 1) / 2 - ((lat - f.center[0]) * ky) / f.cellM)), i = u | 0, j = v | 0, a = u - i, b = v - j, k = j * n + i, h = f.base + (H[k] * (1 - a) + H[k + 1] * a) * (1 - b) + (H[k + n] * (1 - a) + H[k + n + 1] * a) * b; return low && h < 3 ? -40 : h; }; }
      let top = -1e9; for (let i = 0; i < 90; i++) for (let j = 0; j < 90; j++) top = Math.max(top, T.at(T.x0 + (T.x1 - T.x0) * i / 89, T.z0 + (T.z1 - T.z0) * j / 89)); O.top = top + 300;
      postMessage({ t: 'ready' });
    } else if (m.t === 'sun') { sun = m.sun; }
    else if (m.t === 'tile') { const r = tile(m.i, m.j); postMessage({ t: 'tile', i: m.i, j: m.j, v: m.v, ...r }, [r.H.buffer, r.wide.buffer, r.info.buffer, r.li.buffer, r.sh.buffer, r.cv.buffer]); }
    else if (m.t === 'light') { const li = lightTile(m.i, m.j); postMessage({ t: 'light', i: m.i, j: m.j, v: m.v, li }, [li.buffer]); }
    else if (m.t === 'far') { const d = farStrip(m.x0, m.z0, m.k); postMessage({ t: 'far', job: m.job, k: m.k, d }, [d.buffer]); }
  } catch (err) { postMessage({ t: 'error', message: `${err.message} ${(err.stack || '').split('\n')[1] || ''}`, of: m.t, i: m.i, j: m.j, job: m.job, k: m.k }); }
};
