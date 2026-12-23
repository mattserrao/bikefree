// Toolbox structures: the winter glasshouse's plants. [pittsburgh showcase, 22 Dec 2026] (owner: "ride right through Phipps"; the first kit's leaves were flat slabs from close by)
//
//   winterPlants()        { palm: { h, near, far }, … }   h: the height in metres it is modelled at; near / far: geometries (position, normal, color, aTree: how much of the instance's tint it takes)
//   new PlantField(models, material, name)   .put(model, x, y, z, { h, yaw, tint, sx }) · .build(own) → meshes · .tick(camera)
//
// Every leaf is a real blade: palms have divided fronds, monstera its holes, poinsettias two rings of bracts. The blades' normals lean up and out of the plant, so a clump is shaded as one soft thing.
// A plant close to the rider is drawn whole, one further off from a lighter model, small ones not at all past their reach: the lists are sorted again as the camera moves (a few thousand plants, under a millisecond).
import { anchor } from '../core/shader-patch.js';
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';

const TAU = Math.PI * 2, C = (h) => { const c = new THREE.Color(h); return [c.r, c.g, c.b]; }, mix = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t], dim = (a, k) => [a[0] * k, a[1] * k, a[2] * k];
const add = (a, b, k = 1) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k], cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], unit = (a) => { const l = Math.hypot(...a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };

/** Triangles with their own normals and colours. */
export class PlantBuilder {
  constructor() { this.p = []; this.n = []; this.c = []; this.t = []; this.i = []; }
  v(p, n, c, t = 0) { this.p.push(...p); this.n.push(...n); this.c.push(...c); this.t.push(t); return this.p.length / 3 - 1; }
  tri(a, b, c) { this.i.push(a, b, c); }
  /** A leaf shape of four points: foot, two shoulders, tip. */
  blade(o, d, side, len, w, up, c0, c1, t = 0, at = .42, sink = 0) {
    const m = add(add(o, d, len * at), up, -sink * .3), tip = add(add(o, d, len), up, -sink), n = unit(add(up, d, .25)), a = this.v(o, n, c0, t), b = this.v(add(m, side, w), unit(add(n, side, .35)), mix(c0, c1, .6), t), c = this.v(add(m, side, -w), unit(add(n, side, -.35)), mix(c0, c1, .6), t), e = this.v(tip, n, c1, t);
    this.tri(a, b, c); this.tri(b, e, c);
  }
  /** A long leaf along a curve: az its heading, pitch its rise at the foot, curve how far it bends down; folded along its middle. wid(t): half width; col(t, edge). Returns the curve's points. */
  leaf({ o, az, pitch, curve, len, wid, segs = 6, fold = .25, col, t = 0, roll = 0 }) {
    const f = [Math.cos(az), 0, Math.sin(az)], s0 = [-Math.sin(az), 0, Math.cos(az)]; let p = o, prev = null; const out = [];
    for (let k = 0; k <= segs; k++) {
      const u = k / segs, a = pitch - curve * u * (.4 + .6 * u), d = add(dim(f, Math.cos(a)), [0, Math.sin(a), 0]), up = add(dim(f, -Math.sin(a)), [0, Math.cos(a), 0]), side = unit(add(s0, up, roll)), w = wid(u);
      out.push({ p, d, up, side, u }); const nn = unit(add(up, [0, .5, 0])), tt = typeof t === 'function' ? t(u) : t;
      const q = [this.v(add(add(p, side, w), up, w * fold), unit(add(nn, side, -fold)), col(u, 1), tt), this.v(p, nn, col(u, 0), tt), this.v(add(add(p, side, -w), up, w * fold), unit(add(nn, side, fold)), col(u, 1), tt)];
      if (prev) { this.tri(prev[0], q[0], prev[1]); this.tri(q[0], q[1], prev[1]); this.tri(prev[1], q[1], prev[2]); this.tri(q[1], q[2], prev[2]); }
      prev = q; p = add(p, d, len / segs);
    }
    return out;
  }
  /** A divided frond: a rib, and leaflets down both its sides. */
  frond({ o, az, pitch, curve, len, n, leaf, w, c0, c1, segs = 6, sweep = .55, hang = .35, t = 0, bare = .1, rib = .012 }) {
    const R = this.leaf({ o, az, pitch, curve, len, segs, wid: (u) => len * rib * (1 - u * .8), fold: 0, col: () => dim(c1, .9), t: 0 });
    for (let k = 0; k < n; k++) {
      const u = bare + (1 - bare) * (k + .5) / n, x = u * segs, i = Math.min(segs - 1, Math.floor(x)), q = R[i], r = R[i + 1], g = x - i, p = add(dim(q.p, 1 - g), r.p, g), L = len * leaf * (Math.sin(Math.min(1, u * 1.08) * Math.PI * .86 + .3) ** .8 + .12), c = mix(c0, c1, .25 + .75 * u);
      for (const s of [1, -1]) { const d = unit(add(add(dim(q.side, s), q.d, sweep + u * .5), q.up, .12)), side = unit(cross(d, q.up)); this.blade(p, d, side, L, w * len, unit(add(q.up, [0, .4, 0])), dim(c, .62), c, t, .4, L * hang); }
    }
  }
  /** A round stem through points [x, y, z, r]. col(u, k): colour along it and round it; ribs: a cactus's. */
  stem(pts, seg, col, { ribs = 0, deep = .2, cap = true, t = 0 } = {}) {
    let prev = null; const n = pts.length;
    pts.forEach(([x, y, z, r], k) => {
      const a = pts[Math.max(0, k - 1)], b = pts[Math.min(n - 1, k + 1)], d = unit([b[0] - a[0], b[1] - a[1], b[2] - a[2]]), s = unit(Math.abs(d[1]) > .95 ? [1, 0, 0] : cross(d, [0, 1, 0])), q = cross(s, d), ring = [];
      for (let j = 0; j < seg; j++) { const th = j / seg * TAU, g = ribs ? (j % 2 ? 1 - deep : 1) : 1, e = add(dim(s, Math.cos(th)), q, Math.sin(th)); ring.push(this.v(add([x, y, z], e, r * g), e, col(k / (n - 1), ribs ? j % 2 : Math.sin(th * 3 + k)), t)); }
      if (prev) for (let j = 0; j < seg; j++) { const j2 = (j + 1) % seg; this.tri(prev[j], ring[j], prev[j2]); this.tri(ring[j], ring[j2], prev[j2]); }
      if (cap && k === n - 1) { const m = this.v(add([x, y, z], d, r * .5), d, col(1, 0), t); for (let j = 0; j < seg; j++) this.tri(ring[j], m, ring[(j + 1) % seg]); }
      prev = ring;
    });
  }
  /** A ball: rings of latitude, squashed by sy; bump(a, b) its radius. */
  ball(o, r, { m = 6, n = 10, sy = 1, col, t = 0, bump = null, low = -1 } = {}) {
    const rows = [];
    for (let j = 0; j <= m; j++) { const b = Math.PI * (j / m - .5), y = Math.max(low, Math.sin(b)), row = []; for (let i = 0; i <= n; i++) { const a = i / n * TAU, e = [Math.cos(b) * Math.cos(a), y, Math.cos(b) * Math.sin(a)], g = r * (bump ? bump(i % n, j) : 1); row.push(this.v([o[0] + e[0] * g, o[1] + e[1] * g * sy, o[2] + e[2] * g], unit([e[0], e[1] / sy, e[2]]), col(y * .5 + .5, i % n), t)); } rows.push(row); }
    for (let j = 0; j < m; j++) for (let i = 0; i < n; i++) { this.tri(rows[j][i], rows[j + 1][i], rows[j][i + 1]); this.tri(rows[j + 1][i], rows[j + 1][i + 1], rows[j][i + 1]); }
  }
  /** A broad leaf from its outline: pts [[across, along], …] once round from the foot; d its heading, up its face. */
  plate(o, d, up, pts, size, c0, c1, t = 0, cup = .12) {
    const side = unit(cross(d, up)), at = (x, y, z) => add(add(add(o, side, x * size), d, y * size), up, z * size), n = unit(add(up, [0, .35, 0])), m = this.v(at(0, .42, 0), n, c1, t), ring = pts.map(([x, y]) => { const r = Math.hypot(x, y - .42); return this.v(at(x, y, cup * r - .5 * cup * y * y * 1.6), unit(add(n, side, -x * .3)), mix(c1, c0, Math.min(1, r * 1.5)), t); });
    for (let k = 0; k < ring.length; k++) this.tri(m, ring[(k + 1) % ring.length], ring[k]);
  }
  geometry() { const g = new THREE.BufferGeometry(), n = this.p.length / 3; g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); const nn = new Int8Array(n * 4), cc = new Uint8Array(n * 4); for (let i = 0; i < n; i++) { for (let k = 0; k < 3; k++) { nn[i * 4 + k] = Math.round(Math.max(-1, Math.min(1, this.n[i * 3 + k])) * 127); cc[i * 4 + k] = Math.round(Math.sqrt(Math.max(0, Math.min(1, this.c[i * 3 + k]))) * 255); } cc[i * 4 + 3] = Math.round(this.t[i] * 255); }
    g.setAttribute('normal', new THREE.BufferAttribute(nn, 4, true)); g.setAttribute('aPaint', new THREE.BufferAttribute(cc, 4, true)); g.setIndex(this.i); g.computeBoundingBox(); g.computeBoundingSphere(); return g; }      // (aPaint: the colour by its square root, and how much of the tint)
}

// ---------------------------------------------------------------- the plants: each a function of (builder, near?, random)
const G1 = C('#2f6b2c'), G2 = C('#5fa03e'), G3 = C('#8fc25a'), GD = C('#1d4a24'), GB = C('#3f8a5a'), BARK = C('#6f5b46'), BARK2 = C('#9a8468'), W = [1, 1, 1], MONST = [], CALAD = [];
{ const n = 22; for (let k = 0; k < n; k++) { const a = -Math.PI / 2 + (k + .5) / n * TAU, x = Math.cos(a), y = Math.sin(a), r = .5 + (y < 0 ? .04 : 0), cut = k % 3 === 1 && Math.abs(x) > .35 ? .52 : 1; MONST.push([x * r * cut * (1 - .25 * Math.max(0, y)), .42 + y * r * (y > 0 ? 1.2 : .9) * (cut < 1 ? .75 : 1)]); }
  for (let k = 0; k < 12; k++) { const a = -Math.PI / 2 + (k + .5) / 12 * TAU, x = Math.cos(a), y = Math.sin(a); CALAD.push([x * .4 * (1 - .3 * Math.max(0, y)), .42 + y * (y > 0 ? .62 : .46)]); } }
const ringed = (h, bendX, r0, r1, n, seg) => { const p = []; for (let k = 0; k <= n; k++) { const u = k / n; p.push([bendX * u * u, h * u, 0, (r0 + (r1 - r0) * Math.min(1, u * 1.6)) * (1 + .9 * Math.max(0, .06 - u) * 9)]); } return p; };
const MODELS = {
  // a feather palm: a slim ringed trunk with a slight lean, a green crownshaft, arching divided fronds
  palm: { h: 20, reach: 400, f(B, near, R) {
    const H = 13.4, bx = .9; B.stem(ringed(H, bx, .42, .25, near ? 22 : 7, near ? 9 : 5), near ? 9 : 5, (u, j) => dim(mix(BARK2, BARK, .5 + .5 * Math.sin(u * 140)), .75 + .1 * j), { cap: false });
    B.stem([[bx, H - .1, 0, .3], [bx, H + .9, 0, .33], [bx, H + 2, 0, .2]], near ? 8 : 5, (u) => mix(C('#7fa84e'), G2, u));
    const N = near ? 21 : 13; for (let k = 0; k < N; k++) { const t = k / N, az = k * 2.4, up = 1.38 - 1.3 * t + (R() - .5) * .14; B.frond({ o: [bx, H + 1.9 - t * .5, 0], az, pitch: up, curve: 2.0 + .4 * R(), len: 7.8 - 1.2 * Math.abs(t - .4), n: near ? 28 : 10, leaf: .2, w: near ? .0088 : .024, segs: near ? 9 : 5, c0: mix(G1, G2, .3 * (1 - t)), c1: mix(G2, G3, .7 * (1 - t)), t: .35, hang: .75 }); }
    if (near) for (let k = 0; k < 14; k++) { const a = k * 2.4, r = .35 + .012 * k; B.ball([bx + Math.cos(a) * r, H - .15 - k * .06, Math.sin(a) * r], .11, { m: 3, n: 5, col: () => C('#d9862a') }); }
  } },
  // a fan palm: round pleated leaves on long stalks
  fanpalm: { h: 8, reach: 300, f(B, near, R) {
    const H = 5; B.stem(ringed(H, .3, .3, .22, near ? 12 : 5, 7), 7, (u, j) => dim(mix(BARK, BARK2, .5 + .5 * Math.sin(u * 60)), .7 + .12 * j), { cap: false });
    const N = near ? 17 : 11; for (let k = 0; k < N; k++) { const t = k / N, az = k * 2.4, a = 1.2 - 1.5 * t, L = 1.7, f = [Math.cos(az) * Math.cos(a), Math.sin(a), Math.sin(az) * Math.cos(a)], o = [.3, H, 0], e = add(o, f, L); B.stem([[...o, .045], [...e, .03]], 3, () => G2, { cap: false });
      const up = unit(add([0, 1, 0], f, -f[1])), side = unit(cross(f, up)), m = near ? 17 : 9; for (let j = 0; j < m; j++) { const b = (j / (m - 1) - .5) * 4.3, d = unit(add(dim(f, Math.cos(b)), side, Math.sin(b))); B.blade(e, d, unit(cross(d, up)), 1.35 * (1 - .12 * Math.abs(b)), near ? .085 : .17, up, dim(G1, .8), mix(G2, G3, .4 * (1 - t)), .3, .62, .28 + .1 * R()); } }
  } },
  // a tree fern: a dark shaggy trunk, a wide flat crown of fine fronds, new ones curled in the middle
  treefern: { h: 6.6, reach: 260, f(B, near, R) {
    const H = 4.7; B.stem([[0, 0, 0, .34], [.05, H * .5, 0, .22], [.1, H, 0, .2]], near ? 9 : 5, (u, j) => dim(C('#4a3526'), .7 + .3 * j), { cap: true });
    const N = near ? 15 : 10; for (let k = 0; k < N; k++) B.frond({ o: [.1, H, 0], az: k * 2.4, pitch: 1.05 - .55 * (k / N) + R() * .1, curve: 1.75, len: 3.9, n: near ? 26 : 9, leaf: .19, w: near ? .0125 : .036, segs: near ? 7 : 4, sweep: .25, hang: .18, c0: G1, c1: mix(G2, G3, .6), t: .3, bare: .06 });
    if (near) for (let k = 0; k < 4; k++) B.leaf({ o: [.1, H, 0], az: k * 1.7, pitch: 1.5, curve: 5.5, len: 1.3, segs: 8, wid: () => .035, fold: 0, col: () => C('#9a7a40') });
  } },
  // a banana: thick green stems, great paddles with a pale midrib, torn at the edge
  banana: { h: 6, reach: 240, f(B, near, R) {
    for (const [x, z, k] of [[0, 0, 1], [.5, .35, .72], [-.45, .3, .6]]) { const H = 2.7 * k; B.stem([[x, 0, z, .2 * k], [x, H, z, .13 * k]], near ? 8 : 5, (u) => mix(C('#7a8f46'), C('#a3b45c'), u), { cap: false });
      const N = near ? (k > .9 ? 9 : 6) : 5; for (let i = 0; i < N; i++) { const S = near ? 14 : 5; B.leaf({ o: [x, H - .1, z], az: i * 2.4 + k * 3, pitch: 1.4 - .55 * (i / N), curve: 1.5 + .5 * R(), len: 3.5 * k, segs: S, fold: .22, wid: (u) => (u < .12 ? .03 : .42 * k * Math.sin(Math.min(1, (u - .1) * 1.12) * Math.PI) ** .55 * (near && Math.round(u * S) % 4 === 3 ? .8 : 1)) + .004, col: (u, e) => (e ? mix(G1, G2, .4 + .3 * u) : C('#b9cf78')), t: .3 }); } }
    if (near) { const o = [.15, 2.5, -.25]; for (let k = 0; k < 7; k++) { const s = k % 2 ? 1 : -1; B.blade([o[0], o[1] - k * .17, o[2]], unit([s * .8, .35, -.3]), [0, .3, 1], .42, .09, [0, 1, 0], C('#ff9a2a'), C('#e8331f')); } }
  } },
  // monstera: a mound of big cut leaves held out on stalks
  monstera: { h: 2.4, reach: 150, f(B, near, R) {
    const N = near ? 17 : 9; for (let k = 0; k < N; k++) { const t = k / N, az = k * 2.4, a = 1.35 - 1.0 * t, L = 1.25 + .45 * R(), e = [Math.cos(az) * Math.cos(a) * L, .25 + Math.sin(a) * L, Math.sin(az) * Math.cos(a) * L]; if (near) B.stem([[0, .05, 0, .035], [e[0] * .45, e[1] * .62, e[2] * .45, .028], [...e, .02]], 3, () => mix(G1, G2, .6), { cap: false });
      const d = unit([Math.cos(az), -.55 - .3 * t, Math.sin(az)]), up = unit([Math.cos(az) * .55, 1, Math.sin(az) * .55]); B.plate(e, d, up, near ? MONST : CALAD, 1.15, mix(GD, G1, .7), mix(G1, G2, .25 + .5 * (1 - t)), .35); }
  } },
  // caladium and croton: painted leaves (the tint)
  caladium: { h: 1.1, reach: 110, f(B, near) {
    const N = near ? 15 : 8; for (let k = 0; k < N; k++) { const t = k / N, az = k * 2.4, a = 1.3 - .95 * t, L = .72, e = [Math.cos(az) * Math.cos(a) * L, .1 + Math.sin(a) * L, Math.sin(az) * Math.cos(a) * L]; if (near) B.stem([[0, 0, 0, .014], [...e, .01]], 3, () => G2, { cap: false }); B.plate(e, unit([Math.cos(az), -.5, Math.sin(az)]), unit([Math.cos(az) * .5, 1, Math.sin(az) * .5]), CALAD, near ? .52 : .7, near ? G1 : mix(G1, W, .3), W, near ? .85 : .7); }
  } },
  fern: { h: 1.25, reach: 120, f(B, near, R) { const N = near ? 18 : 10; for (let k = 0; k < N; k++) B.frond({ o: [0, .06, 0], az: k * 2.4, pitch: 1.35 - .75 * (k / N), curve: 1.9 + .4 * R(), len: 1.45, n: near ? 13 : 5, leaf: .22, w: near ? .03 : .075, segs: near ? 5 : 3, sweep: .3, hang: .15, c0: G1, c1: mix(G2, G3, .55), t: .3, bare: .05 }); } },
  // a tall rain-forest fig: buttresses, limbs, a leafy crown
  fig: { h: 15, reach: 400, f(B, near, R) {
    B.stem([[0, 0, 0, .95], [0, .9, 0, .52], [.1, 5, 0, .36], [.2, 9, .1, .26]], near ? 10 : 6, (u, j) => dim(C('#8a7660'), .65 + .2 * j), { ribs: near ? 5 : 0, deep: .3, cap: false }); if (near) for (let k = 0; k < 5; k++) { const a = k * 1.26; B.leaf({ o: [Math.cos(a) * .3, 1.5, Math.sin(a) * .3], az: a, pitch: -.9, curve: -.6, len: 1.9, segs: 3, fold: 0, roll: 9, wid: () => .09, col: () => dim(C('#8a7660'), .8) }); }
    const top = [.2, 9, .1], heads = [[0, 12.6, 0, 2.7], [2.6, 11.4, .8, 2.2], [-2.4, 11.6, 1.1, 2.3], [.7, 11.2, -2.6, 2.2], [-1.2, 10.8, 2.8, 2], [1.4, 13.4, -1, 1.8]];
    for (const [x, y, z, r] of heads) { B.stem([[...top.map((q, i) => (i === 1 ? 7.6 : q)), .17], [x * .6, y - r * .8, z * .6, .1], [x, y, z, .05]], near ? 5 : 3, () => dim(C('#8a7660'), .7), { cap: false });
      B.ball([x, y - .1, z], r * .74, { m: near ? 5 : 4, n: near ? 8 : 6, sy: .72, col: (v) => mix(dim(GD, .5), G1, v * .8), t: .3 });
      const n = near ? 86 : 26; for (let k = 0; k < n; k++) { const v = 1 - 1.7 * (k + .5) / n, a = k * 2.4 + x, q = Math.sqrt(Math.max(0, 1 - v * v)), e = [q * Math.cos(a), v * .74, q * Math.sin(a)], d = unit(add(e, [Math.sin(k * 7) * .5, -.55, Math.cos(k * 5) * .5])), up = unit(add(e, [0, .6, 0])); B.blade(add([x, y, z], e, r * (.8 + .15 * R())), d, unit(cross(d, up)), near ? .95 : 1.7, near ? .21 : .5, up, mix(GD, G1, .5 + .5 * v), mix(G1, G3, .15 + .45 * Math.max(0, v) + .2 * R()), .3); } }
  } },
  // bromeliads: a rosette with a glowing heart (the tint)
  bromeliad: { h: .8, reach: 90, f(B, near) {
    const N = near ? 18 : 9; for (let k = 0; k < N; k++) { const t = k / N; B.leaf({ o: [0, .04, 0], az: k * 2.4, pitch: 1.35 - .95 * (1 - t), curve: 1.05, len: .85 - .4 * t, segs: near ? 4 : 2, fold: .5, wid: (u) => (near ? .062 : .1) * (1 - u ** 2.2) + .003, col: (u, e) => (t > .55 ? mix(W, dim(W, .75), u) : mix(dim(G1, .7), G2, u + .2 * e)), t: t > .55 ? 1 : .12 }); }
    if (near) for (let k = 0; k < 8; k++) { const a = k * 2.4; B.blade([0, .3 + k * .055, 0], unit([Math.cos(a) * .8, .7, Math.sin(a) * .8]), [-Math.sin(a), 0, Math.cos(a)], .2, .045, [0, 1, 0], C('#ffcf3a'), W, .8); }
  } },
  // a moth orchid: strap leaves, arching sprays of flat five-petalled flowers with a lip (the tint)
  orchid: { h: 1.35, reach: 90, f(B, near, R) {
    for (let k = 0; k < (near ? 6 : 3); k++) B.leaf({ o: [0, .03, 0], az: k * 1.9, pitch: .7, curve: 1.2, len: .55, segs: 3, fold: .3, wid: (u) => .075 * Math.sin(u * 2.7 + .35), col: (u) => mix(GD, G2, .3 + .4 * u) });
    for (let s = 0; s < (near ? 3 : 2); s++) { const az = s * 2.2 + .3, P = B.leaf({ o: [0, .05, 0], az, pitch: 1.5, curve: 1.9, len: 1.5, segs: 8, fold: 0, wid: () => .009, col: () => C('#5a7a3a') });
      for (let k = 0; k < (near ? 8 : 4); k++) { const q = P[Math.min(8, 3 + Math.floor(k * (near ? .72 : 1.4)))], sd = k % 2 ? 1 : -1, o = add(add(q.p, q.side, sd * .1), [0, -.02, 0], 1), face = unit(add(add(dim(q.side, sd * .8), q.d, .5), [0, .35, 0])), x = unit(cross(face, [0, 1, 0])), y = cross(x, face), r = .135 - .008 * k; 
        for (let j = 0; j < (near ? 5 : 4); j++) { const a = Math.PI / 2 + j * TAU / (near ? 5 : 4), d = unit(add(add(dim(x, Math.cos(a)), y, Math.sin(a)), face, .12)); B.blade(o, d, unit(cross(d, face)), r * (j % 2 ? 1.05 : .95), r * (j === 1 || j === 4 ? .56 : .36), face, dim(W, .82), W, 1, .55); }
        if (near) B.blade(add(o, face, .02), unit(add(dim(y, -1), face, .7)), x, .06, .026, face, C('#ffd23a'), C('#c2185b')); } }
  } },
  // poinsettias: dark leaves, two rings of bracts to a head (the tint), a gold eye
  poinsettia: { h: .85, reach: 130, f(B, near, R) {
    const heads = near ? [[0, .78, 0, 1], [.3, .66, .08, .9], [-.24, .68, .2, .92], [-.1, .66, -.3, .9], [.16, .58, .36, .8], [-.38, .54, -.1, .78], [.2, .56, -.34, .8]] : [[0, .76, 0, 1.25], [.28, .6, .16, 1.15], [-.22, .62, .22, 1.15], [0, .6, -.3, 1.15]];
    for (const [x, y, z, k] of heads) { const o = [x, y, z], lean = [x * 1.5, 0, z * 1.5], face = unit([x * 1.9, .8, z * 1.9]);
      for (let i = 0; i < (near ? 5 : 3); i++) { const a = i * TAU / (near ? 5 : 3) + x * 9, d = unit(add([Math.cos(a), -.32, Math.sin(a)], lean)); B.blade(add(o, [0, -.05, 0]), d, unit(cross(d, [0, 1, 0])), .34 * k, .1 * k, [0, 1, 0], GD, G1, 0, .45, .06); }
      for (let i = 0; i < 6; i++) { const a = i * TAU / 6 + z * 7 + R() * .2, e = [Math.cos(a), 0, Math.sin(a)], d = unit(add(e, face, .1 - (e[0] * face[0] + e[2] * face[2]))); B.blade(o, d, unit(cross(d, face)), .3 * k, .092 * k, face, dim(W, .6), W, 1, .45, .05); }
      if (near) { for (let i = 0; i < 5; i++) { const a = i * TAU / 5 + .5 + z * 7, e = [Math.cos(a), 0, Math.sin(a)], d = unit(add(e, face, .45 - (e[0] * face[0] + e[2] * face[2]))); B.blade(add(o, face, .012), d, unit(cross(d, face)), .17 * k, .055 * k, face, dim(W, .8), W, 1); } for (let i = 0; i < 3; i++) B.blade(add(o, [Math.cos(i * 2) * .015, .03, Math.sin(i * 2) * .015]), [Math.cos(i * 2.1), .8, Math.sin(i * 2.1)], [0, 0, 1], .035, .014, [0, 1, 0], C('#ffd84a'), C('#ffe98a')); } }
    if (!near) B.ball([0, .3, 0], .42, { m: 3, n: 7, col: (v) => mix(dim(GD, .6), G1, v) });
  } },
  // amaryllis: straps and tall stems, each with a ring of trumpets (the tint)
  amaryllis: { h: 1.25, reach: 90, f(B, near) {
    for (let k = 0; k < (near ? 9 : 4); k++) B.leaf({ o: [Math.cos(k) * .08, 0, Math.sin(k) * .08], az: k * 2.4, pitch: 1.35, curve: 1.3, len: .85, segs: near ? 5 : 3, fold: .35, wid: (u) => .036 * (1 - u ** 3) + .003, col: (u) => mix(G1, G3, .5 * u) });
    for (const [x, z, h] of near ? [[0, 0, 1.05], [.2, .12, .9], [-.16, .16, .82]] : [[0, 0, 1.05], [.18, .1, .85]]) { B.stem([[x, 0, z, .022], [x * 1.4, h, z * 1.4, .018]], 4, () => C('#7fa84e'), { cap: false });
      for (let f = 0; f < 4; f++) { const a = f * TAU / 4 + h * 5, o = [x * 1.4, h, z * 1.4], D = unit([Math.cos(a), .28, Math.sin(a)]), X = unit(cross(D, [0, 1, 0])), Y = cross(X, D); for (let j = 0; j < (near ? 6 : 4); j++) { const b = j * TAU / (near ? 6 : 4), e = add(dim(X, Math.cos(b)), Y, Math.sin(b)), d = unit(add(D, e, .85)); B.blade(add(o, D, .03), d, unit(cross(d, D)), .23, .06, unit(add(D, e, -.4)), dim(W, .5), W, 1, .6); } } }
  } },
  // a clipped cone of box, and a ball on a stem
  cone: { h: 3.2, reach: 220, f(B, near, R) { B.stem([[0, 0, 0, .09], [0, .4, 0, .09]], 5, () => BARK, { cap: false }); const n = near ? 420 : 90; B.stem([[0, .25, 0, .78], [0, .5, 0, .86], [0, 1.8, 0, .46], [0, 3, 0, .06]], near ? 12 : 7, (u) => dim(G1, .4 + .3 * u), { cap: true });
    for (let k = 0; k < n; k++) { const u = 1 - Math.sqrt((k + .5) / n), a = k * 2.4, r = .06 + .85 * (1 - u), e = [Math.cos(a), .32, Math.sin(a)], d = unit([Math.cos(a) * .6 + (R() - .5), .5 + R() * .4, Math.sin(a) * .6 + (R() - .5)]); B.blade([Math.cos(a) * r * .97, .34 + u * 2.75, Math.sin(a) * r * .97], d, unit(cross(d, e)), near ? .17 : .34, near ? .055 : .13, unit(e), dim(G1, .6), mix(G1, G2, .3 + .6 * R()), .4); } } },
  // a small fir: whorls of drooping boughs, pale at the tips (the tint: frost)
  fir: { h: 4.2, reach: 320, f(B, near, R) {
    B.stem([[0, 0, 0, .12], [0, 4, 0, .02]], 5, () => dim(BARK, .7), { cap: false }); const T = near ? 18 : 9; B.stem([[0, .42, 0, 1.0], [0, 2.2, 0, .52], [0, 3.9, 0, .04]], near ? 9 : 6, () => dim(G1, .5), { cap: true });
    for (let k = 0; k < T; k++) { const u = k / T, y = .5 + 3.5 * u ** .92, L = 1.5 * (1 - u) ** .85 + .16, n = Math.round((near ? 12 : 8) * (1 - u * .45)); for (let i = 0; i < n; i++) { const az = (i + (k % 2) / 2) / n * TAU + R() * .15; if (near) B.frond({ o: [0, y, 0], az, pitch: .12 + u * .55, curve: .75 - .5 * u, len: L * (.9 + .15 * R()), n: 5, leaf: .32, w: .075, segs: 3, sweep: 1.0, hang: .25, c0: dim(GD, .8), c1: mix(GB, W, .1), t: .5, bare: .12, rib: .03 }); else B.leaf({ o: [0, y, 0], az, pitch: .15 + u * .5, curve: .75 - .4 * u, len: L, segs: 2, fold: -.35, wid: (v) => .26 * L * (1 - v * .85), col: (v) => mix(dim(GD, .7), mix(GB, W, .14), v), t: .5 }); } }
    B.blade([0, 3.9, 0], [0, 1, 0], [1, 0, 0], .4, .05, [0, 0, 1], GB, G3);
  } },
  // the desert: a saguaro with its arms, golden barrels, agaves, prickly pears, aloes in flower, stones
  saguaro: { h: 7.5, reach: 320, f(B, near) { const c = (u, j) => (j ? dim(C('#4a7a4c'), .8) : mix(C('#6f9a5c'), C('#9abf7c'), u)), s = near ? 24 : 14, dome = (x, y, z, r) => [[x, y - r * 1.2, z, r], [x, y - r * .5, z, r * .86], [x, y - r * .12, z, r * .5]];
    B.stem([[0, 0, 0, .4], [0, 2, 0, .5], [0, 5.5, 0, .48], ...dome(0, 7.5, 0, .46)], s, c, { ribs: 1, deep: .22 }); for (const [a, h, t, L] of [[.4, 2.6, .34, 2.6], [3.3, 3.4, .32, 2.2], [1.9, 4, .28, 1.4]]) { const x = Math.cos(a), z = Math.sin(a); B.stem([[x * .3, h, z * .3, t * .8], [x * .9, h + .02, z * .9, t], [x * 1.25, h + .3, z * 1.25, t], [x * 1.35, h + .9, z * 1.35, t], ...dome(x * 1.35, h + L, z * 1.35, t)], near ? 16 : 10, c, { ribs: 1, deep: .22 }); }
    if (near) for (let k = 0; k < 9; k++) { const a = k * 2.4; B.blade([Math.cos(a) * .2, 7.42, Math.sin(a) * .2], unit([Math.cos(a), .9, Math.sin(a)]), [-Math.sin(a), 0, Math.cos(a)], .2, .07, [0, 1, 0], C('#ffe9a8'), W, .8); } } },
  barrel: { h: .85, reach: 90, f(B, near) { const n = near ? 32 : 14; B.ball([0, .42, 0], .48, { m: near ? 9 : 5, n, sy: .9, col: (v, i) => (i % 2 ? dim(C('#5a8a3e'), .55 + .3 * v) : mix(C('#d8b23a'), C('#fff0a0'), v)), bump: (i) => (i % 2 ? .86 : 1), low: -.85 }); if (near) for (let k = 0; k < 10; k++) { const a = k * 2.4, r = .06 + .008 * k; B.blade([Math.cos(a) * r, .83, Math.sin(a) * r], unit([Math.cos(a), 1.1, Math.sin(a)]), [-Math.sin(a), 0, Math.cos(a)], .13, .045, [0, 1, 0], C('#ffd23a'), W, .9); } } },
  agave: { h: 1.25, reach: 130, f(B, near) { const N = near ? 28 : 12; for (let k = 0; k < N; k++) { const t = k / N; B.leaf({ o: [0, .06 + .18 * t, 0], az: k * 2.4, pitch: .28 + 1.15 * t, curve: .25, len: 1.35 - .3 * t, segs: near ? 5 : 3, fold: .55, wid: (u) => (.05 + .1 * Math.sin(Math.min(1, u * 1.15) * Math.PI * .8 + .5)) * (1 - u ** 4) * (near ? 1 : 1.35), col: (u, e) => (e ? mix(C('#c9d6a4'), C('#e9e2b4'), u) : mix(C('#4f7f7c'), C('#86b0a6'), u)), t: .15 }); } } },
  pear: { h: 1.9, reach: 130, f(B, near, R) { const pad = (o, d, face, s, g) => { const side = unit(cross(d, face)), n = near ? 12 : 7, c = C('#5f9360'), F = B.v(add(add(o, d, s * .5), face, s * .1), face, mix(c, G3, .35), .1), K = B.v(add(add(o, d, s * .5), face, -s * .1), dim(face, -1), c, .1), ring = []; for (let k = 0; k < n; k++) { const a = k / n * TAU, e = add(dim(side, Math.cos(a) * .37), d, .5 + Math.sin(a) * .5); ring.push(B.v(add(o, e, s), unit(add(dim(side, Math.cos(a)), d, Math.sin(a))), mix(c, G3, .2 + .2 * Math.sin(a)), .1)); } for (let k = 0; k < n; k++) { B.tri(F, ring[k], ring[(k + 1) % n]); B.tri(K, ring[(k + 1) % n], ring[k]); }
      if (g > 0) for (const q of [-.55, .5]) pad(add(o, add(dim(d, .88), side, q * .5), s), unit(add(add(d, side, q), face, (R() - .5) * .8)), unit(add(face, side, (R() - .5) * .9)), s * .82, g - 1); else if (near) for (const q of [-.6, 0, .6]) B.ball(add(o, add(dim(d, .97 - .1 * q * q), side, q * .45), s), s * .1, { m: 3, n: 5, col: () => W, t: 1 }); };
    for (const a of [.2, 2.2, 4.3]) pad([Math.cos(a) * .2, -.02, Math.sin(a) * .2], unit([Math.cos(a) * .5, 1, Math.sin(a) * .5]), unit([-Math.sin(a), .1, Math.cos(a)]), .72, near ? 2 : 1); } },
  aloe: { h: 1.7, reach: 130, f(B, near) { const N = near ? 18 : 9; for (let k = 0; k < N; k++) { const t = k / N; B.leaf({ o: [0, .05, 0], az: k * 2.4, pitch: .45 + .95 * t, curve: -.25, len: .8, segs: near ? 4 : 2, fold: .6, wid: (u) => .062 * (1 - u) + .004, col: (u, e) => (e ? C('#b8cf9a') : mix(C('#5f9a78'), C('#8fb884'), u)) }); }
    for (const [x, z, h] of [[0, 0, 1.6], [.16, .1, 1.3], [-.14, .13, 1.15]]) { B.stem([[x * .3, 0, z * .3, .02], [x, h * .7, z, .016]], 4, () => C('#a9875a'), { cap: false }); const n = near ? 34 : 9; for (let k = 0; k < n; k++) { const u = k / n, a = k * 2.4, d = unit([Math.cos(a), -.9 + u * 1.8, Math.sin(a)]); B.blade([x, h * (.62 + .38 * u), z], d, unit(cross(d, [0, 1, 0])), (near ? .13 : .22) * (1.1 - u * .6), near ? .022 : .06, unit([Math.cos(a), .5, Math.sin(a)]), W, dim(W, .85), 1); } } } },
  rock: { h: 1.3, reach: 200, f(B, near, R) { for (const [x, z, r, sy] of [[0, 0, 1.1, .85], [1.0, .35, .62, .8], [-.75, .7, .5, .7]]) { const n = near ? 14 : 8, m = near ? 8 : 5, J = Array.from({ length: 200 }, () => .82 + R() * .3); B.ball([x, r * .3, z], r, { m, n, sy, low: -.5, bump: (i, j) => J[Math.floor(i / 2) * 11 + Math.floor(j / 2) * 3], col: (v, i) => mix(C('#8a5a3c'), C('#d8a878'), v * .8 + (i % 3) * .08), t: .5 }); } } },
};

export function winterPlants() { const out = {}; for (const [k, m] of Object.entries(MODELS)) { const g = [true, false].map((near) => { const B = new PlantBuilder(); m.f(B, near, randomSequence(k.length * 131 + 7)); return B.geometry(); }); let r = .01; const p = g[0].attributes.position.array; for (let i = 0; i < p.length; i += 3) r = Math.max(r, Math.hypot(p[i], p[i + 2])); out[k] = { h: m.h, top: g[0].boundingBox.max.y, r, reach: m.reach, near: g[0], far: g[1] }; } return out; }

/** The plants' own material: the painted colour, the tint where the model takes it, and a breath of light through the leaf. */
export function plantMaterial() {
  const m = new THREE.MeshStandardMaterial({ roughness: .62, metalness: 0, side: THREE.DoubleSide });
  m.onBeforeCompile = (s) => {
    s.vertexShader = s.vertexShader.replace(anchor('#include <common>'), '#include <common>\nattribute vec4 aPaint; varying vec3 vPaint;').replace(anchor('#include <begin_vertex>'), `#include <begin_vertex>\nvPaint = aPaint.rgb * aPaint.rgb;\n#ifdef USE_INSTANCING_COLOR\nvPaint *= mix(vec3(1.), instanceColor.xyz, aPaint.a);\n#endif`);
    s.fragmentShader = s.fragmentShader.replace(anchor('#include <common>'), '#include <common>\nvarying vec3 vPaint;').replace(anchor('#include <color_fragment>'), 'diffuseColor.rgb = vPaint;');
    // (both faces of a leaf are lit as the one: a frond seen from below is not a black shape against the lit roof)
    s.fragmentShader = s.fragmentShader.replace(anchor('#include <normal_fragment_begin>'), '#include <normal_fragment_begin>\n#ifdef DOUBLE_SIDED\nnormal *= faceDirection; nonPerturbedNormal = normal;\n#endif');
  };
  m.customProgramCacheKey = () => 'conservatory-plant-1'; return m;
}

export class PlantField {
  constructor(models, material, { nearM = 34, low = false } = {}) { this.models = models; this.material = material; this.nearM = nearM * (low ? .55 : 1); this.k = low ? .6 : 1; this.lists = new Map(); this.far = 1;      // (far: seen from outside, through the glass, the small ones stop sooner)
    this.sets = []; }
  put(model, x, y, z, { h, yaw = 0, tint = '#ffffff', sx = 1 }) { if (!this.models[model]) throw new Error(`no plant ${model}`); (this.lists.get(model) || this.lists.set(model, []).get(model)).push({ x, y, z, s: h / this.models[model].h, yaw, tint, sx }); }
  build(own, name) {
    const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), c = new THREE.Color(), out = [];
    for (const [k, L] of this.lists) {
      const M = this.models[k], n = L.length, M16 = new Float32Array(n * 16), C3 = new Float32Array(n * 3), P = new Float32Array(n * 4);
      L.forEach((p, i) => { m4.compose(new THREE.Vector3(p.x, p.y, p.z), q.setFromAxisAngle(up, p.yaw), new THREE.Vector3(p.s * p.sx, p.s, p.s * p.sx)).toArray(M16, i * 16); c.set(p.tint).toArray(C3, i * 3); P.set([p.x, p.y + M.top * p.s * .5, p.z, Math.max(M.top * .5, M.r) * p.s * 1.15], i * 4); });
      const mesh = (g, tag) => { const o = new THREE.InstancedMesh(own(g), this.material, n); o.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(n * 3), 3); o.instanceMatrix.setUsage(THREE.DynamicDrawUsage); o.instanceColor.setUsage(THREE.DynamicDrawUsage); o.name = `${name}: ${k}${tag}`; o.frustumCulled = false; o.castShadow = false; o.receiveShadow = true; o.userData.engS = 1; o.userData.bake = false; o.count = 0; o.visible = false; out.push(o); return o; };      // (engS: the engine does not make them cast; the sun is all but down)
      this.sets.push({ M16, C3, P, n, reach: M.reach * this.k, near: mesh(M.near, ''), far: mesh(M.far, ' far') });
    }
    this.sort({ x: 0, y: 0, z: 0 }, null, 1e9); return out;
  }
  /** Which to draw, and how: from the camera's place and what it sees. */
  tick(camera) {
    const p = camera?.position; if (!p) return; const e = camera.matrixWorld.elements, l = this.last, fx = -e[8], fy = -e[9], fz = -e[10]; if (l && Math.hypot(p.x - l[0], p.y - l[1], p.z - l[2]) < 1.2 && fx * l[3] + fy * l[4] + fz * l[5] > .9994 && l[6] === camera.fov) return;
    this.last = [p.x, p.y, p.z, fx, fy, fz, camera.fov]; camera.updateMatrixWorld?.(); const F = this._f ||= new THREE.Frustum(); F.setFromProjectionMatrix((this._m ||= new THREE.Matrix4()).multiplyMatrices(camera.projectionMatrix, (this._i ||= new THREE.Matrix4()).copy(camera.matrixWorld).invert())); this.sort(p, F, this.far ?? 1);
  }
  hide() { this.last = null; for (const S of this.sets) for (const m of [S.near, S.far]) { m.count = 0; m.visible = false; } }
  sort(p, F, k) {
    const pl = F?.planes;
    for (const S of this.sets) {
      let a = 0, b = 0; const { P, M16, C3 } = S, A = S.near.instanceMatrix.array, Ac = S.near.instanceColor.array, B = S.far.instanceMatrix.array, Bc = S.far.instanceColor.array, near = this.nearM + S.reach * .03;
      for (let i = 0; i < S.n; i++) {
        const o = i * 4, x = P[o], y = P[o + 1], z = P[o + 2], r = P[o + 3], d = Math.hypot(x - p.x, y - p.y, z - p.z); if (d - r > (S.reach > 160 ? S.reach : S.reach * k)) continue;
        if (pl) { let out = false; for (let j = 0; j < 5; j++) { const q = pl[j]; if (q.normal.x * x + q.normal.y * y + q.normal.z * z + q.constant < -r - 1.5) { out = true; break; } } if (out) continue; }
        if (d - r * .5 < near) { for (let j = 0; j < 16; j++) A[a * 16 + j] = M16[i * 16 + j]; for (let j = 0; j < 3; j++) Ac[a * 3 + j] = C3[i * 3 + j]; a++; } else { for (let j = 0; j < 16; j++) B[b * 16 + j] = M16[i * 16 + j]; for (let j = 0; j < 3; j++) Bc[b * 3 + j] = C3[i * 3 + j]; b++; }
      }
      for (const [m, n] of [[S.near, a], [S.far, b]]) { m.count = n; m.visible = n > 0; if (n) for (const [t, w] of [[m.instanceMatrix, 16], [m.instanceColor, 3]]) { t.clearUpdateRanges(); t.addUpdateRange(0, n * w); t.needsUpdate = true; } }
    }
  }
}
