// What colours a moor above the sea: gorse in full blossom, whole banks of it, and ling heather in purple mats between the tussocks. [snaefell treatment, 26 Dec 2026]
// under: { more: ['whin', 'ling'] } in routes.js; its ground's "moor": { whin: [from, to (m above the sea), how much of the open slope it holds 0–1], ling: [from, to, how much], keepM: how near to the road's middle they come (5.6) }
import * as THREE from '../../vendor/three.js';
import { Build, leaf, rng, ss } from './plants.js';

const v3 = (x, y, z) => new THREE.Vector3(x, y, z), UP = v3(0, 1, 0);
/** A gorse bush: a lumpy dome of dark spines, tufts of blossom standing out all over its top. Blossom is marked over 1.5 in the first number. */
function whin(r, tufts, petals) {
  const B = new Build(), lobes = [0, 1, 2, 3].map((k) => [Math.cos(k * 1.9 + .4) * (k ? .52 : 0), Math.sin(k * 1.9 + .4) * (k ? .46 : 0), k ? .52 + .14 * r() : .66]);
  for (let i = 0; i < tufts; i++) { const [lx, lz, R] = lobes[i % 4], u = (i + .5) / tufts, a = i * 2.39996, y = 1 - u * 1.02, q = Math.sqrt(Math.max(0, 1 - y * y)), n = v3(Math.cos(a) * q, Math.max(-.02, y), Math.sin(a) * q), p = v3(lx + n.x * R, Math.max(.02, n.y * R * 1.18), lz + n.z * R), s = v3(-n.z, .1, n.x).normalize(), c = r();
    leaf(B, p.clone().addScaledVector(n, -.16), n.clone().addScaledVector(UP, .35).normalize(), s, tufts > 80 ? .30 : .40, tufts > 80 ? .085 : .15, .25 + .7 * p.y, c, n);
    if (r() < .46 + .56 * Math.max(0, n.y + .25)) for (let k = 0; k < petals; k++) { const b = k * 2.4 + a, t = s.clone().multiplyScalar(Math.cos(b)).addScaledVector(v3(0, 1, 0).cross(s).normalize(), Math.sin(b)), d = n.clone().addScaledVector(t, .85).normalize(); leaf(B, p.clone().addScaledVector(n, .06), d, v3(-d.z, .2, d.x).normalize(), petals === 5 ? .115 : .175, petals === 5 ? .046 : .092, 1.7, r(), n); } }
  return B; }
/** A mat of ling: short upright sprays, their upper half in flower. */
function ling(r, n, w) { const B = new Build(); for (let i = 0; i < n; i++) { const a = i * 2.39996, d = Math.sqrt((i + .5) / n) * .5, p = v3(Math.cos(a) * d, 0, Math.sin(a) * d), q = v3(Math.cos(a) * (.25 + d * .8), 1, Math.sin(a) * (.25 + d * .8)).normalize(), s = v3(-q.z, 0, q.x).normalize(), H = (.30 + .14 * r()) * (1.12 - d * .7), c = r(); leaf(B, p, q, s, H * .62, w, .35, c, UP); leaf(B, p.clone().addScaledVector(q, H * .42), q, s, H * .66, w * 1.12, 1.7, c, UP); } return B; }

const WHIN = 'if (vT.x > 1.5) { alb = mix(vec3(.80, .50, .012), vec3(.95, .69, .035), vT.z); thru = alb * .30; ao = .92; nW = normalize(mix(nW, vec3(0., 1., 0.), .25)); } else { alb = mix(vec3(.020, .040, .014), vec3(.060, .098, .030), clamp(vT.x * .8 + vT.z * .3, 0., 1.)); thru = alb * .25; ao = .25 + .75 * smoothstep(.1, .9, vT.x); } rough = .72; bfGloss = .16;';
const LING = 'if (vT.x > 1.5) { alb = mix(vec3(.120, .036, .082), vec3(.262, .120, .205), vT.z * .7 + vI.y * .3); thru = alb * .30; } else { alb = vec3(.050, .055, .022); thru = alb * .4; } nW = normalize(mix(nW, vec3(0., 1., 0.), .5)); rough = .85; bfGloss = .10; ao = .45 + .55 * min(1., vT.x);';
const M = (x) => ({ whin: [70, 320, .5], ling: [280, 450, .5], keepM: 5.6, ...x.place.moor });
const band = (h, [a, b]) => ss(a - 25, a + 25, h) * ss(b + 35, b - 35, h), open = (c) => (c.hard ? 0 : 1) * (1 - (c.crop || 0)) * (1 - (c.wood || 0)) * ss(1.5, 1.1, c.sl);
/** whole banks of it with ragged edges, nothing between */
const bank = (q, x) => (c) => ss(1 - q[2] - .07, 1 - q[2] + .05, c.nb[1] * .46 + x.nm[1] * .30 + c.nz[1] * .24 + (.5 - q[2]) * .1) * band(c.h, q);
export const MORE_MOOR = {
  whin(x) { const m = M(x), on = bank(m.whin, x), grow = (k) => (c) => { x.read(c); c.s = k * (.70 + .85 * c.r ** 1.6) * (.62 + .38 * ss(m.keepM, m.keepM + 7, c.road)); return on(c) * open(c) * ss(m.keepM + c.s * .45, m.keepM + c.s * .45 + .8, c.road); };
    return [{ name: 'whin1', title: 'Engine gorse near', build: whin(rng(171), 150, 5), far: { build: whin(rng(171), 52, 2), from: 20 }, count: 1500, span: 96, seed: 171, wind: .012, road: 5.4, where: grow(1.0), surface: WHIN },
      { name: 'whin2', title: 'Engine gorse', build: whin(rng(172), 40, 2.5), count: 5200, span: 380, seed: 172, wind: .01, road: 6, where: grow(1.25), surface: WHIN }]; },
  ling(x) { const m = M(x), on = bank(m.ling, x), grow = (k) => (c) => { x.read(c); c.s = k * (.75 + .6 * c.r); return on(c) * open(c) * ss(m.keepM - .8, m.keepM + .6, c.road); };
    return [{ name: 'ling1', title: 'Engine ling near', build: ling(rng(173), 64, .017), far: { build: ling(rng(173), 26, .032), from: 12 }, count: 7000, span: 84, seed: 173, wind: .05, road: 4.8, where: grow(1.0), surface: LING },
      { name: 'ling2', title: 'Engine ling', build: ling(rng(174), 20, .036), count: 15000, span: 280, seed: 174, wind: .03, road: 6, where: grow(1.2), surface: LING }]; },
};
