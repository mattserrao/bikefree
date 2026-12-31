// Loose cotton over the rider: a sweatshirt that hangs from the shoulders to a ribbed hem over the seat, wide sleeves and trousers gathered at wrist and ankle. No muscle shows through.
// [baggy sweats, 31 Dec 2026] The same corners as the body's, each moved out onto a smooth tube round its limb, so poses and levels go on as before. Only for kits with `long` (js/kit/catalog.js).
import * as THREE from '../../vendor/three.js';
const S = (a, b, t) => { const q = Math.max(0, Math.min(1, (t - a) / (b - a))); return q * q * (3 - 2 * q); }, mix = (a, b, t) => a + (b - a) * t, bell = (t, m, w) => Math.exp(-(((t - m) / w) ** 2));
const table = (T) => (t) => { let i = 0; while (i < T.length - 2 && t > T[i + 1][0]) i++; return mix(T[i][1], T[i + 1][1], S(T[i][0], T[i + 1][0], t)); };
const AY = .54, AZ = .842, HY = 1.03, HZ = -.165, SH = [.188, 1.2895, .2585], EL = [.2888, 1.0325, .3472], WR = [.206, .968, .596];
// how far the cloth stands off, by the way up the back (u, metres from the hips): to the side, behind, in front
const WIDE = table([[0, .185], [.14, .186], [.36, .198], [.5, .20]]), BACK = table([[0, .142], [.16, .148], [.36, .140], [.5, .11]]), FRONT = table([[0, .108], [.05, .114], [.2, .108], [.4, .092], [.5, .09]]);
/** The sweatshirt's hem: over the seat behind, at the hips beside and in front. Above 0: shirt, below: trousers. u: up the back, d: out of the back */
const hemAt = (u, d) => u + d * (d > 0 ? 1.55 : .25);
const near = (p, a, b) => { const d = b.map((v, i) => v - a[i]), t = Math.max(0, Math.min(1, d.reduce((s, v, i) => s + v * (p[i] - a[i]), 0) / d.reduce((s, v) => s + v * v, 0))), o = a.map((v, i) => p[i] - v - d[i] * t); return { t, o, r: Math.hypot(...o) || 1e-6, c: a.map((v, i) => v + d[i] * t) }; };
const tube = (n, R) => n.c.map((v, i) => v + n.o[i] / n.r * R);
// In the crook of a knee or elbow two wide tubes would push through each other and leave a ledge once the limb straightens: there the cloth narrows towards the joint, no wider than the angle between the two leaves room for. J: the joint, a, b: the limb's far ends
const crook = (J, a, b, n, R) => { const A = a.map((v, i) => v - J[i]), B = b.map((v, i) => v - J[i]), la = Math.hypot(...A), lb = Math.hypot(...B), H = A.map((v, i) => v / la + B[i] / lb), lh = Math.hypot(...H) || 1, cos = A.reduce((s, v, i) => s + v * B[i], 0) / la / lb, tan = Math.sqrt((1 - cos) / (1 + cos + 1e-6)), away = Math.hypot(...n.c.map((v, i) => v - J[i])), inside = S(-.25, .45, n.o.reduce((s, v, i) => s + v * H[i], 0) / n.r / lh), room = Math.max(n.r, Math.min(R, away * tan * .92)); return mix(R, room, inside); };
/** The cloth's place over one corner of the resting model. joints: the leg's hip, knee, ankle.        pure */
export function loosePoint(p, trunk, leg, wear = { arms: 1, legs: 1 }) {
  const [x, y, z] = p, s = x < 0 ? -1 : 1;
  if (!trunk) {
    const a = near(p, leg[0], leg[1]), b = near(p, leg[1], leg[2]), th = a.r < b.r, n = th ? a : b, w = Math.atan2(n.o[2], n.o[0]);
    let R = th ? mix(.084, .088, a.t) + .006 * bell(a.t, .45, .25) : table([[0, .088], [.55, .076], [.80, .078], [.90, .064], [.94, .044], [1, .040]])(b.t);
    const behind = .5 + .5 * Math.sin(-w);      // (cloth bunches in the crook of the knee)
    R += th ? (.003 + .006 * behind) * Math.sin(a.t * 30 + w * 1.4) * S(.60, .92, a.t) : (.003 + .006 * behind) * Math.sin(b.t * 34 + w * 1.4 + 2) * (1 - S(.08, .40, b.t)) + .0045 * Math.sin(b.t * 62 + w) * bell(b.t, .80, .09);
    const k = 1 - S(.95, 1, th ? 0 : b.t), q = tube(n, crook(leg[1], leg[0], leg[2], n, Math.max(R, n.r * .6))); if (q[0] * s < .010) q[0] = .010 * s; return p.map((v, i) => mix(v, q[i], k));
  }
  const m = [Math.abs(x), y, z], a = near(m, SH, EL), b = near(m, EL, WR), th = a.r < b.r, n = th ? a : b, w = Math.atan2(n.o[1], n.o[0]);
  const arm = wear.arms && n.r < (th ? .092 : .070) && m[0] > .15 ? (th ? S(.10, .42, a.t) : 1) : 0;
  let u = (y - HY) * AY + (z - HZ) * AZ, d = (y - HY) * AZ - (z - HZ) * AY, q = m;
  if (arm < 1) {
    const up = 1 - S(.40, .52, u), on = wear.arms ? S(-.006, .010, hemAt(u, d)) : 0, band = 1 - .035 * bell(hemAt(u, d), .012, .016), A = mix(.150, WIDE(u) * band, on), B = d > 0 ? mix(.120, BACK(u) * band, on) : mix(.080, FRONT(u) * band, on), L = mix(.166, .186, on), n3 = mix(2.3, 2.6, on);
    if (u < 0) { const r = Math.hypot(m[0], d, u) || 1e-6, k = 1 / ((m[0] / r / A) ** n3 + (Math.abs(d) / r / B) ** n3 + (-u / r / L) ** n3) ** (1 / n3) / r; q = [m[0] * k, HY + u * k * AY + d * k * AZ, HZ + u * k * AZ - d * k * AY]; }      // (a round seat, no cut end)
    else { const r = Math.hypot(m[0], d) || 1e-6, c = m[0] / r, e = Math.abs(d) / r, R = 1 / ((c / A) ** n3 + (e / B) ** n3) ** (1 / n3), h = m[0] / .17;
      const fold = (.0030 * Math.sin(u * 34 + 3.2 * h * h) * (.35 + .65 * h) + .0016 * Math.sin(u * 71 - 4 * h + 1)) * S(.05, .12, u) * (1 - S(.28, .42, u)), k = R + fold, X = mix(m[0], c * k, up), D = mix(d, Math.sign(d) * e * k, up); q = [X, HY + u * AY + D * AZ, HZ + u * AZ - D * AY]; }
  }
  { const h = hemAt(u, d), k = wear.arms ? (wear.legs ? 1 : S(-.02, .004, h)) : 1 - S(.05, .13, u); if (k < 1) q = q.map((v, i) => mix(m[i], v, k)); }      // (a sweatshirt over shorts, or sweatpants under a jersey: the rest stays the body's own)
  if (arm > 0) { const R = (th ? mix(.080, .068, a.t) : table([[0, .068], [.6, .060], [.82, .060], [.90, .046], [.94, .034], [1, .031]])(b.t)) + .004 * Math.sin((th ? a.t - 1 : b.t) * 24 + w * 2) * (th ? S(.6, .95, a.t) : 1 - S(.1, .4, b.t)) + (th ? 0 : .003 * Math.sin(b.t * 60 + w) * bell(b.t, .8, .1)), k = th ? 1 : 1 - S(.96, 1, b.t), T = tube(n, crook(EL, SH, WR, n, R)).map((v, i) => mix(m[i], v, k)); q = q.map((v, i) => mix(v, T[i], arm)); }
  return [q[0] * s, q[1], q[2]];
}
/** The body's geometry with loose clothes on (the same corners and index; its own places and normals). wear: { arms, legs } */
export function looseGeometry(geo, full, ids, joints, wear) {
  const P = geo.attributes.position.array, part = geo.attributes.aPart.array, O = new Float32Array(P), N = new Float32Array(P.length), base = geo.attributes.normal, moved = new Uint8Array(part.length), I = full.index.array, key = new Map(), id = new Int32Array(part.length);
  for (let i = 0; i < part.length; i++) { const k = part[i] % 64, trunk = k === ids.trunk, side = k === ids.legR ? 'R' : 'L'; id[i] = i; if (trunk ? !(wear.arms || wear.legs) : !(wear.legs && (k === ids.legR || k === ids.legL))) continue; moved[i] = 1;
    const at = [P[i * 3], P[i * 3 + 1], P[i * 3 + 2]], q = loosePoint(at, trunk, trunk ? null : ['HIP', 'KNEE', 'ANKLE'].map((j) => joints[j + side]), wear); for (let a = 0; a < 3; a++) O[i * 3 + a] = q[a];
    const h = `${k}|${at.map((v) => Math.round(v * 5000))}`; key.has(h) ? id[i] = key.get(h) : key.set(h, i); }
  for (let t = 0; t < I.length; t += 3) { const [a, b, c] = [I[t], I[t + 1], I[t + 2]]; if (!moved[a]) continue; const e = [0, 1, 2].map((k) => O[b * 3 + k] - O[a * 3 + k]), f = [0, 1, 2].map((k) => O[c * 3 + k] - O[a * 3 + k]), n = [e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]]; for (const v of [a, b, c]) for (let k = 0; k < 3; k++) N[id[v] * 3 + k] += n[k]; }
  // (cloth is even: each corner's direction is evened out with its neighbours', or the crowded corners of the seat beneath show as blotches)
  for (let r = 0; r < 7; r++) { const M = new Float32Array(N.length); for (let i = 0; i < part.length; i++) if (moved[i] && id[i] === i) { const l = Math.hypot(N[i * 3], N[i * 3 + 1], N[i * 3 + 2]) || 1; for (let k = 0; k < 3; k++) M[i * 3 + k] = N[i * 3 + k] / l; }
    N.fill(0); for (let t = 0; t < I.length; t += 3) { const a = I[t]; if (!moved[a]) continue; const v = [id[a], id[I[t + 1]], id[I[t + 2]]]; for (let k = 0; k < 3; k++) { const s = M[v[0] * 3 + k] + M[v[1] * 3 + k] + M[v[2] * 3 + k]; for (const q of v) N[q * 3 + k] += s; } } }
  for (let i = 0; i < part.length; i++) { const j = id[i] * 3, l = Math.hypot(N[j], N[j + 1], N[j + 2]); if (moved[i] && l > 1e-12) { if (i !== id[i]) for (let k = 0; k < 3; k++) N[i * 3 + k] = N[j + k]; } else { N[i * 3] = base.getX(i); N[i * 3 + 1] = base.getY(i); N[i * 3 + 2] = base.getZ(i); } }
  for (let i = 0; i < part.length; i++) { const l = Math.hypot(N[i * 3], N[i * 3 + 1], N[i * 3 + 2]) || 1; for (let k = 0; k < 3; k++) N[i * 3 + k] /= l; }
  return { position: new THREE.BufferAttribute(O, 3), normal: new THREE.BufferAttribute(N, 3) };
}
/** Cotton: one soft grey, ribs at the hem over the seat. bfClothAt: what lies over a spot of the body (1 sweatshirt, 2 sweatpants, 0 neither), bfBlack: the atlas's own shorts there */
export const LOOSE_GLSL = /* glsl */`float bfHem() { float u = (vRest.y - 1.03) * .54 + (vRest.z + .165) * .842, d = (vRest.y - 1.03) * .842 - (vRest.z + .165) * .54; return u + d * (d > 0. ? 1.55 : .25); }
float bfClothAt() { if (uSv.w > .5 && bfHem() > .002) return 1.; return uLg.w > .5 && (uSv.w > .5 || bfBlack > .5) ? 2. : 0.; }
vec3 bfCotton(float p) {
  vec3 c = bfLoose < 1.5 ? uSv.rgb : uLg.rgb * .56; float soft = .92 + .025 * sin(vRest.y * 41. + 4. * sin(vRest.x * 19.)) + .02 * sin(vRest.z * 37. - 23. * vRest.y);
  if (p == 4. && uSv.w > .5) { float h = bfHem(), hem = step(.002, h) * (1. - smoothstep(.034, .042, h)); soft -= hem * (.05 + .06 * sin(vRest.x * 620.) * (1. - smoothstep(.0015, .004, bfHemW))); soft -= .25 * (1. - smoothstep(.0, .006, abs(h - .002))); }
  return c * soft; }`;
