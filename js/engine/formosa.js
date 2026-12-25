// The high mountains of Taiwan for the engine: old hemlocks with level crowns in storeys, the narrow fir of the treeline, knee-high arrow bamboo that covers whole ridges like a pelt, and alpine rhododendrons in flower.
// Trees: new names only, a route has them by naming them in its ENGINE_ROUTES entry, trees: { aspruce0: 'tsugaold' }. What covers the ground: under: { more: ['yushania', 'dujuan'] } with
// ground: { yushania: { m: [from, to] (m above the sea where it takes over), tallM (.8) }, dujuan: { spots: [[x, z, r], …] (the world's own metres: x east, z south of the middle of the route's bounds), stray (0–1: single bushes elsewhere above m) } }.
// Joined to the engine by one line at the foot of more-trees.js and one in land-kinds.js. Off unless a route asks. [wuling treatment, 24 Dec 2026]
// Look at the trees: node tools/showcase/rshoot.mjs wuling --line "t.jpg::tsugaold,tsugayoung,niitakafir,tsugawind::{}"
import * as THREE from '../../vendor/three.js';
import { Build, tuft, leaf, ss } from './plants.js';

const v3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), UP = v3(0, 1, 0);
/** name → [form, height, reach, leaves' colour (linear)], as in species.js */
export const FORMOSA_KINDS = {
  tsugaold: ['cedar', 26, 7.6, [.040, .068, .030]], tsugayoung: ['cedar', 14, 4.0, [.048, .080, .034]], niitakafir: ['spire', 19, 3.0, [.030, .058, .032]], tsugawind: ['windpine', 6.8, 3.6, [.044, .072, .034]],
};

/** An arrow-bamboo clump: upright canes, each with a few narrow leaves held out flat near its top. */
function canes(r, n, leaves, wide) {
  const B = new Build(); for (let k = 0; k < n; k++) { const a = r() * 6.283, d = Math.sqrt(r()) * .30, x = Math.cos(a) * d, z = Math.sin(a) * d, h = .62 + .45 * r(), c = r(), lx = (r() - .5) * .22, lz = (r() - .5) * .22;
    for (let j = 0; j < leaves; j++) { const t = .42 + .58 * (j + r() * .6) / leaves, b = r() * 6.283, dir = v3(Math.cos(b), .30 - .5 * r(), Math.sin(b)).normalize(), side = v3(-Math.sin(b), .1, Math.cos(b)), p = v3(x + lx * t, h * t, z + lz * t); leaf(B, p, dir, side, .20 + .12 * r(), wide * (.8 + .4 * r()), t, c, v3(dir.x * .35, .9, dir.z * .35).normalize()); } }
  return B;
}
/** A rhododendron: a round bush of small dark leaves, set all over with trusses of flowers (their vT.x is 2 and more). */
function rhodo(r, trusses, petals, leaves, big = 1) {
  const B = new Build(), on = (k, n, q) => { const y = 1 - (k + .5) / n * .95, a = k * 2.39996 + r() * .5, s = Math.sqrt(Math.max(0, 1 - y * y)), w = q * (.84 + .22 * Math.sin(a * 3 + 1) + .14 * Math.sin(a * 5 + y * 6)); return [v3(Math.cos(a) * s * .62 * w, y * .74 * w + .04, Math.sin(a) * s * .62 * w), v3(Math.cos(a) * s, y * .9 + .12, Math.sin(a) * s).normalize()]; };
  for (let k = 0; k < leaves; k++) { const [p, o] = on(k, leaves, .90), d = o.clone().add(v3(r() - .5, r() * .3, r() - .5)).normalize(), s = v3().crossVectors(d, UP).normalize(); leaf(B, p, d, s, .15 * big, .036 * big, .25 + .6 * p.y, r(), o); }
  for (let k = 0; k < trusses; k++) { const [p, o] = on(k, trusses, 1), c = r(), X = v3().crossVectors(o, Math.abs(o.y) > .9 ? v3(1, 0, 0) : UP).normalize(), Y = v3().crossVectors(o, X), L = (.070 + .03 * r()) * big; for (let j = 0; j < petals; j++) { const b = j / petals * 6.283 + c * 6, d = X.clone().multiplyScalar(Math.cos(b)).addScaledVector(Y, Math.sin(b)).addScaledVector(o, .45).normalize(), s = X.clone().multiplyScalar(-Math.sin(b)).addScaledVector(Y, Math.cos(b)); leaf(B, p, d, s, L, L * .42, 2 + .9 * Math.max(0, p.y), c, o); } }
  return B;
}
const CANE = `vec3 base = mix(cTurf, cDry, clamp(vI.z * .8 + (vT.z - .5) * .7, 0., 1.)); alb = mix(base * .42, base * vec3(1.55, 1.46, 1.02), smoothstep(.30, 1., vT.x)) * (.78 + .44 * vI.y); nW = normalize(mix(nW, vec3(0., 1., 0.), .55)); rough = .5; ao = mix(.24, 1., smoothstep(.35, .95, vT.x)); thru = alb * vec3(1.15, 1.15, .45) * ao * .7; bfGloss = .10;`;
const BLOOM = `{ float fl = step(1.5, vT.x), y = clamp(vT.x - 2., 0., 1.); vec3 pk = vI.y > .62 ? mix(vec3(.62, .100, .255), vec3(.80, .27, .43), vT.z) : vI.y > .2 ? mix(vec3(.74, .215, .385), vec3(.88, .50, .61), vT.z) : mix(vec3(.86, .58, .66), vec3(.92, .80, .82), vT.z); vec3 lf = mix(vec3(.030, .050, .016), vec3(.085, .125, .036), clamp(vT.x * .9, 0., 1.)); alb = mix(lf, pk * (.62 + .42 * y), fl); rough = .72; ao = mix(.25 + .7 * min(vT.x, 1.), .55 + .45 * y, fl); thru = alb * .45; bfGloss = .18; }`;

/** Names for under.more (land-kinds.js MORE): each returns the Patches it adds. */
export const MORE_FORMOSA = {
  yushania(x, r) {
    const Y = { m: [2850, 2960], tallM: .8, ...x.place.yushania }, on = (c) => ss(Y.m[0], Y.m[1], c.h + (c.nz[1] - .5) * 90), grow = (k, near) => (c) => { x.read(c); c.s = Y.tallM * k * (.62 + .5 * ss(.30, .72, c.nz[0] * .5 + c.nb[1] * .5)) * (.8 + .4 * c.r) * (.42 + .58 * ss(near, near + 5.5, c.road)); return on(c) * ss(near - .5, near + 1.4, c.road) * c.ok * (1 - c.crop) * ss(1.6, 1.25, c.sl); };
    return [{ name: 'cane1', title: 'Engine bamboo near', build: canes(r, 9, 4, .017), count: 7000, span: 62, seed: 81, wind: .22, uniforms: x.uni, pars: x.pars, where: grow(1, 5.0), surface: CANE },
      { name: 'cane2', title: 'Engine bamboo', build: canes(r, 5, 3, .046), far: { build: tuft(5, 1, .5, .11, r), from: 80 }, count: 21000, span: 250, seed: 82, wind: .18, uniforms: x.uni, pars: x.pars, where: (c) => { const k = grow(1.15, 5.6)(c); return k; }, surface: CANE }];
  },
  dujuan(x, r) {
    const D = { spots: [], stray: .05, ...x.place.dujuan }, Y = { m: [2850, 2960], ...x.place.yushania }, at = (c) => { let k = 0; for (const [a, b, R] of D.spots) k = Math.max(k, ss(R, R * .62, Math.hypot(c.x - a, c.z - b) + (c.nz[2] - .5) * R * .5)); return k; };
    const grow = (near, k) => (c) => { x.read(c); const q = at(c); c.s = k * (.85 + .9 * c.r) * (.75 + .5 * q) * (.7 + .3 * ss(near, near + 8, c.road)); return ss(near, near + 1, c.road) * (c.hard ? 0 : 1) * ss(1.7, 1.3, c.sl) * Math.max(q * ss(.24, .38, c.nz[1] * .55 + c.nz[0] * .45), D.stray * ss(Y.m[0], Y.m[1], c.h) * ss(.5, .62, c.nb[2])); };
    return [{ name: 'rhodo1', title: 'Engine rhododendrons', shadow: true, build: rhodo(r, 210, 5, 170, .74), far: { build: rhodo(r, 40, 3, 26, 1.95), from: 26 }, thinShade: .4, count: 9000, span: 330, seed: 83, wind: .03, road: 7, where: grow(7, 1.35), surface: BLOOM }];
  },
};
