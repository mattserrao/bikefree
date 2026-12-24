// Boulders fallen from the walls (23 Dec 2026, Milford Road): fields of big, sharp-edged blocks and the rubble between them, along the valley floor under cliffs.
// A route's ENGINE_ROUTES entry: under: { more: ['talus'] }, ground: { talus: { m: [from, to] (metres above the sea where they begin and are all there), share (1: how much of the ground they take), moss (0–1), size (1) } }.
// Joined to the engine by one line in land-kinds.js (MORE). Drawn from the ground's own rock, so they belong to the cliff they came from.
import * as THREE from '../../vendor/three.js';
import { Build, rng, ss } from './plants.js';

const v3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
/** One block, about 1 m across, its foot at 0: a ball cut by flat planes, its edges a little worn. */
export function block(r, cut = 3) {
  const g = new THREE.IcosahedronGeometry(.62, cut), p = g.attributes.position, B = new Build(), K = 11, cuts = Array.from({ length: K }, (_, k) => { const a = k * 2.39996 + r() * .8, y = 1 - 2 * (k + .5) / K, q = Math.sqrt(1 - y * y); return [v3(Math.cos(a) * q, y + (r() - .5) * .3, Math.sin(a) * q).normalize(), .33 + r() * .17]; }), sc = v3(1 + r() * .45, .78 + r() * .35, .82 + r() * .3), map = new Map(), P = [], N = [], ix = [];
  for (let i = 0; i < p.count; i++) { const v = v3(p.getX(i), p.getY(i), p.getZ(i)); for (const [n, d] of cuts) { const o = v.dot(n) - d; if (o > 0) v.addScaledVector(n, -o * .94); } v.multiply(sc); v.y += .30; const k = `${v.x.toFixed(4)},${v.y.toFixed(4)},${v.z.toFixed(4)}`; if (!map.has(k)) { map.set(k, P.length); P.push(v); N.push(v3()); } ix.push(map.get(k)); }
  for (let i = 0; i < ix.length; i += 3) { const [a, b, c] = [ix[i], ix[i + 1], ix[i + 2]], n = v3().crossVectors(v3().subVectors(P[b], P[a]), v3().subVectors(P[c], P[a])); N[a].add(n); N[b].add(n); N[c].add(n); }
  P.forEach((v, i) => B.v(v, N[i].normalize(), Math.max(0, Math.min(1, v.y + .1)), 0, r())); for (let i = 0; i < ix.length; i += 3) if (ix[i] !== ix[i + 1] && ix[i + 1] !== ix[i + 2] && ix[i] !== ix[i + 2]) B.tri(ix[i], ix[i + 1], ix[i + 2]); return B;
}
/** How much of a field of blocks lies at a place: h its height, n two slow noises 0–1        pure */
export const talusAt = (T, h, n0, n1) => (T ? ss(T.m[0], T.m[1], h + (n0 - .5) * 60) * ss(.62 - .34 * (T.share ?? 1), .76 - .34 * (T.share ?? 1), n0 * .55 + n1 * .45) : 0);
/** [how many, across how wide a square, smallest and largest (m), how near the road] */
const SORTS = [[2400, 84, .28, .85, 4.9], [1500, 230, .9, 3.0, 7.6], [340, 420, 2.6, 7.2, 13]];
export const TALUS = (x, r) => SORTS.map(([n, span, s0, s1, near], i) => { const T = x.place.talus, big = T?.size ?? 1; return { name: `talus${i}`, title: ['Engine talus rubble', 'Engine talus', 'Engine talus giants'][i], shadow: i > 0, stone: true, build: block(rng(61 + i), i ? 4 : 1), far: i ? { build: block(rng(61 + i), 2), from: i > 1 ? 90 : 38 } : null, count: T ? n : 0, span, seed: 61 + i, wind: 0, road: near, uniforms: x.uni, pars: x.sp,
  where: (c) => { x.read(c); x.noise211(c); c.s = (s0 + (s1 - s0) * c.r ** 2.2) * big; const room = near + (i ? c.s * .55 : 0); return (c.h < (x.place.seaM ?? -1e9) || c.hard ? 0 : 1) * (1 - c.built) * ss(room, room + (i ? 1.2 : .8), c.road) * ss(1.5, 1.05, c.sl) * talusAt(T, c.h, c.nb[1] * .5 + x.nm[1] * .5, c.nz[0] * .6 + c.nz[2] * .4) * (i ? .9 : 1); },
  surface: `{ Surf q = stone(vW * 1.6, nW, distance(vW, uCam)); alb = q.a * (.82 + .42 * vI.y); vec4 ln = texture2D(uNoise, vW.xz / 2.1 + vW.y / 1.7); alb = mix(alb, alb * vec3(1.18, 1.2, 1.12), smoothstep(.58, .74, ln.r) * .5); alb = mix(alb, cTurf * vec3(.95, 1., .7) * (.6 + .8 * ln.b), smoothstep(.52, .86, nW.y + (ln.g - .5) * .5) * ${(T?.moss ?? .5).toFixed(2)}); nW = q.n; rough = q.r; bfRock = .8; ao = q.o * (.34 + .66 * smoothstep(.0, .42, vT.x)); }` }; });
