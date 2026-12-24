// A mountain of broken white limestone, asked for in ENGINE_ROUTES (routes.js): ground: { pale: { floors: [[to height, '#colour'], …], islands } }, with ground.scree (its colour) and ground.screeM (from, to: the heights it
// begins between). Close by: chips, fists and slabs of it in one another; further off: long fall lines, paler tongues where it slid last, a few islands of thin turf low down. Steep cuts are the same
// stone, laid bare. Below it the floor of each wood is its own: floors gives the litter's colour up to a height (dry leaves, needles, copper beech leaves), and the road's edge is that litter in place of grey gravel.
// A route that does not ask has the ground's and the road's shaders as before, to the letter. [ventoux treatment, 23 Dec 2026]
import * as THREE from '../../vendor/three.js';
import { Build, tuft, ss } from './plants.js';
const MAX = 5;
export const paleUniforms = (p) => { if (!p.pale) return {}; const f = (p.pale.floors || []).slice(0, MAX), last = f.at(-1) || [9000, p.soil]; while (f.length < MAX) f.push([9000, last[1]]); return { uFloorM: { value: f.map((q) => q[0]) }, uFloorC: { value: f.map((q) => new THREE.Color(q[1])) }, uPale: { value: p.pale.islands ?? .5 } }; };
const PARS = /* glsl */`uniform float uFloorM[${MAX}]; uniform vec3 uFloorC[${MAX}]; uniform float uPale;
  float paleK(float h, vec4 nm, vec4 nz){ return smoothstep(uScree.x, uScree.y, h + (nm.g - .5) * 160. + (nz.g - .5) * 40.); }
  Surf floorS(vec2 p, float h, vec4 nm, vec4 nz){ float y = h + (nm.r - .5) * 46. + (nz.b - .5) * 22.; vec3 c = uFloorC[0]; for (int i = 1; i < ${MAX}; i++) c = mix(c, uFloorC[i], smoothstep(-14., 14., y - uFloorM[i - 1])); Surf q = tint(flatS(p, 1.15, 7.), 7., c * (.74 + .52 * nz.r) * (.84 + .32 * texture2D(uNoise, p / 4.7).g), .22); q.n.xy *= 1.2; return q; }
  // broken stone: chips, fists and slabs of it, one size after another giving way as the eye goes off
  Surf rubbleS(vec2 p, vec3 c, float far){ Surf a = tint(flatS(p, .62, 3.), 3., c, .12), b = tint(flatS(p + 5.1, 2.3, 3.), 3., c, .12), d = tint(flatS(p + 11., 9.5, 3.), 3., c, .12); a = mixS(a, b, .38 + .5 * smoothstep(5., 22., far)); a.n.xy += b.n.xy * .35; a = mixS(a, d, .16 + .5 * smoothstep(24., 90., far)); a.a *= mix(1., .52 + .86 * smoothstep(.15, .85, a.h), 1. - .6 * smoothstep(30., 140., far)); a.n.xy *= 1.45; a.r = .93; return a; }`;
/** After the ground's rock: s the surface, n its normal; scree, wood, built, far, sl, g, h, road, nz, nb, nm as there. */
const LATE = /* glsl */`
      { float wd = smoothstep(.22, .55, wood + (nz.r - .5) * .3) * (1. - scree) * (1. - rock) * (1. - built); if (wd > .01) { Surf q = floorS(p, h, nm, nz); float k = wd * (1. - smoothstep(90., 260., far)) * (1. - .45 * smoothstep(.50, .66, nz.g) * step(uCam.y, 9999.)); s = mixS(s, q, k); n = normalize(mix(n, bend(nW, q.n), k)); }
        float pk = scree * (1. - built); if (pk > .01) {
          float wx = smoothstep(.35, .65, g.x * g.x / max(dot(g, g), 1e-4)), hang = smoothstep(.10, .42, sl); vec2 u = vec2(p.x, p.y) + (nz.rb - .5) * 9.;
          float f1 = mix(texture2D(uNoise, vec2(u.x / 47., h / 420.)).g, texture2D(uNoise, vec2(u.y / 47., h / 420.)).g, wx), f2 = mix(texture2D(uNoise, vec2(u.x / 13., h / 150.)).r, texture2D(uNoise, vec2(u.y / 13., h / 150.)).r, wx), fall = smoothstep(.38, .58, f1 * .62 + f2 * .38);
          vec3 c = cScree * mix(vec3(.66, .665, .68), vec3(1.05, 1.04, 1.0), mix(.35 + .5 * nm.r, fall, hang)); c = mix(c, cScree * vec3(.88, .80, .66), .50 * smoothstep(.56, .70, nb.b * .55 + nm.a * .45));
          Surf q = rubbleS(p, c, far); q.n = normalize(q.n); float keep = pk * mix(1., .55, rock);
          // islands of thin turf, on the lower half of it and where it is not steep
          float isl = uPale * smoothstep(uScree.y + 230., uScree.y - 40., h + (nm.g - .5) * 90.) * smoothstep(.55, .66, nz.g * .5 + nm.b * .3 + texture2D(uNoise, p / 19.).r * .2) * smoothstep(.62, .35, sl) * smoothstep(5.2, 7.5, road); q.a = mix(q.a, mix(cDry, cTurf, .35) * (.8 + .5 * nz.r), isl * .85);
          vec3 cutC = mix(cScree * .86, cScree * vec3(.72, .70, .67), smoothstep(.35, .65, nz.a)); s.a = mix(s.a, cutC * (dot(s.a, vec3(.333)) / max(dot(mix(cRock, cRock2, .5), vec3(.333)), .01)) * .8, rock * pk * .6);
          s = mixS(s, q, keep); n = normalize(mix(n, bend(nW, q.n), keep)); km = max(km, pk); } }`;
/** On the road's own edge: g its verge, e how far out. The same sum as the ground's beside it, so that no line shows where the one ends. */
const VERGE = /* glsl */`
      { vec4 nG = texture2D(uNoise, p / 61.); float wg = texture2D(uCover, fieldUV(p + (nG.rg - .5) * 17. + (texture2D(uNoise, p / 13.).ba - .5) * 5.)).r, pk = paleK(vW.y, nm, nG), off = 1. - vL.w, wk = smoothstep(.22, .55, wg + (nG.r - .5) * .3) * (1. - pk) * (1. - .45 * smoothstep(.50, .66, nG.g));
        g = mixS(g, tf, (1. - pk) * off * smoothstep(3.25, 3.75, e + (nz.g - .5) * .8)); g = mixS(g, floorS(p, vW.y, nm, nG), wk * off * smoothstep(3.0, 3.45, e + (nz.g - .5) * .5));
        g = mixS(g, rubbleS(p, cScree * .95, far), pk * off); }`;
export const paleGround = (U) => (U.uPale ? { key: '-pale', pars: PARS, late: LATE, verge: VERGE } : { key: '', pars: '', late: '', verge: '' });

const v3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
/** A slab broken off along its bed: a flat top with five to seven corners, its sides leaning in, one end propped up. */
function slab(r, thick) {
  const B = new Build(), n = 5 + Math.floor(r() * 2.5), a0 = r() * 6.283, T = [], F = [], tilt = v3((r() - .5) * .5, 1, (r() - .5) * .5).normalize(), h = thick * (.8 + .5 * r());
  for (let i = 0; i < n; i++) { const a = a0 + (i + (r() - .5) * .55) / n * 6.283, d = .42 + .22 * r(), x = Math.cos(a) * d * 1.25, z = Math.sin(a) * d * .85; T.push(v3(x * .9, h - (x * tilt.x + z * tilt.z) / tilt.y, z * .9)); F.push(v3(x * 1.08, -.14, z * 1.08)); }
  const m = T.reduce((s, q) => s.add(q), v3()).multiplyScalar(1 / n), c = B.v(m, tilt, .95, 0, r()), top = T.map((q) => B.v(q, tilt, 1, 0, .5)); for (let i = 0; i < n; i++) B.tri(c, top[(i + 1) % n], top[i]);
  for (let i = 0; i < n; i++) { const p = T[i], q = T[(i + 1) % n], e = F[i], f = F[(i + 1) % n], N = v3().crossVectors(v3().subVectors(q, p), v3().subVectors(e, p)).normalize(); if (N.x * (p.x + q.x) + N.z * (p.z + q.z) < 0) N.negate(); const k = [[p, .8], [q, .8], [f, .05], [e, .05]].map(([w, o]) => B.v(w, N, o, 0, r())); B.tri(k[0], k[1], k[2]); B.tri(k[0], k[2], k[3]); }
  return B;
}
/** What lies and grows there, for ENGINE_ROUTES under: { more: ['slabs', 'dryverge'] }. */
export const MORE_PALE = {
  slabs: (x, r) => [[3000, 66, .16, .62, 3.75, .30], [1500, 230, .55, 2.1, 6.4, .42], [1500, 260, .5, 1.7, 6.4, .7]].map(([n, span, s0, s1, near, th], i) => ({ name: `slab${i}`, title: 'Engine slabs', shadow: i > 0, stone: true, build: slab(r, th), count: n, span, seed: 61 + i, wind: 0, road: near - .3, uniforms: { ...x.uni, cScree: { value: new THREE.Color(x.place.scree || x.place.soil) } }, pars: `${x.sp}`,
    where: (c) => { x.read(c); x.noise211(c); const M = x.place.screeM || [9000, 9100], pk = ss(M[0], M[1], c.h + (x.nm[1] - .5) * 160); c.s = (s0 + (s1 - s0) * c.r ** 3) * (i ? .6 + .4 * ss(7, 18, c.road) : 1); return pk * (1 - c.built) * (c.hard ? 0 : 1) * ss(near, near + 1.2, c.road) * ss(1.5, 1.1, c.sl) * (.10 + .90 * ss(.44, .60, c.nz[1] * .5 + c.nb[0] * .2 + x.nm[2] * .3)); },
    surface: `{ Surf q = flatS(vW.xz * 1.7 + vW.y, 1.9, 3.); alb = cScree * (.74 + .34 * vT.z) * (.86 + .28 * vI.y) * (.70 + .6 * q.h); alb = mix(alb, cScree * vec3(.80, .70, .56), smoothstep(.62, .85, vI.z) * .35); nW = normalize(nW + vec3(q.n.x, 0., q.n.y) * .45); rough = .92; ao = .30 + .70 * smoothstep(0., .7, vT.x); bfRock = .8; }` })),
  // straw-coloured grass right up to the asphalt, thin in the woods and gone in the stone
  dryverge: (x, r) => [{ name: 'dryv', title: 'Engine verge grass', build: tuft(13, 3, .36, .015, r), far: { build: tuft(9, 1, .36, .028, r), from: 16 }, count: 15000, span: 92, seed: 65, wind: .38, road: 3.4, uniforms: x.uni, pars: x.pars,
    where: (c) => { x.read(c); x.noise211(c); const M = x.place.screeM || [9000, 9100], pk = ss(M[0], M[1], c.h + (x.nm[1] - .5) * 160); c.s = (.62 + .75 * c.r) * (.55 + .45 * ss(3.5, 5, c.road)); return ss(3.45, 3.9, c.road) * ss(9.5, 6.5, c.road) * (1 - c.built) * (c.hard ? 0 : 1) * (1 - pk * .93) * (1 - .55 * ss(.35, .7, c.wood)) * (.30 + .70 * ss(.36, .54, c.nz[0] * .6 + c.nz[2] * .4)); },
    surface: `vec3 base = mix(cTurf, cDry * vec3(1.35, 1.2, .95), clamp(.45 + (vT.z - .5) * .7 + (vI.y - .5) * .5, 0., 1.)); alb = mix(base * .55, base * vec3(1.45, 1.40, 1.2), smoothstep(0., .9, vT.x)) * (.72 + .56 * vI.y); nW = normalize(mix(nW, vec3(0., 1., 0.), .5)); rough = .6; ao = mix(.34, 1., smoothstep(0., .7, vT.x)); thru = alb * ao * .6; bfGloss = .3;` }],
};
