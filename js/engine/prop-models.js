// The shapes of the engine's own roadside models and which old kit model each stands in for (js/engine/props.js puts them
// down). Metres, +y up; a vertex carries [light share 0–1, kind, tone]. Kinds: 0 leaf, 1 leafy mass, 2 wood, 3 metal, 4 fruit or flower.
import * as THREE from '../../vendor/three.js';
import { Build, rng } from './plants.js';
import { piecesOf } from './kit-parts.js';

const v3 = (x, y, z) => new THREE.Vector3(x, y, z), UP = v3(0, 1, 0), TAU = Math.PI * 2, C = (h) => { const c = new THREE.Color(h); return `vec3(${c.r.toFixed(4)}, ${c.g.toFixed(4)}, ${c.b.toFixed(4)})`; };
const lump = (x, y, z) => Math.sin(x * 2.1 + y * 1.3) * .5 + Math.sin(x * 4.7 - z * 3.1 + 1.7) * .3 + Math.sin(y * 5.3 + z * 4.1 + x * 7.9) * .2;

// ---------- parts ----------
/** A tube through points P with radius R(t) and n sides; rib: how far every other side is drawn in (a cactus). */
function tube(B, P, R, n, kind, { rib = 0, cap = true, t0 = .5, t1 = 1, tone = .5 } = {}) {
  let q = null, sd = null; const K = P.length - 1;
  for (let i = 0; i <= K; i++) {
    const d = P[Math.min(K, i + 1)].clone().sub(P[Math.max(0, i - 1)]).normalize(); if (!sd) sd = v3().crossVectors(d, Math.abs(d.y) > .9 ? v3(1, 0, 0) : UP).normalize(); sd.addScaledVector(d, -sd.dot(d)).normalize(); const up = v3().crossVectors(sd, d), r = R(i / K), row = [];
    for (let j = 0; j <= n; j++) { const a = j / n * TAU, o = sd.clone().multiplyScalar(Math.cos(a)).addScaledVector(up, Math.sin(a)), in_ = rib && j % 2 ? 1 - rib : 1; row.push(B.v(P[i].clone().addScaledVector(o, r * in_), o, t0 + (t1 - t0) * i / K, kind, rib ? (j % 2 ? 0 : 1) : tone)); }
    if (q) for (let j = 0; j < n; j++) { B.tri(q[j], q[j + 1], row[j]); B.tri(q[j + 1], row[j + 1], row[j]); } q = row;
  }
  if (cap) { const d = P[K].clone().sub(P[K - 1]).normalize(), e = B.v(P[K].clone().addScaledVector(d, R(1) * .5), d, t1, kind, rib ? .5 : tone); for (let j = 0; j < n; j++) B.tri(q[j], q[j + 1], e); }
}
const rod = (B, a, b, r, n, kind, tone = .5, r1 = r, cap = false) => tube(B, [a, b], (t) => r + (r1 - r) * t, n, kind, { cap, tone });
/** A square post, its top cut on four slopes. */
function post(B, x, z, y0, y1, w, tone = .5) { for (let s = 0; s < 4; s++) { const a = s * Math.PI / 2, n = v3(Math.cos(a), 0, Math.sin(a)), t = v3(-n.z, 0, n.x), at = (u, y, k = 1) => v3(x, y, z).addScaledVector(n, w * k).addScaledVector(t, u * w * k), q = [B.v(at(-1, y0), n, .5, 2, tone), B.v(at(1, y0), n, .5, 2, tone), B.v(at(1, y1), n, 1, 2, tone), B.v(at(-1, y1), n, 1, 2, tone)], e = B.v(v3(x, y1 + w * .5, z), n.clone().add(UP).normalize(), 1, 2, tone); B.tri(q[1], q[0], q[2]); B.tri(q[2], q[0], q[3]); B.tri(q[2], q[3], e); } }
/** A box; kind and tone as given. */
function box(B, x0, x1, y0, y1, z0, z1, kind, tone = .5, t = .8) { const c = v3((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), h = v3((x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2); for (const [n, a, b] of [[v3(1, 0, 0), v3(0, 1, 0), v3(0, 0, 1)], [v3(0, 1, 0), v3(0, 0, 1), v3(1, 0, 0)], [v3(0, 0, 1), v3(1, 0, 0), v3(0, 1, 0)]]) for (const s of [1, -1]) { const N = n.clone().multiplyScalar(s), q = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([u, v]) => B.v(c.clone().add(N.clone().multiply(h)).add(a.clone().multiply(h).multiplyScalar(u)).add(b.clone().multiply(h).multiplyScalar(v * s)), N, t, kind, tone)); B.tri(q[0], q[1], q[2]); B.tri(q[0], q[2], q[3]); } }
/** A lobed leaf of four faces, folded a little along its rib. at: its stalk; dir: to its tip; side: across. */
function broad(B, at, dir, side, L, t, tone, nor, kind = 0) {
  const n = v3().crossVectors(side, dir).normalize(); if (n.dot(nor) < 0) n.negate(); const P = (u, v, o) => at.clone().addScaledVector(dir, v * L).addScaledVector(side, u * L).addScaledVector(n, o * L), N = nor.clone().lerp(n, .35).normalize();
  const i = [[0, 0, 0], [-.56, .24, .10], [-.33, .74, .07], [0, 1.02, -.10], [.33, .74, .07], [.56, .24, .10]].map(([u, v, o]) => B.v(P(u, v, o), N, t, kind, tone)); B.tri(i[0], i[1], i[2]); B.tri(i[0], i[2], i[3]); B.tri(i[0], i[3], i[4]); B.tri(i[0], i[4], i[5]);
}
/** The same leaf in two faces. */
function plain(B, at, dir, side, L, t, tone, nor, w = .42) { const i = [[0, 0], [-w, .45], [0, 1], [w, .45]].map(([u, v]) => B.v(at.clone().addScaledVector(dir, v * L).addScaledVector(side, u * L), nor, t, 0, tone)); B.tri(i[0], i[1], i[2]); B.tri(i[0], i[2], i[3]); }

// ---------- a row of vines, 12 m ----------
const ROW = 12, HALF = ROW / 2;
/** The leafy mass of a row: a lumpy hedge from y0 to y1, half-width w. */
function mass(B, segs, sides, y0, y1, w, amp, L = HALF, box_ = .7) {
  let q = null; const cy = (y0 + y1) / 2, hy = (y1 - y0) / 2, S = (c) => Math.sign(c) * Math.abs(c) ** box_;
  for (let i = 0; i <= segs; i++) { const x = -L + 2 * L * i / segs, row = []; for (let j = 0; j <= sides; j++) { const a = (j % sides) / sides * TAU + .4, o = v3(0, S(Math.sin(a)), S(Math.cos(a))), k = 1 + amp * lump(x, o.y * 2, o.z * 2); row.push(B.v(v3(x, cy + o.y * hy * k, o.z * w * k), v3(0, o.y * .7 + .15, o.z).normalize(), .25 + .6 * (o.y * .5 + .5), 1, .5)); } if (q) for (let j = 0; j < sides; j++) { B.tri(q[j], row[j], q[j + 1]); B.tri(q[j + 1], row[j], row[j + 1]); } q = row; if (!i || i === segs) { const d = i ? 1 : -1, N = v3(d, .15, 0).normalize(), cap = row.map((k) => B.v(v3(B.p[k * 3] + d * .05, cy + (B.p[k * 3 + 1] - cy) * .96, B.p[k * 3 + 2] * .9), N, B.a[k * 3], 1, .5)), e = B.v(v3(x + d * .07, cy, 0), N, .5, 1, .5); for (let j = 0; j < sides; j++) for (const [a, b, c] of [[cap[j], cap[j + 1], e], [row[j], row[j + 1], cap[j]], [row[j + 1], cap[j + 1], cap[j]]]) i ? B.tri(a, c, b) : B.tri(a, b, c); } }
}
function vineRow(lod, { y0 = .62, y1 = 1.62, w = .26, fruit = 0, stake = 1.95, r = rng(31) } = {}) {
  const B = new Build(), cy = (y0 + y1) / 2, hy = (y1 - y0) / 2;
  if (lod === 3) { mass(B, 1, 4, y0 - .1, y1 + .12, w * 1.35, 0); return B; } if (lod === 2) { mass(B, 7, 6, y0 - .04, y1 + .08, w * 1.25, .16); return B; }
  mass(B, lod ? 12 : 24, lod ? 7 : 9, y0 + .06, y1 - .02, w * .84, .22);
  const n = lod ? 200 : 1080, L0 = lod ? .27 : .138;
  for (let k = 0; k < n; k++) {
    const x = -HALF + ROW * (k + r()) / n, a = -.95 + (Math.PI + 1.9) * r(), o = v3(0, Math.sin(a), Math.cos(a)), g = 1 + .22 * lump(x, o.y * 2, o.z * 2) + (r() - .35) * .22, at = v3(x, cy + o.y * hy * g, o.z * w * g * (1 + .25 * r())), nor = v3((r() - .5) * .7, o.y * .8 + .25, o.z).normalize();
    const yaw = (r() - .5) * 2.2, dir = v3(Math.sin(yaw), -.75 + o.y * .7 + r() * .3, o.z * .5 + (r() - .5) * .5).normalize(), sd = v3().crossVectors(dir, nor).normalize(); at.addScaledVector(dir, -L0 * .4); (lod ? plain : broad)(B, at, dir, sd, L0 * (.75 + .5 * r()), .35 + .6 * (o.y * .5 + .5) * (.7 + .3 * r()), r(), nor, lod ? .5 : undefined);
  }
  for (let k = 0, m = lod ? 14 : 34; k < m; k++) {   // shoots standing out of the top
    const x = -HALF + ROW * (k + .2 + .6 * r()) / m, z = (r() - .5) * w * .8, H = .16 + .34 * r() ** 2, lx = (r() - .5) * .3, lz = (r() - .5) * .3, j = lod ? 2 : 5; if (!lod) rod(B, v3(x, y1 - .15, z), v3(x + lx, y1 - .06 + H, z + lz), .006, 3, 1, .5, .003);
    for (let i = 0; i < j; i++) { const t = (i + 1) / j, at = v3(x + lx * t, y1 - .06 + H * t, z + lz * t), a = i * 2.4 + k, dir = v3(Math.cos(a), .35 - .5 * (1 - t), Math.sin(a)).normalize(); (lod ? plain : broad)(B, at, dir, v3().crossVectors(dir, UP).normalize(), (lod ? .21 : .115) * (1.15 - .5 * t), .85 + .15 * t, .35 + .65 * r(), v3(dir.x * .4, 1, dir.z * .4).normalize(), lod ? .5 : undefined); }
  }
  for (let k = 0; k < 10; k++) { const x = -HALF + .6 + 1.2 * k, b = (r() - .5) * .09, c = (r() - .5) * .07; tube(B, lod ? [v3(x, -.25, 0), v3(x + b, y0 + .16, c)] : [v3(x, -.25, 0), v3(x + b * 1.4, .28, c), v3(x + b * .4, y0 + .16, 0)], (t) => .042 - .012 * t + (t < .1 ? .012 : 0), lod ? 3 : 5, 2, { cap: false, tone: .1, t0: .45, t1: .55 }); }
  for (let k = 0; k < 3; k++) post(B, -HALF + ROW * (k + .5) / 3, 0, -.6, stake, .036, .75 + .2 * r());
  if (!lod) for (const y of [y0 - .02, y1 + .05]) for (const s of [-1, 1]) rod(B, v3(-HALF, y, .035 * s), v3(HALF, y, .035 * s), .0045, 3, 3);
  if (!lod && fruit) for (let k = 0; k < 20; k++) { const x = -HALF + ROW * (k + r()) / 20, s = k % 2 ? 1 : -1, c = v3(x, y0 + .19 + .12 * r(), s * w * (.84 + .2 * r())), tone = r(); for (const [y, q, m] of [[.05, .052, 5], [-.02, .045, 5], [-.085, .028, 4]]) tube(B, [c.clone().setY(c.y + y - .045), c.clone().setY(c.y + y), c.clone().setY(c.y + y + .045)], (t) => (t === .5 ? q : q * .45), m, 4, { cap: true, tone, t0: .7, t1: 1 }); }
  return B;
}
/** pal: [shade, light, turned, how much has turned, fruit] */
const leafy = (pal, o = {}) => /* glsl */`{ float kd = vT.y, up = vT.x; vec4 nz = texture2D(uNoise, vW.xz / 19. + vI.z); vec3 a = mix(${C(pal[0])}, ${C(pal[1])}, clamp(vT.z * .65 + (nz.r - .5) * .9 + vI.x * .25 + .1, 0., 1.)); float turn = smoothstep(.42, .62, vT.z * .55 + nz.g * .55 + vI.y * .35 + ${((pal[3] ?? 0) - .62).toFixed(3)}); a = mix(a, ${C(pal[2] || pal[1])}, turn);
  if (kd < 1.5) { float far = distance(vW, uCam); if (kd > .5) { Surf q = triS(vW, nW, ${(o.leafM ?? .95).toFixed(2)}, 5.); float l = dot(q.a / max(meanA(5.), vec3(.002)), vec3(.333)), kf = smoothstep(420., 60., far); a *= mix(1., clamp(l, .25, 2.), kf * .9) * ${(o.core ?? 1).toFixed(2)}; nW = normalize(nW + (q.n - nW) * kf * 1.1); ao = mix(1., q.o, kf); } alb = a * (kd > .5 ? .24 + .86 * up : .40 + .80 * up); ao *= .38 + .62 * up; rough = .55; bfGloss = .45; thru = a * vec3(1.15, 1.25, .5) * up * (kd > .5 ? .25 : .7); alb *= uVeg; thru *= uVeg; }
  else if (kd < 2.5) { float g = texture2D(uNoise, vec2(vW.x + vW.z, vW.y * .25) * 1.7).a; alb = mix(${C(o.trunk || '#4a3a2c')}, ${C(o.post || '#94856c')}, smoothstep(.3, .7, vT.z)) * (.6 + .7 * g); rough = .9; ao = .5 + .5 * up; }
  else if (kd < 3.5) { alb = vec3(.10, .10, .095); rough = .6; } else { alb = ${C(pal[4] || '#3a2145')} * (.7 + .6 * vT.z); rough = .4; ao = .6; thru = alb * .3; } }`;

// ---------- the dry wall of a vine terrace, 6 m, and the earth behind it ----------
function terraceWall(lod, H) {
  const B = new Build(), n = lod ? 2 : 6, W = .55, q = (x, y, z, N, t, kd, tn = .5) => B.v(v3(x, y, z), N, t, kd, tn), F = v3(0, .06, -1).normalize(); let last = null;
  for (let i = 0; i <= n; i++) { const x = -3 + 6 * i / n, j = lod ? 0 : .03 * lump(x, 1, 2), r = [q(x, -1.2, j - .08, F, .4, 1), q(x, H - .10, j, F, 1, 1), q(x, H - .10, j - .05, v3(0, 0, -1), 1, 2), q(x, H, j - .05, v3(0, 0, -1), 1, 2), q(x, H, j - .05, UP, 1, 2), q(x, H, W, UP, 1, 2), q(x, H - .06, W, UP, .8, 3), q(x, H * .42, 1.9, UP, 1, 3), q(x, -.06, 4.6, UP, 1, 3)]; if (last) for (let k = 0; k < 8; k++) { if (k === 1 || k === 3 || k === 5) continue; B.tri(last[k], last[k + 1], r[k]); B.tri(last[k + 1], r[k + 1], r[k]); } last = r; }
  for (const s of [-1, 1]) { const N = v3(s, 0, 0), a = [q(s * 3, -1.2, -.08, N, .4, 1), q(s * 3, -1.2, W + .1, N, .4, 1), q(s * 3, H, W, N, 1, 1), q(s * 3, H, -.05, N, 1, 1)]; if (s > 0) { B.tri(a[0], a[2], a[1]); B.tri(a[0], a[3], a[2]); } else { B.tri(a[0], a[1], a[2]); B.tri(a[0], a[2], a[3]); } }
  return B;
}
const WALLS = /* glsl */`{ vec4 nw = texture2D(uNoise, vec2(vW.x + vW.z, vW.y * .5) / 11.), ns = texture2D(uNoise, vW.xz / 2.7); if (vT.y > 2.5) { Surf q = tint(flatS(vW.xz, 2.1, 7.), 7., mix(cSoil, cTurf, smoothstep(.35, .7, nw.g) * .75), .6); alb = q.a; nW = bend(nW, q.n); rough = .95; ao = q.o; }
  else { Surf q = triS(vW, nW, 1.9, 9.); vec3 st = mix(uWall, cRock2 * 1.7, .45); alb = st * mix(vec3(1.), q.a / meanA(9.), .85) * (.66 + .5 * nw.b) * mix(.92, 1.12, vI.x); if (vT.y > 1.5) alb = st * 1.12 * (.8 + .4 * ns.r); alb = mix(alb, cTurf * .7, smoothstep(.52, .78, nw.g) * .5 * uGreen * smoothstep(-.2, .5, nW.y + .3 * ns.g)); alb *= mix(1., .62, smoothstep(.5, .8, nw.r) * .6); nW = normalize(nW + (q.n - nW) * (vT.y > 1.5 ? .4 : 1.15)); rough = .92; ao = q.o * (.55 + .45 * vT.x); } }`;

// ---------- bush vines ----------
/** ring: Santorini's basket, wound low on the ground; else a little cup on a stock. */
function bushVine(lod, ring) {
  const B = new Build(), r = rng(ring ? 51 : 52); if (lod === 2) { const m = ring ? .30 : .55; let q = null; for (const [y, k] of [[.02, .75], [.4, 1.05], [.85, .6]]) { const row = []; for (let j = 0; j <= 5; j++) { const a = j / 5 * TAU; row.push(B.v(v3(Math.cos(a) * k * .66, y * m * 1.5 + (ring ? 0 : .15), Math.sin(a) * k * .66), v3(Math.cos(a), .5, Math.sin(a)).normalize(), .4 + y * .6, 1, .5)); } if (q) for (let j = 0; j < 5; j++) { B.tri(q[j], row[j], q[j + 1]); B.tri(q[j + 1], row[j], row[j + 1]); } q = row; } const e = B.v(v3(0, m * 1.5 + (ring ? -.12 : .15), 0), UP, .9, 1, .5); for (let j = 0; j < 5; j++) B.tri(q[j], e, q[j + 1]); return B; }
  if (ring) for (let k = 0; k < (lod ? 1 : 3); k++) { const P = []; for (let i = 0; i <= (lod ? 9 : 16); i++) { const a = i / (lod ? 9 : 16) * TAU + k * 2; P.push(v3(Math.cos(a) * (.52 + .03 * Math.sin(a * 3 + k)), .07 + k * .085 + .03 * Math.sin(a * 2 + k * 2), Math.sin(a) * (.52 + .03 * Math.cos(a * 2)))); } tube(B, P, () => (lod ? .07 : .034), lod ? 4 : 5, 2, { cap: false, tone: .15 }); }
  else { tube(B, [v3(0, -.3, 0), v3(.04, .22, .02), v3(-.02, .42, 0)], (t) => .075 - .02 * t, lod ? 4 : 6, 2, { tone: .1 }); if (!lod) for (let k = 0; k < 4; k++) { const a = k * 1.6; tube(B, [v3(0, .38, 0), v3(Math.cos(a) * .2, .52, Math.sin(a) * .2), v3(Math.cos(a) * .3, .78, Math.sin(a) * .3)], (t) => .032 - .016 * t, 4, 2, { tone: .15 }); } }
  for (let k = 0, n = lod ? 46 : 230; k < n; k++) { const a = r() * TAU, y = r(), R = ring ? .30 + .42 * r() : (.18 + .5 * Math.sin(Math.PI * (.22 + .66 * y))) * (.65 + .4 * r()), at = v3(Math.cos(a) * R, ring ? .16 + .26 * y * (1 - Math.abs(R - .5) * 1.5) : .34 + .66 * y, Math.sin(a) * R), o = v3(Math.cos(a) * (ring ? R - .45 : R) * 1.6, .55 + y * .5, Math.sin(a) * (ring ? R - .45 : R) * 1.6).normalize(), b = a + (r() - .5) * 2.4, dir = v3(Math.cos(b), -.15 + .5 * (r() - .4), Math.sin(b)).normalize(); (lod ? plain : broad)(B, at, dir, v3().crossVectors(dir, o).normalize(), (lod ? .25 : .13) * (.75 + .5 * r()), .4 + .6 * y, r(), o, lod ? .5 : undefined); }
  return B;
}

// ---------- a clipped hedge, 3 m ----------
function hedge(lod) {
  const B = new Build(), r = rng(61), H = 1.2, W = .38; if (lod === 3) { mass(B, 1, 4, -.7, H * 1.06, W * 1.3, 0, 1.52); return B; }
  mass(B, [10, 5, 3][lod], [12, 8, 8][lod], -.16, H - (lod < 2 ? .03 : -.02), W * (lod < 2 ? 1.02 : 1.08), .05, 1.52, .42); if (lod === 2) return B;
  const n = lod ? 150 : 780, L = lod ? .17 : .088, S = (c) => Math.sign(c) * Math.abs(c) ** .42;
  for (let k = 0; k < n; k++) { const x = -1.55 + 3.1 * r(), a = -.7 + (Math.PI + 1.4) * r(), g = 1 + .05 * lump(x, Math.sin(a) * 2, Math.cos(a) * 2) + r() * .07, at = v3(x, .52 + S(Math.sin(a)) * .67 * g, S(Math.cos(a)) * W * 1.02 * g), nor = v3((r() - .5) * .8, Math.sin(a) * .9 + .15, Math.cos(a) * .9 + (r() - .5) * .5).normalize(), t = v3(r() - .5, r() - .3, r() - .5), dir = t.addScaledVector(nor, .35 - t.dot(nor) * .8).normalize(); if (at.y < -.1) continue; plain(B, at.addScaledVector(nor, -L * .15), dir, v3().crossVectors(dir, nor).normalize(), L * (.7 + .7 * r()), .35 + .6 * Math.min(1, Math.max(0, at.y / H)) * (.75 + .25 * r()), r(), nor, .30); }
  for (const s of [-1, 1]) for (let k = 0; k < (lod ? 14 : 70); k++) { const y = .02 + 1.12 * r(), nor = v3(s, .2, (r() - .5) * .8).normalize(), dir = v3(s * .3, r() - .4, r() - .5).normalize(); plain(B, v3(s * (1.55 + .05 * r()), y, (r() - .5) * W * 1.8), dir, v3().crossVectors(dir, nor).normalize(), L * (.7 + .7 * r()), .35 + .55 * y / H, r(), nor, .30); }   // (its ends)
  return B;
}

// ---------- lupins: a clump of spires ----------
function lupin(lod) {
  const B = new Build(), r = rng(71), N = lod === 3 ? 3 : 7;
  for (let k = 0; k < N; k++) {
    const a = k * 2.4 + r(), d = k ? .13 + .15 * r() + k * .012 : 0, x = Math.cos(a) * d, z = Math.sin(a) * d, H = (.66 + .34 * r()) * (1 - d * .5), R = (.058 + .012 * r()) * [1, 1.1, 1.5, 2.5][lod], lx = x * .25, lz = z * .25, h0 = H * .40, c = r();
    const at = (t) => v3(x + lx * t, h0 + (H - h0) * t, z + lz * t), rad = (t) => R * Math.min(1, .55 + t * 2.6) * (1 - .86 * t ** 1.7);
    if (lod < 2) tube(B, [v3(x, 0, z), at(0), ...(lod ? [] : [at(.9)])], () => .0085, 3, 2, { cap: false, tone: .5, t0: .3, t1: .8 });
    if (lod === 0) { const w = 11; for (let i = 0; i < w; i++) { const t = i / w, m = Math.round(7 - 3.4 * t); for (let j = 0; j < m; j++) { const b = j / m * TAU + i * .9 + r() * .3, o = v3(Math.cos(b), 0, Math.sin(b)), p = at(t + r() * .025), q = rad(t), s = v3(-o.z, 0, o.x), up = .035 * (1.15 - .75 * t), n = o.clone().setY(.35).normalize(), e = [B.v(p.clone().addScaledVector(o, q * .25), n, t, 4, c), B.v(p.clone().addScaledVector(o, q * .82).addScaledVector(s, up * .62).setY(p.y + up * .35), n, t, 4, c), B.v(p.clone().addScaledVector(o, q * 1.15).setY(p.y + up * .95), n, t + .08, 4, c), B.v(p.clone().addScaledVector(o, q * .82).addScaledVector(s, -up * .62).setY(p.y + up * .35), n, t, 4, c)]; B.tri(e[0], e[1], e[2]); B.tri(e[0], e[2], e[3]); } } tube(B, [at(0), at(.5), at(1)], (t) => rad(t) * .42, 5, 4, { tone: c, t0: 0, t1: 1 }); }
    else tube(B, lod === 1 ? [at(-.02), at(.12), at(.55), at(1)] : lod === 2 ? [at(-.05), at(.25), at(1)] : [at(-.2), at(1)], (t) => (lod === 3 ? R * (1 - .8 * t) : lod === 2 ? [R * .6, R, R * .18][Math.round(t * 2)] : rad(Math.min(1, [0, .12, .55, 1][Math.round(t * 3)]))), [0, 6, 4, 3][lod], 4, { tone: c, t0: 0, t1: 1, cap: lod < 3 });
  }
  if (lod === 3) { const q = [0, 1, 2, 3].map((j) => B.v(v3(Math.cos(j * 1.571) * .45, .12, Math.sin(j * 1.571) * .45), UP, .5, 0, .5)); B.tri(q[0], q[2], q[1]); B.tri(q[0], q[3], q[2]); return B; }
  for (let k = 0, n = [24, 13, 6][lod]; k < n; k++) { const a = k * 2.4 + r(), d = .12 + .30 * r(), y = .10 + .28 * r(), c = v3(Math.cos(a) * d, y, Math.sin(a) * d), m = [8, 5, 4][lod], L = [.115, .15, .24][lod], tone = r(); if (!lod) rod(B, v3(c.x * .3, 0, c.z * .3), c, .004, 3, 2, .5); for (let j = 0; j < m; j++) { const b = j / m * TAU + a, dir = v3(Math.cos(b), .30 - .25 * r(), Math.sin(b)).normalize(); plain(B, c, dir, v3(-Math.sin(b), 0, Math.cos(b)), L, .45 + .4 * r(), tone, v3(dir.x * .3, 1, dir.z * .3).normalize(), lod ? .30 : .17); } }
  return B;
}
const LUPINE = ['#5a4c9c', '#6e63b0', '#8d58a4', '#b45c8e', '#cc86ac', '#6474b0', '#e4dccb'];
const LUPINE_BLUE = ['#4d4b9e', '#5a5cb0', '#6a63b4', '#5550a6', '#7d74c0', '#6474b0', '#b9b4d8'];
const LUPINS = /* glsl */`{ float kd = vT.y; if (kd > 3.5) { int i = int(vI.x * 6.99); vec3 f = ${LUPINE.map((c, i) => `i == ${i} ? ${C(c)} : `).join('')}${C(LUPINE[0])}; float t = vT.x, far = distance(vW, uCam); vec3 pale = mix(f, vec3(.80, .78, .80), .5); alb = mix(mix(f * .85, f * 1.15, vT.z), pale, smoothstep(.45, 1., t) * .75); alb = mix(alb, vec3(.30, .38, .16), smoothstep(.88, 1.05, t) * .7); if (far > 12.) { float w = fract(vW.y * 26. + vL.x * 9.); alb *= mix(1., .62 + .6 * w, smoothstep(12., 18., far) * smoothstep(90., 40., far)); } rough = .7; bfGloss = .3; thru = alb * .5; ao = .62 + .38 * t; }
  else if (kd < 1.5) { alb = mix(${C('#3f6a30')}, ${C('#6f9a4e')}, vT.z * .7 + vI.y * .3) * (.45 + .75 * vT.x); rough = .6; bfGloss = .4; ao = .4 + .6 * vT.x; thru = alb * vec3(1.1, 1.2, .5) * .6; alb *= uVeg; } else { alb = ${C('#5f7f42')} * (.5 + .5 * vT.x); rough = .7; } }`;

// ---------- tussock ----------
function tussock(lod) {
  const B = new Build(), r = rng(81), n = [150, 60, 22][lod], seg = [4, 2, 1][lod], wide = [.011, .022, .05][lod];
  for (let k = 0; k < n; k++) { const a = r() * TAU, d = Math.sqrt(r()) * .15, f = a + (r() - .5) * 1.1, H = .62 + .42 * r(), out = (.18 + .62 * r() ** 1.3) * H, w = wide * (.7 + .6 * r()), tone = r(), o = v3(Math.cos(f), 0, Math.sin(f)), s = v3(-o.z, 0, o.x), b0 = v3(Math.cos(a) * d, -.05, Math.sin(a) * d); let q = null; for (let i = 0; i <= seg; i++) { const t = i / seg, y = H * (1.32 * t - .5 * t * t * (.5 + out / H)), p = b0.clone().addScaledVector(o, out * t * t).setY(b0.y + y), nn = o.clone().multiplyScalar(.5 + .4 * t).setY(.75).normalize(), ww = w * (1 - t * t); if (i === seg) { const e = B.v(p, nn, 1, 0, tone); B.tri(q[0], q[1], e); } else { const e = [B.v(p.clone().addScaledVector(s, -ww), nn, t, 0, tone), B.v(p.clone().addScaledVector(s, ww), nn, t, 0, tone)]; if (q) { B.tri(q[0], q[1], e[0]); B.tri(q[1], e[1], e[0]); } q = e; } } }
  return B;
}
const TUSSOCK = (a, b) => /* glsl */`{ float t = vT.x; vec3 c = mix(${C(a)}, ${C(b)}, clamp(vT.z * .7 + (vI.x - .5) * .7 + .15, 0., 1.)); alb = mix(c * vec3(.42, .44, .36), c * 1.12, smoothstep(0., .75, t)); nW = normalize(mix(nW, vec3(0., 1., 0.), .35)); rough = .6; bfGloss = .35; ao = .25 + .75 * smoothstep(0., .6, t); thru = c * ao * .6; }`;

// ---------- giant cacti ----------
/** arms: how many branch off the column. The Uyuni islands' cardón: a ribbed column furred with gold spines. */
function cactus(lod, arms, H = 7) {
  const B = new Build(), r = rng(91 + arms), n = [26, 12, 6][lod], K = [9, 5, 2][lod], rib = [.13, .16, 0][lod];
  const R = (R0) => (t) => R0 * (.80 + .26 * Math.sin(Math.min(1, t * 1.25 + .12) * 2.5)) * (t > .985 ? .30 : t > .93 ? .74 : 1), S = (P) => P;
  const line = (f, k) => { const u = []; for (let i = 0; i <= k; i++) u.push(i / k); if (lod < 2) u.push(.955, .99); u.sort((a, b) => a - b); return u.filter((t) => lod === 2 || t < .95 || t === .955 || t === .99).map(f); };
  const col = (f, R0, k) => tube(B, S(line(f, k)), (q) => { const m = line((t) => t, k), i = Math.round(q * (m.length - 1)); return R(R0)(m[i]); }, n, 5, { rib, t0: .35, t1: 1 });
  col((t) => v3(.10 * Math.sin(t * 2.4), -.35 + (H + .35) * t, .07 * Math.sin(t * 3 + 1)), .27, K);
  for (let k = 0; k < arms; k++) { const a = k * TAU / arms + r() * .8, y = H * (.24 + .26 * r()), L = H * (.26 + .34 * r()), e = .55 + .22 * r(), o = v3(Math.cos(a), 0, Math.sin(a)); col((t) => { const u = t * (L + e * 1.4), b = Math.min(1, u / (e * 1.7)), g = b * Math.PI / 2; return o.clone().multiplyScalar(.12 + e * Math.sin(g)).setY(y + e * .55 * (1 - Math.cos(g)) + Math.max(0, u - e * 1.7)); }, .19, Math.max(2, K - (lod ? 1 : 0))); }
  return B;
}
const CACTUS = /* glsl */`{ float cr = vT.z, far = distance(vW, uCam), nz = texture2D(uNoise, vW.xz / 3. + vW.y / 5.).r; vec3 skin = mix(${C('#4f5f36')}, ${C('#6f7a42')}, clamp(nz * 1.1 - .1 + vI.x * .3, 0., 1.)), gold = mix(${C('#b89a55')}, ${C('#e2cd8e')}, vI.y * .5 + nz * .5); float tuft = smoothstep(.62, 1., cr), dots = mix(.62, .35 + .65 * smoothstep(.25, .6, abs(fract(vW.y * 9.) - .5) * 2.), smoothstep(45., 12., far)); float fur = smoothstep(.45, 1., vT.x) * .35;
  float k = clamp(max(tuft * dots, fur * .8), 0., 1.) * mix(1., .75, smoothstep(40., 140., far)); alb = mix(skin * (.55 + .5 * cr), gold, k * .85); alb = mix(alb, ${C('#6a5a44')}, smoothstep(1.1, .1, vL.y) * .55); rough = .8; bfGloss = .3; ao = mix(.55, 1., cr) * (.6 + .4 * smoothstep(0., 1., vL.y)); thru = gold * pow(1. - abs(dot(normalize(uCam - vW), nW)), 2.) * .9; }`;

// ---------- coral rock ----------
function boulder(lod) {
  const g = new THREE.IcosahedronGeometry(1, [4, 2, 1][lod]), P = g.attributes.position, B = new Build(), map = new Map(), at = []; const N = (x, y, z) => Math.sin(x * 2.3 + y * 1.7 + 1) * Math.sin(z * 2.9 - y * 1.1 + 2);
  const cell = (p) => { let a = 9, b = 9; for (let i = 0; i < 34; i++) { const y = 1 - 2 * (i + .5) / 34, q = Math.sqrt(1 - y * y), h = i * 2.39996 + Math.sin(i * 7.1) * .4, d = Math.hypot(p.x - Math.cos(h) * q, p.y - y, p.z - Math.sin(h) * q); if (d < a) { b = a; a = d; } else if (d < b) b = d; } return Math.min(1, (b - a) * 3.2); };
  for (let i = 0; i < P.count; i++) { const v = v3(P.getX(i), P.getY(i), P.getZ(i)), key = `${v.x.toFixed(3)},${v.y.toFixed(3)},${v.z.toFixed(3)}`; if (!map.has(key)) { const c = cell(v), k = .70 + .30 * Math.sqrt(c) + .20 * N(v.x, v.y, v.z) + .07 * lump(v.x * 3, v.y * 3, v.z * 3); map.set(key, { p: v.clone().multiply(v3(k * 1.1, k * .82, k)), n: v3(0, 0, 0), c }); } at.push(map.get(key)); }
  for (let i = 0; i < at.length; i += 3) { const n = v3().crossVectors(at[i + 1].p.clone().sub(at[i].p), at[i + 2].p.clone().sub(at[i].p)); for (let j = 0; j < 3; j++) at[i + j].n.add(n); }
  for (const q of map.values()) q.i = B.v(q.p, q.n.normalize(), .55 + .45 * q.c, 0, .5 + q.p.y * .5); for (let i = 0; i < at.length; i += 3) B.tri(at[i].i, at[i + 1].i, at[i + 2].i); return B;
}
/** Uyuni's island: the kit's own hump (tools/blender/andes/salar.py isla), so what stands on it still does. x along the shore, z away from the rider. */
const IA = 74, IB = 30, hump = (u, v) => Math.max(0, 1 - u * u - v * v), edge = (x, z) => { const u = x / IA, v = z / IB; return hump(u * (1 + .08 * Math.sin(v * 5 + 1)), v * (1 + .16 * Math.sin(u * 7))); };
const islandY = (x, z) => { const y = -z, u = x / IA, v = y / IB, e = hump(u * (1 + .08 * Math.sin(v * 5 + 1)), v * (1 + .16 * Math.sin(u * 7))); if (e <= 0) return -.6; const ridge = .62 + .38 * Math.exp(-(((u - .28) / .3) ** 2)) - .3 * Math.exp(-(((u + .28) / .14) ** 2)), wob = Math.sin(x * .13 + 1.2) * Math.cos(y * .19) * .5 + Math.sin(x * .31 + y * .23) * .28 + Math.sin(x * .07 - y * .11 + 2) * .5, s = e ** .62 * 21 * ridge + wob * 1.5 * Math.min(1, e * 4), st = 3; const h = -.6 + s * .62 + (Math.floor(s / st) + Math.min(1, (((s % st) + st) % st) / st * 1.7)) * st * .38 + .2; return hump(u, v) > .03 ? Math.max(.5 + .3 * Math.sin(x * .7 + y), h) : h; };
function island(lod) {
  const B = new Build(), nx = [190, 84, 34][lod], nz = [84, 38, 16][lod], X = (i) => -IA * 1.02 + 2.04 * IA * i / nx, Z = (j) => -IB * 1.2 + 2.4 * IB * j / nz, id = [], e = .8;
  const knob = (x, z) => { let a = 9; const S = 3.1, ci = Math.floor(x / S), cj = Math.floor(z / S); for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) { const p = ci + i, q = cj + j, h = Math.sin(p * 127.1 + q * 311.7) * 43758.5, g = Math.sin(p * 269.5 + q * 183.3) * 43758.5, dx = (p + .5 + (h - Math.floor(h) - .5) * .8) * S - x, dz = (q + .5 + (g - Math.floor(g) - .5) * .8) * S - z; a = Math.min(a, Math.hypot(dx, dz) / S); } return Math.max(0, 1 - a * 1.5); };
  const f = (x, z) => { const y = islandY(x, z); return y < -.5 ? y : y + (lod < 2 ? (knob(x, z) - .3) * 1.5 * Math.min(1, edge(x, -z) * 9) : 0) + .15 * lump(x * .6, 0, z * .6); };
  for (let i = 0; i <= nx; i++) for (let j = 0; j <= nz; j++) { const x = X(i), z = Z(j), y = f(x, z), n = v3(f(x - e, z) - f(x + e, z), 2 * e, f(x, z - e) - f(x, z + e)).normalize(); id.push(B.v(v3(x, y, z), n, lod < 2 ? .45 + .55 * Math.min(1, knob(x, z) * 1.7) : .8, 1, Math.max(0, Math.min(1, y / 22)))); }
  for (let i = 0; i < nx; i++) for (let j = 0; j < nz; j++) { const a = i * (nz + 1) + j, b = a + nz + 1; if (Math.max(B.p[a * 3 + 1], B.p[b * 3 + 1], B.p[a * 3 + 4], B.p[b * 3 + 4]) < -.55) continue; B.tri(id[a], id[a + 1], id[b]); B.tri(id[a + 1], id[b + 1], id[b]); } return B;
}
const CORAL = /* glsl */`{ float far = distance(vW, uCam); vec4 nz = texture2D(uNoise, vW.xz / 23. + vW.y / 31.), nf = texture2D(uNoise, vec2(vW.x + vW.z, vW.y * 1.3) / 5.); Surf a = triS(vW, nW, 2.3, 3.), b = triS(vW + 7., nW, 7.5, 3.); float k = smoothstep(15., 90., far); float l = dot(mix(a.a, b.a, .35 + .55 * k) / meanA(3.), vec3(.333)); vec3 c = mix(${C('#7d5a42')}, ${C('#a98562')}, clamp(nz.r * 1.6 - .3, 0., 1.)); c = mix(c, ${C('#c9b08a')}, smoothstep(.55, .8, nf.g) * .5);
  float flat_ = smoothstep(.72, .93, nW.y + (nz.g - .5) * .25); alb = c * mix(1., clamp(l, .35, 1.7), .75); vec3 dust = mix(${C('#a8925f')}, ${C('#8d8450')}, nz.b); if (vT.y > .5) alb = mix(alb, dust * mix(1., clamp(l, .6, 1.4), .5), flat_ * .75); float salt = smoothstep(1.3, .1, vL.y + (nf.r - .5) * 1.1); if (vT.y > .5) alb = mix(alb, ${C('#d9cdb6')} , salt * .8); alb *= .42 + .62 * vT.x; ao = a.o * (.45 + .55 * vT.x); nW = normalize(nW + (a.n - nW) * mix(1.1, .3, k) + (b.n - nW) * .7); rough = .95; bfGloss = .2; }`;

// ---------- a leafy ball: a garden shrub, a small tree's crown ----------
function ball(lod) {
  const B = new Build(), r = rng(101), g = new THREE.IcosahedronGeometry(1, [2, 1, 1][lod]), P = g.attributes.position, k0 = [.80, .84, 1][lod]; for (let i = 0; i < P.count; i += 3) B.tri(...[0, 1, 2].map((j) => { const o = v3(P.getX(i + j), P.getY(i + j), P.getZ(i + j)), k = k0 * (1 + .16 * lump(o.x * 1.6, o.y * 1.6, o.z * 1.6)); return B.v(o.clone().multiplyScalar(k), o, .30 + .55 * (o.y * .5 + .5), 1, .5); })); if (lod === 2) return B;
  for (let i = 0, n = lod ? 80 : 330, L = lod ? .40 : .21; i < n; i++) { const y = 1 - 2 * (i + .5) / n, q = Math.sqrt(1 - y * y), a = i * 2.39996, o = v3(Math.cos(a) * q, y, Math.sin(a) * q), k = 1 + .16 * lump(o.x * 1.6, o.y * 1.6, o.z * 1.6) + (r() - .5) * .22, t = v3(r() - .5, r() - .3, r() - .5), dir = t.addScaledVector(o, .45 - t.dot(o) * .7).normalize(); plain(B, o.clone().multiplyScalar(k * .92).addScaledVector(dir, -L * .3), dir, v3().crossVectors(dir, o).normalize(), L * (.7 + .6 * r()), .35 + .6 * (y * .5 + .5) * (.75 + .25 * r()), r(), o.clone().addScaledVector(UP, .25).normalize(), .32); }
  return B;
}
const LUPINS_BLUE = LUPINE.reduce((s, c, i) => s.replaceAll(C(c), C(LUPINE_BLUE[i])), LUPINS);
/** Leaves in the piece's own colour (vI.rgb), varied a little; vI.a > 0: that share of them in flower (bloom). */
const LEAFBALL = /* glsl */`{ float up = vT.x, far = distance(vW, uCam); vec3 a = vI.rgb * mix(.72, 1.34, clamp(vT.z * .7 + (texture2D(uNoise, vW.xz / 7. + vW.y / 5.).r - .5) * .8 + .15, 0., 1.)); if (vT.y > .5) { Surf q = triS(vW, nW, .9, 5.); float l = dot(q.a / max(meanA(5.), vec3(.002)), vec3(.333)), kf = smoothstep(420., 40., far); a *= mix(1., clamp(l, .25, 2.), kf * .9); nW = normalize(nW + (q.n - nW) * kf); ao = mix(1., q.o, kf); } alb = a * (vT.y > .5 ? .26 + .84 * up : .40 + .80 * up); ao *= .4 + .6 * up; rough = .6; bfGloss = .4; thru = a * vec3(1.15, 1.2, .5) * up * (vT.y > .5 ? .2 : .6); alb *= uVeg; thru *= uVeg; }`;

// ---------- a fern hanging from a bank, a palm's head ----------
function frond(lod) {
  const B = new Build(), r = rng(111), n = [13, 11, 7][lod], seg = [8, 5, 3][lod]; for (let k = 0; k < n; k++) { const a = k * 2.39996 + r(), L = .7 + .45 * r(), e = 1.15 - .75 * r(), f = v3(Math.cos(a), 0, Math.sin(a)), s = v3(-f.z, 0, f.x), tone = r(); let q = null; for (let i = 0; i <= seg; i++) { const t = i / seg, p = f.clone().multiplyScalar(L * t * Math.cos(e)).setY(L * (Math.sin(e) * t - .95 * t * t)), w = .13 * Math.sin(Math.min(1, t * .9 + .12) * 3.0) + .004, nn = v3(f.x * .35, .9, f.z * .35).normalize(); if (lod) { const e2 = [B.v(p.clone().addScaledVector(s, w), nn, .35 + .65 * t, 0, tone), B.v(p.clone().addScaledVector(s, -w), nn, .35 + .65 * t, 0, tone)]; if (q) { B.tri(q[0], q[1], e2[0]); B.tri(q[1], e2[1], e2[0]); } q = e2; } else if (i) { for (const b of [-1, 1]) for (const h of [0, .5]) { const c = p.clone().lerp(q, h); plain(B, c, s.clone().multiplyScalar(b).addScaledVector(f, .5).addScaledVector(UP, -.18).normalize(), f, w * 1.2, .35 + .65 * t, tone, nn, .24); } } if (!lod) q = p; } }
  return B;
}
function palmHead(lod) {
  const B = new Build(), r = rng(121), n = [30, 22, 12][lod], seg = [14, 6, 3][lod]; for (let k = 0; k < n; k++) { const a = k * 2.39996 + r() * .3, age = k / n, el = 1.35 - age * 2.0, L = 3.5 + .7 * r(), f = v3(Math.cos(a), 0, Math.sin(a)), s = v3(-f.z, 0, f.x), tone = age > .88 ? 1.4 : r() * .9, at = (t) => f.clone().multiplyScalar(L * t * Math.cos(el - t * .5) + .12).setY(L * (Math.sin(el) * t - (.58 + age * .3) * t * t) + .25); let q = null;
    for (let i = 0; i <= seg; i++) { const t = i / seg, p = at(t), d = at(Math.min(1, t + .04)).sub(at(Math.max(0, t - .04))).normalize(), nn = v3().crossVectors(s, d).normalize(); if (nn.y < 0) nn.negate(); const w = .62 * Math.sin(Math.min(1, t * 1.15 + .14) * 2.75) * (1 - .25 * t), mid = B.v(p, nn, .4 + .6 * t, 0, tone);
      if (lod) { const e = [mid, ...[-1, 1].map((b) => B.v(p.clone().addScaledVector(s, b * w * .8).addScaledVector(UP, -w * .42), nn.clone().addScaledVector(s, b * .4).normalize(), .4 + .6 * t, 0, tone))]; if (q) for (const b of [1, 2]) { B.tri(q[0], q[b], e[0]); B.tri(q[b], e[b], e[0]); } q = e; }
      else { if (i > 1) for (const b of [-1, 1]) for (const h of [0, .33, .66]) { const c = p.clone().lerp(q, h), dir = s.clone().multiplyScalar(b * .85).addScaledVector(d, .55).addScaledVector(UP, -.42 - age * .4).normalize(); plain(B, c, dir, d, w * (.95 + .2 * r()), .4 + .6 * t, tone, nn.clone().addScaledVector(s, b * .4).normalize(), .055); } if (i) { const u = d.clone().cross(nn).multiplyScalar(.03 * (1 - t) + .006), e = [B.v(q.clone().add(u), nn, .5, 0, 1.2), B.v(q.clone().sub(u), nn, .5, 0, 1.2), B.v(p.clone().add(u), nn, .5, 0, 1.2), B.v(p.clone().sub(u), nn, .5, 0, 1.2)]; B.tri(e[0], e[1], e[2]); B.tri(e[1], e[3], e[2]); } q = p; } } }
  return B;
}
const FROND = (a, b, dry) => /* glsl */`{ float t = vT.x; vec3 c = mix(${C(a)}, ${C(b)}, clamp(vT.z * .75 + (vI.x - .5) * .5 + .1, 0., 1.)); if (vT.z > 1.1) c = ${C(dry)}; alb = c * (.40 + .72 * t); rough = .5; bfGloss = .5; ao = .3 + .7 * t; thru = c * vec3(1.15, 1.25, .5) * t * .7; alb *= uVeg; thru *= uVeg; }`;
const STONES = /* glsl */`{ Surf q = stone(vW * 1.7 + vI.a * 9., nW, distance(vW, uCam)); float l = dot(q.a, vec3(.3, .59, .11)) / max(dot(mix(cRock, cRock2, .5), vec3(.3, .59, .11)), .01); vec3 own = vI.rgb * min(1., .32 / max(dot(vI.rgb, vec3(.3, .59, .11)), .01)); alb = mix(own * clamp(l, .45, 1.8), q.a, .3) * (.7 + .4 * vT.x); vec4 nm = texture2D(uNoise, vW.xz / 9.); alb = mix(alb, cTurf * .75, smoothstep(.70, .92, nW.y + (nm.g - .5) * .6) * uGreen * .6); nW = q.n; rough = .92; ao = q.o * (.6 + .4 * vT.x); }`;

// ---------- what goes where ----------
const green = (q) => q.col[1] > q.col[0] * 1.02 && q.col[1] > q.col[2] * 1.15, lean3 = (r, k) => ({ tx: (r() - .5) * k, tz: (r() - .5) * k });
/** The model's pieces that pass `is`, as new shapes of the same size and place. grow: a little larger; tint: how to colour them. */
const instead = (is, grow_ = 1, tint = (c) => c, o = {}) => ({ r, geo }) => piecesOf(geo).filter(is).map((q) => ({ x: q.c[0], y: q.c[1] + (o.dy || 0) * q.s[1], z: q.c[2], a: o.turn ? r() * TAU : 0, sx: q.s[0] / 2 * grow_, sy: q.s[1] / 2 * grow_, sz: q.s[2] / 2 * grow_, ...(o.lean ? lean3(r, o.lean) : {}), t: [...tint(q.col), r()] }));
const BALLS = (key, is, grow_, tint, o) => ({ key, title: 'shrubs', shader: 'leafball', drape: 'none', sway: .012, r: 1.2, dist: [16, 60], reach: 1600, lods: () => [0, 1, 2].map(ball), surface: LEAFBALL, kids: instead(is, grow_, tint, o) });
const BOULDERS = (key, is, grow_ = 1.05) => ({ key, title: 'boulders', shader: 'boulders', r: 1, dist: [14, 60], reach: 1200, solid: true, caps: [250, 1500], lods: () => [0, 1, 2].map(boulder), surface: STONES, kids: instead(is, grow_, (c) => c, { turn: true, lean: .5 }) });
const pick = (l, r) => l[Math.floor(r() * l.length) % l.length];
/** Rows along x at each z of zs, from x0 to x1, in 12 m lengths. */
const rowKids = (x0, x1, zs, along = 'x') => ({ r }) => zs.flatMap((z) => { const n = Math.max(1, Math.round((x1 - x0) / ROW)), L = (x1 - x0) / n, hue = r(), out = []; for (let i = 0; i < n; i++) { const c = x0 + L * (i + .5), flip = r() < .5 ? Math.PI : 0; out.push({ x: along === 'x' ? c : z, z: along === 'x' ? z : c, a: flip + (along === 'x' ? 0 : Math.PI / 2), sx: L / ROW, sy: .95 + .1 * r(), t: [r(), hue * .6 + .4 * r(), r(), 0] }); } return out; });
const VINE = (key, pal, zs, x0, x1, o = {}) => ({ key, title: 'vines', shader: `vine-${o.pal || key}`, drape: 'row', sway: .035, r: 6, dist: [15, 58, 300], reach: o.reach || 6000, lods: () => [0, 1, 2, 3].map((k) => vineRow(k, { fruit: pal[4] ? 1 : 0, ...o.row })), surface: leafy(pal, o), kids: rowKids(x0, x1, zs, o.along) });
const GREEN = ['#2f4a1a', '#6d8c34', '#9c9640', .10, '#8c9a4a'], CAPE = ['#3a5722', '#7a963a', '#a89a3c', .1, '#3a2145'], TUSCAN = ['#3b5524', '#7f9640', '#a8963e', .18, '#3a2145'], OTAGO = ['#6f6426', '#b8963a', '#94502a', .31], LAKES = ['#3d5a26', '#7b9440', '#b09a40', .16], NOV = ['#665a2a', '#a08a40', '#86502c', .22], PUMICE = ['#4a6030', '#8a9a4c', '#a8984c', .15];
const range = (a, step, n) => Array.from({ length: n }, (_, i) => a + step * i);
const wallKids = (L, H) => ({ r, slope }) => { const g = slope(0, 8); if (g < .10) return []; const n = Math.round(L / 6), out = []; for (let i = 0; i < n; i++) out.push({ x: -L / 2 + 6 * (i + .5) * (L / 6 / n), z: 0, sx: L / 6 / n, sy: Math.min(1.25, .7 + g * .9), t: [r(), r(), r(), 0] }); return out; };
const TERRACE = (key, L, H) => ({ key: `${key}-wall`, title: 'terrace walls', shader: 'terrace', drape: 'row', r: 3, dist: [45], reach: 6000, shadows: 1, lods: () => [terraceWall(0, H), terraceWall(1, H)], surface: WALLS, kids: wallKids(L, H) });
const HEDGE = (key, kids, pal) => ({ key, title: 'hedges', shader: `hedge-${key}`, drape: 'row', sway: .006, r: 1.6, dist: [15, 48, 170], reach: 2500, lods: () => [0, 1, 2, 3].map(hedge), surface: leafy(pal, { leafM: .55, core: .95 }), kids });
const BUSH = (key, ring, pal, kids) => ({ key, title: 'bush vines', shader: `bush-${key}`, drape: 'root', sway: .02, sink: .02, r: .8, dist: [22, 80], reach: 1800, lods: () => [0, 1, 2].map((k) => bushVine(k, ring)), surface: leafy(pal, { trunk: '#3a2e25' }), kids });
const grid = (nx, nz, dx, dz, jit = .25, s = [.85, 1.2]) => ({ r }) => { const out = []; for (let i = 0; i < nx; i++) for (let j = 0; j < nz; j++) out.push({ x: (i - (nx - 1) / 2) * dx + (j % 2) * dx * .4 + (r() - .5) * jit * 2, z: (j - (nz - 1) / 2) * dz + (r() - .5) * jit * 2, a: r() * TAU, ...((k) => ({ sx: k, sy: k * (.9 + .2 * r()), sz: k }))(s[0] + (s[1] - s[0]) * r()), t: [r(), r(), r(), 0] }); return out; };
/** One colour to a drift, with strays, as they seed: the colour comes from the place, so neighbours agree. */
const drift = ({ r, wx, wz }) => { const out = [], base = Math.sin(wx * .021) + Math.sin(wz * .027 + 1) + Math.sin((wx + wz) * .011); for (let i = 0; i < 34; i++) { const x = -7.2 + 14.4 * r(), z = (r() + r() + r() - 1.5) * 2.5 + .5 * Math.sin(x * .7 + base * 3), k = .8 + .5 * r(), w = (Math.sin(base * 2.2 + x * .32) * .5 + .5) * .84; out.push({ x, z, a: r() * TAU, sx: k, sz: k, sy: k * (.85 + .3 * r()), t: [r() < .28 ? r() : Math.max(0, Math.min(1, w + (r() - .5) * .26)), r(), r(), 0] }); } return out; };
const tufts = (n, X, Z, s0, s1) => ({ r }) => Array.from({ length: n }, () => { const k = s0 + (s1 - s0) * r(); return { x: (r() - .5) * X * 2, z: (r() - .5) * Z * 2, a: r() * TAU, sx: k, sz: k, sy: k * (.85 + .3 * r()), tx: (r() - .5) * .2, tz: (r() - .5) * .2, t: [r(), r(), r(), 0] }; });
const TUFT = (key, a, b, kids) => ({ key, title: 'tussock', shader: `tussock-${key}`, drape: 'root', sway: .10, sink: .03, r: .6, dist: [14, 45], reach: 420, shadows: 1, caps: [500, 2500], lods: () => [0, 1, 2].map(tussock), surface: TUSSOCK(a, b), kids });
const CARDON = (arms, kids) => ({ key: `cardon${arms}`, title: 'cacti', shader: 'cardon', r: 2, dist: [55, 170], reach: 5000, solid: true, shadows: 3, lods: () => [0, 1, 2].map((k) => cactus(k, arms)), surface: CACTUS, kids });
const ROCKS = (kids) => ({ key: 'coral', title: 'coral rock', shader: 'coral', r: 2, dist: [40, 140], reach: 4000, solid: true, shadows: 3, lods: () => [0, 1, 2].map(boulder), surface: CORAL, kids });
/** Where the island's cacti and rocks stand (the same for every island; its turn and size differ). kind 0–3: arms; 4 rock */
const ISLE = (() => {
  const r = rng(97), out = [], put = (kind, x, z, k, dy = 0) => out.push({ kind, x, z, y: Math.max(islandY(x, z), 0) + dy, a: r() * TAU, k, t: [r(), r(), r(), 0], w: 1 + (r() - .5) * .4 }), hut = (x, z) => x > 3 && x < 17 && z < -21;
  for (let k = 0; k < 190; k++) { const a = r() * TAU, e = Math.sqrt(r()) * .93, x = Math.cos(a) * IA * e, z = Math.sin(a) * IB * e; if (islandY(x, z) < .9 || hut(x, z) || out.some((q) => Math.hypot(q.x - x, q.z - z) < 2.4)) continue; const u = r(); put(u < .52 ? 0 : u < .74 ? 1 : u < .90 ? 2 : 3, x, z, .32 + .95 * r() ** .8, -.1); }
  for (let k = 0; k < 150; k++) { const u = -.95 + 1.9 * r(), near = r() < .72, v = (near ? -1 : 1) * Math.sqrt(Math.max(.03, 1 - u * u)) * (.80 + .24 * r()), x = u * IA, z = v * IB / (1 + .16 * Math.sin(u * 7) * (near ? 1 : -1)); if (hut(x, z)) continue; put(4, x, z, .4 + 1.7 * r() ** 2.4, -.05); }
  for (let k = 0; k < 60; k++) { const a = r() * TAU, e = Math.sqrt(r()) * .8, x = Math.cos(a) * IA * e, z = Math.sin(a) * IB * e; if (!hut(x, z)) put(4, x, z, .5 + 1.0 * r() ** 2, -.2); } return out;
})();
const KNUCKLE = [[0, 0, 0, 0, 0], [0, 0, 3.0, 4], [-3.2, -1.2, 1.9, 4], [3.0, .8, 2.2, 4], [1.2, -2.4, 1.3, 4], [-1.4, 2.6, 1.7, 4], [5.6, -.9, .9, 4], [-5.6, .2, .8, 4], [-4.4, 2.6, .5, 4], [4.6, 2.2, .6, 4]].slice(1), STAND = [[-.4, -.2, 1.8, 8.2, 3], [2.9, .6, 1.2, 6.0, 1], [-3.1, -1.1, 1.0, 4.8, 2], [1.2, -2.3, .7, 3.0, 0], [-1.4, 2.5, .9, 5.6, 1]];
const isle = (kind) => () => ISLE.filter((q) => q.kind === kind).map((q) => ({ x: q.x, y: q.y, z: q.z, a: q.a, sx: q.k * q.w * (kind === 4 ? 1 : .62 + .38 / Math.max(.45, q.k)), sz: q.k * (kind === 4 ? 1 : .62 + .38 / Math.max(.45, q.k)), sy: q.k, tx: kind === 4 ? q.t[0] - .5 : 0, t: q.t }));
const stand = (kind) => ({ r }) => (kind === 4 ? KNUCKLE.map(([x, z, k]) => ({ x, z, y: .1, sx: k * .95, sy: k * .9, sz: k * .95, a: r() * TAU, t: [r(), r(), r(), 0] })) : STAND.filter((q) => q[4] === kind).map(([x, z, y, h]) => ({ x, z, y, sx: .62 + .38 * h / 7, sz: .62 + .38 * h / 7, sy: h / 7, a: r() * TAU, t: [r(), r(), r(), 0] })));

const pink = (r, g, b) => r > g * 1.5 && b > g * 1.15, notGreen = (x, y, z, r, g, b) => !(g > r * 1.02 && g > b * 1.15) && !pink(r, g, b), leafTint = (c) => [c[0] * .72, c[1] * .74, c[2] * .6];
/** The plants of a hanging bank: its fronds gathered round their roots. */
const roots = ({ r, geo }) => { const L = []; for (const q of piecesOf(geo)) { if (!green(q)) continue; const o = L.find((e) => Math.hypot(e.x / e.n - q.c[0], (e.y / e.n - q.c[1]) * 1.4, e.z / e.n - q.c[2]) < .85); if (o) { o.x += q.c[0]; o.y += q.c[1]; o.z += q.c[2]; o.n++; } else L.push({ x: q.c[0], y: q.c[1], z: q.c[2], n: 1 }); } return L.filter((e) => e.n > 2).map((e) => { const k = 1.0 + .4 * r(); return { x: e.x / e.n, y: e.y / e.n - .05, z: e.z / e.n - .1, a: r() * TAU, sx: k, sy: k, sz: k, tx: .45, t: [r(), r(), r(), 0] }; }); };
export const RECIPES = {
  // old kit model → what stands there now
  of: { al_rebe: ['lavaux'], al_rebef: ['lavauxhill'], za_wingerd: ['cape'], za_wingerdf: ['capehill'], nz_vineyard: ['otago'], nz_vinesg: ['lakes'], it_vigna: ['tuscan'], gr_ampelia: ['attica'], gr_ampeli: ['thira'], nz_hedge: ['laurel'], nz_lupins: ['lupins'], is_lupina: ['lupinsblue'], ak_lupins: ['lupinssea'], nz_tussock: ['tussock'], nz_tuft: ['tuft'], nz_tuftg: ['tuftg'], an_isla: ['isla'], an_cardones: ['cardones'], za_tuinmuur: ['garden'], za_tuinmuurb: ['garden'], za_tuinmuurc: ['garden'], nz_briar: ['briar'], nz_briarg: ['briar'], gr_sparta: ['broom'], gr_lithoi: ['broom', 'stones'], pt_piedras: ['stones'], an_piedras: ['stones'], an_helechos: ['fern'], an_bejucos: ['fern'], za_palmrock: ['palm'] },
  // what of the old model stays: (x, y, z, r, g, b: linear) of a face's middle
  keep: { nz_hedge: (x, y, z, r, g, b) => x > .26 && !(g > r * 1.05 && x < .35), za_tuinmuur: notGreen, za_tuinmuurb: notGreen, za_tuinmuurc: notGreen, za_palmrock: (x, y) => y < 11.0 && Math.abs(x) < .8, gr_sparta: (x, y, z, r, g, b) => b > r * .55, gr_lithoi: () => false, an_isla: (x, y, z) => x > 5 && x < 16 && z < -30.2 && y > -.6 && y < 7.5 },
  garden: [BALLS('garden', (q) => (green(q) && q.s[1] > .3) || pink(...q.col), 1.0, (c) => (pink(...c) ? c.map((v) => v * .7) : leafTint(c)))], briar: [BALLS('briar', (q) => q.s[1] > .3 && q.s[0] > .5, .95, (c) => [c[0] * .62, c[1] * .7, c[2] * .5])], broom: [BALLS('broom', (q) => q.s[1] > .25 && q.s[0] > .3 && q.col[2] < q.col[1] * .55, 1.0, (c) => [c[0] * .7, c[1] * .72, c[2] * .6])], stones: [BOULDERS('stones', (q) => q.s[0] > .25 && !green(q) && q.col[2] > q.col[1] * .55)],
  fern: [{ key: 'fern', title: 'bank ferns', shader: 'frond-fern', sway: .04, r: .8, dist: [13, 45], reach: 600, lods: () => [0, 1, 2].map(frond), surface: FROND('#2c5a1e', '#67923a', '#8a7440'), kids: roots }], palm: [{ key: 'palm', title: 'palm heads', shader: 'frond-palm', sway: .12, r: 3, dist: [32, 110], reach: 3000, lods: () => [0, 1, 2].map(palmHead), surface: FROND('#3c5a26', '#7f9a4a', '#a08a56'), kids: ({ r }) => [{ x: 0, y: 11, z: 0, a: r() * TAU, t: [r(), r(), r(), 0] }] }],
  lavaux: [VINE('lavaux', GREEN, range(1.5, 2.1, 5), -12, 12, { pal: 'green' }), TERRACE('lavaux', 24, 1.5)], lavauxhill: [VINE('lavauxhill', GREEN, range(1.5, 2.15, 5), -25, 25, { pal: 'green' }), TERRACE('lavauxhill', 50, 1.35)],
  cape: [VINE('cape', CAPE, range(0, 2.3, 6), -12.5, 12.5, { pal: 'cape' })], capehill: [VINE('capehill', CAPE, range(0, 2.4, 9), -25, 25, { pal: 'cape' })],
  otago: [VINE('otago', OTAGO, [-2.7, 0, 2.7], -13, 13, { pal: 'otago', row: { y1: 1.72 } })], lakes: [VINE('lakes', LAKES, [-2.7, 0, 2.7], -13, 13, { pal: 'lakes' })], tuscan: [VINE('tuscan', TUSCAN, range(-4.8, 2.4, 5), -6, 6, { pal: 'tuscan', along: 'z' })],
  fascia: [VINE('fascia', TUSCAN, [1.5, 3.4], -6, 6, { pal: 'tuscan' }), TERRACE('fascia', 12, 1.4)], homevine: [VINE('homevine', TUSCAN, [0], -4.9, 4.9, { pal: 'tuscan' })], attica: [BUSH('attica', false, NOV, grid(11, 7, 1.95, 2.1))], thira: [BUSH('thira', true, PUMICE, grid(6, 3, 2.3, 2.4, .25, [.95, 1.3]))], alberello: [BUSH('alberello', false, TUSCAN, grid(7, 1, 1.43, 1, .08))],
  laurel: [HEDGE('laurel', ({ r }) => [0, 1, 2].map((i) => ({ x: -8 + 8.2 * (i + .5) / 3, z: 0, a: r() < .5 ? Math.PI : 0, sx: 8.2 / 9, sy: 1.25, sz: 1.2, t: [r(), r(), r(), 0] })), ['#2c4224', '#5a7440', '#6c8048', .1])], seto: [HEDGE('seto', ({ r }) => [{ x: 0, z: 0, a: r() < .5 ? Math.PI : 0, t: [r(), r(), r(), 0] }], ['#2f4a20', '#5f7f38', '#7c9044', .1])],
  lupins: [{ key: 'lupins', title: 'lupins', shader: 'lupins', drape: 'root', sway: .03, sink: .02, r: .4, dist: [11, 32, 110], reach: 1100, caps: [420, 1600, 9000], lods: () => [0, 1, 2, 3].map(lupin), surface: LUPINS, kids: drift }],
  lupinssea: [{ key: 'lupinssea', title: 'a sea of lupins', shader: 'lupinssea', drape: 'root', sway: .03, sink: .02, r: .4, dist: [6, 16, 48], shadows: 1, reach: 1300, caps: [110, 620, 7000], lods: () => [0, 1, 2, 3].map(lupin), surface: LUPINS, kids: drift }],      // [aoraki treatment] every colour, as nz_lupins, but fewer close up: for whole hillsides
  lupinsblue: [{ key: 'lupinsblue', title: 'blue lupins', shader: 'lupinsblue', drape: 'root', sway: .03, sink: .02, r: .4, dist: [6, 17, 62], shadows: 1, reach: 1100, caps: [130, 760, 6500], lods: () => [0, 1, 2, 3].map(lupin), surface: LUPINS_BLUE, kids: drift }],      // [jokulsarlon treatment] Iceland's: nearly all of them blue
  tussock: [TUFT('gold', '#8f7a45', '#d2bb80', tufts(9, 7, 2.6, .75, 1.25))], tuft: [TUFT('gold', '#8f7a45', '#d2bb80', tufts(3, 1.6, 1.6, .9, 1.35))], tuftg: [TUFT('green', '#6d7340', '#b0ab6c', tufts(3, 1.6, 1.6, .8, 1.2))],
  isla: [{ key: 'isla', title: 'cactus island', shader: 'coral', r: 80, dist: [70, 420], reach: 1e5, solid: true, shadows: 2, lods: () => [0, 1, 2].map(island), surface: CORAL, kids: () => [{ x: 0, z: 0, t: [0, 0, 0, 0] }] }, ...[0, 1, 2, 3].map((k) => CARDON(k, isle(k))), ROCKS(isle(4))], cardones: [...[0, 1, 2, 3].map((k) => CARDON(k, stand(k))), ROCKS(stand(4))],
};
/** The house yards' own (tools/blender/homes): hedge and vines. */
export const HOMES = { yd_seto: 'seto', fm_fascia: 'fascia', fm_vigna: 'homevine', fm_alberello: 'alberello' };
export const build = (name) => RECIPES[name].map((o) => ({ ...o, lods: o.lods() }));
