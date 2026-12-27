// Clipped tea, solid right up to the road: every bush is closed all round, its ends rounded, its foot well down in the ground, and short enough to follow a bank. (land-kinds.js' own "tea" lays long shells that are open at their ends: right on level gardens a way off.)
// A route asks with under: { more: ['cliptea'] } in place of 'tea', beside ground: { kind: { tea: 1, teaC, teaC2 } } (the rows between are the ground's own). Off unless named. [nuwaraeliya treatment, 26 Dec 2026]
import * as THREE from '../../vendor/three.js';
import { Build, leaf, ss } from './plants.js';
import { teaRow, TEA_PARS } from './land-kinds.js';

const v3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), UP = v3(0, 1, 0), clamp = (x) => Math.max(0, Math.min(1, x));
export const HEDGE = { longM: 2.5, wideM: 1.12, highM: .80, footM: -1.3 };
/** The bush's skin: u −1…1 along the row, a 0…π over its back → [x, y, z], y 0 at the ground        pure */
export function skin(u, a, H = HEDGE) {
  const e = Math.abs(u), end = Math.max(0, 1 - e ** 5) ** .5, c = Math.cos(a), s = Math.max(0, Math.sin(a)), lump = 1 + .040 * Math.sin(u * 8.5 + a * 1.4) + .025 * Math.sin(u * 15 + 1);
  return [u * H.longM / 2, H.highM * s ** .34 * (.30 + .70 * end) * lump, H.wideM / 2 * Math.sign(c) * Math.abs(c) ** .50 * (.12 + .88 * end) * lump];
}
/** nx pieces along, nm over the back; every edge runs down to footM, so that no side of it is open. */
function hedge(r, nx, nm, leaves) {
  const B = new Build(), H = HEDGE, P = (u, a) => v3(...skin(u, a)), N = (u, a) => v3(Math.sign(u) * Math.max(0, Math.abs(u) - .72) * 3.4, .25 + 1.15 * Math.max(0, Math.sin(a)) ** .8, Math.cos(a) ** 3 * 1.1).normalize(), U = Array.from({ length: nx + 1 }, (_, i) => { const t = -1 + 2 * i / nx; return Math.sign(t) * Math.abs(t) ** .72; });
  let q = null; U.forEach((u) => { const nq = []; for (let j = -1; j <= nm + 1; j++) { const a = Math.PI * Math.max(0, Math.min(nm, j)) / nm, p = P(u, a); if (j < 0 || j > nm) p.y = H.footM; nq.push(B.v(p, N(u, a), clamp(p.y / H.highM), 0, .5)); } if (q) for (let j = 0; j < nm + 2; j++) { B.tri(q[j], nq[j], nq[j + 1]); B.tri(q[j], nq[j + 1], q[j + 1]); } q = nq; });
  for (const s of [-1, 1]) { const n = v3(s, .25, 0).normalize(), top = [], low = []; for (let j = 0; j <= nm; j++) { const p = P(s, Math.PI * j / nm); top.push(B.v(p, n, clamp(p.y / H.highM), 0, .5)); low.push(B.v(v3(p.x, H.footM, p.z), n, 0, 0, .5)); } for (let j = 0; j < nm; j++) { B.tri(top[j], low[j], low[j + 1]); B.tri(top[j], low[j + 1], top[j + 1]); } }      // (its two ends, closed)
  for (let k = 0; k < leaves; k++) { const u = r() * 2 - 1, a = .12 + r() * 2.90, p = P(u, a), n = N(u, a), d = n.clone().addScaledVector(v3(r() - .5, r() * .5, r() - .5), 1.5).normalize(), s = v3().crossVectors(d, UP).normalize(); leaf(B, p.addScaledVector(n, -.02), d, s, .070 + .035 * r(), .018 + .008 * r(), clamp(p.y / H.highM + .12), r(), n.clone().lerp(d, .25).normalize()); }
  return B;
}
export const MORE_TEA = {
  cliptea: (x, r) => [{ name: 'cliptea', title: 'Engine tea hedges', build: hedge(r, 8, 7, 360), far: { build: hedge(r, 4, 4, 0), from: 20 }, grid: 1.3, span: 200, count: 1, seed: 38, wind: .012, road: 6.5, uniforms: x.uni, pars: `${x.pars}${TEA_PARS}`,
    where: (c) => { x.read(c); if (!(c.tea > .2) || c.hard) return 0; const x0 = c.x, z0 = c.z, w = teaRow(c, x.land) || 1.1; if (c.road < 9.5) { c.x = x0; c.z = z0; c.h = x.land.linAt(x0, z0); } c.s = Math.max(.84, Math.min(1.16, w / 1.3)) * (.96 + .08 * c.r) * (c.road < 7.7 ? .78 : 1); return (c.tea > .5 ? 1 : c.tea * 1.6) * (1 - c.built) * ss(6.6, 6.8, c.road) * ss(2.2, 1.8, c.sl) * ss(1, .85, c.wet); },
    surface: '{ vec3 c = teaC(vW.xz); float a = texture2D(uNoise, vW.xz / 1.3 + vW.y * .8).r, b = texture2D(uNoise, vW.xz / .43 + vW.y).g, t = clamp(vT.x * .70 + (a - .5) * .7 + (b - .5) * .6 + (vT.z - .5) * .7, 0., 1.); alb = mix(c * .42, c * vec3(1.08, 1.06, .74), t); nW = normalize(nW + (vec3(a, b, texture2D(uNoise, vW.xz / .5).b) - .5) * .55); rough = .82; ao = mix(.20, 1., smoothstep(.02, .85, vT.x)); thru = alb * vec3(1.1, 1.15, .35) * ao * .20; bfGloss = .10; }' }],
};
