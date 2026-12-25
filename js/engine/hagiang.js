// The stone plateau of Hà Giang for the engine: buckwheat in flower from white to deep pink, dry maize between grey rocks, mustard in yellow bloom, rice on its way to gold; the narrow dark sa mộc (China fir) that stands round every hamlet.
// Trees: new names only, a route has them by naming them in its ENGINE_ROUTES entry, trees: { eucalipto0: 'samoc' }.
// Crops: scene "landPaint" with plots: true (js/world/toolbox/materials/land-paint.js): fields painted from above whose red says which crop stands there: .70 mustard, .80 maize, .90 rice, 1 buckwheat; with under: { more: ['karstcrops'] } they grow by the road.
// A route that names none of it is as before, to the letter. [mapileng treatment, 25 Dec 2026]
import * as THREE from '../../vendor/three.js';
import { Build, leaf, tuft, ss, rng } from './plants.js';

const v3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), UP = v3(0, 1, 0);
/** name → [form, height, reach, leaves' colour (linear)], as in species.js */
export const HAGIANG_KINDS = { samoc: ['spire', 15, 2.5, [.038, .078, .034]], samocyoung: ['spire', 9, 1.8, [.050, .098, .038]] };
/** Which crop a field's red stands for        pure */
export const cropOf = (k) => (k > .955 ? 'buckwheat' : k > .85 ? 'rice' : k > .75 ? 'maize' : k > .62 ? 'mustard' : null);

/** A clump of buckwheat (or mustard): thin red-green stems, a few leaves low down, heads of small flowers on top (their vT.x is 2 and more). */
function bloom(r, stems, heads, petals, big) {
  const B = new Build(); for (let k = 0; k < stems; k++) {
    const a = r() * 6.283, d = Math.sqrt(r()) * .46, x = Math.cos(a) * d, z = Math.sin(a) * d, h = .40 + .34 * r(), c = r(), lx = (r() - .5) * .22, lz = (r() - .5) * .22; { const b = r() * 6.283; leaf(B, v3(x, 0, z), v3(lx, 1, lz).normalize(), v3(Math.cos(b), 0, Math.sin(b)), h, .012, .5, c, UP); }
    for (let j = 0; j < 2; j++) { const b = r() * 6.283, dir = v3(Math.cos(b), .25, Math.sin(b)).normalize(); leaf(B, v3(x + lx * .4, h * (.25 + .3 * j), z + lz * .4), dir, v3(-Math.sin(b), 0, Math.cos(b)), .13, .05, .35 + .25 * j, c, v3(dir.x * .3, .95, dir.z * .3)); }
    for (let j = 0; j < heads; j++) { const o = v3(x + lx + (r() - .5) * .16, h * (.86 + .22 * r()), z + lz + (r() - .5) * .16); for (let i = 0; i < petals; i++) { const b = i / petals * 6.283 + c * 6, dir = v3(Math.cos(b), .35 + .3 * r(), Math.sin(b)).normalize(); leaf(B, o, dir, v3(-Math.sin(b), 0, Math.cos(b)), .058 * big, .030 * big, 2 + .5 * r(), c, v3(dir.x * .35, .92, dir.z * .35)); } }
  } return B;
}
/** A stalk of maize gone dry: long bowed leaves on both sides, a cob, a tassel. */
function corn(r, leaves, segs) {
  const B = new Build(), turn = r() * 3; { const s = v3(.022, 0, 0), a = B.v(v3(-.022), v3(0, .4, 1), 0, 0, .5), b = B.v(s, v3(0, .4, 1), 0, 0, .5), c = B.v(v3(.014, .98), v3(0, .4, 1), .9, 0, .5), e = B.v(v3(-.014, .98), v3(0, .4, 1), .9, 0, .5); B.tri(a, b, c); B.tri(a, c, e); }
  for (let k = 0; k < leaves; k++) { const y = .14 + .70 * k / leaves, a = turn + (k % 2) * 3.1416 + (r() - .5) * .7, L = .34 + .14 * r(), c = r(), f = v3(Math.cos(a), 0, Math.sin(a)), s = v3(-f.z, 0, f.x); let q = null; for (let i = 0; i <= segs; i++) { const t = i / segs, p = f.clone().multiplyScalar(L * t).setY(y + L * (.85 * t - 1.25 * t * t)), w = .030 * Math.sin(Math.min(1, t * .8 + .2) * Math.PI) ** .7 * (i === segs ? 0 : 1), n = v3(f.x * .4 * (t - .3), .9, f.z * .4 * (t - .3)).normalize(), nq = [B.v(p.clone().addScaledVector(s, -w), n, y, -1, c), B.v(p.clone().addScaledVector(s, w), n, y, 1, c)]; if (q) { B.tri(q[0], q[1], nq[1]); B.tri(q[0], nq[1], nq[0]); } q = nq; } }
  for (let k = 0; k < 4; k++) { const b = k * 1.57 + turn; leaf(B, v3(0, .96), v3(Math.cos(b) * .4, 1, Math.sin(b) * .4).normalize(), v3(-Math.sin(b), 0, Math.cos(b)), .14, .010, 1, .9, UP); }
  { const b = turn + .8; leaf(B, v3(.02, .46), v3(Math.cos(b) * .5, 1, Math.sin(b) * .5).normalize(), v3(-Math.sin(b), 0, Math.cos(b)), .17, .032, 2.2, .5, v3(Math.cos(b), .4, Math.sin(b))); } return B;
}
const near = (c, a) => ss(a, a + .8, c.road) * (c.hard ? 0 : 1), flower = (cols) => `{ float fl = step(1.5, vT.x); vec3 lf = mix(vec3(.045, .075, .018), vec3(.115, .165, .045), clamp(vT.x * 1.2, 0., 1.)); float w = clamp(texture2D(uNoise, vW.xz / 53.).g * 1.9 - .45 + (vI.y - .5) * .5, 0., 1.); vec3 pk = ${cols}; alb = mix(lf, pk * (.72 + .5 * (vT.x - 2.)), fl); nW = normalize(mix(nW, vec3(0., 1., 0.), .45)); rough = .8; ao = mix(.35 + .5 * min(vT.x, 1.), .95, fl); thru = alb * .5; bfGloss = .1; }`;
const PINK = 'mix(vec3(.86, .70, .74), mix(vec3(.80, .36, .52), vec3(.66, .13, .34), smoothstep(.45, 1., w)), smoothstep(.08, .5, w))', YELLOW = 'mix(vec3(.86, .66, .06), vec3(.92, .78, .16), w)';
const at = (want, k, s0, s1, a, thin = 1) => (x) => (c) => { x.read(c); const p = c.paint || 0, on = cropOf(p) === want ? 1 : 0; c.s = s0 + (s1 - s0) * c.r; return on * k * near(c, a) * ss(1.62, 1.3, c.sl) * thin; };

/** Names for under.more (land-kinds.js MORE): the crops of the painted plots. */
export const MORE_HAGIANG = {
  karstcrops(x) {
    const P = (o) => ({ uniforms: x.uni, pars: x.pars, ...o }), bw = [bloom(rng(311), 11, 4, 5, 1), bloom(rng(312), 9, 3, 3, 1.75), bloom(rng(313), 6, 2, 2, 3.4)];
    return [
      P({ name: 'tamgiac1', title: 'Engine buckwheat near', build: bw[0], far: { build: bw[1], from: 11 }, count: 9000, span: 56, seed: 311, wind: .16, where: at('buckwheat', 1, .95, 1.45, 5.4)(x), surface: flower(PINK) }),
      P({ name: 'tamgiac2', title: 'Engine buckwheat', build: bw[1], far: { build: bw[2], from: 48 }, count: 26000, span: 210, seed: 312, wind: .14, where: at('buckwheat', 1, 1.05, 1.6, 6)(x), surface: flower(PINK) }),
      P({ name: 'cai1', title: 'Engine mustard near', build: bw[0], far: { build: bw[1], from: 11 }, count: 7000, span: 56, seed: 315, wind: .16, where: at('mustard', 1, 1.2, 1.8, 5.4)(x), surface: flower(YELLOW) }),
      P({ name: 'cai2', title: 'Engine mustard', build: bw[1], far: { build: bw[2], from: 48 }, count: 20000, span: 200, seed: 316, wind: .14, where: at('mustard', 1, 1.25, 1.9, 6)(x), surface: flower(YELLOW) }),
      P({ name: 'ngo', title: 'Engine maize', shadow: true, build: corn(rng(321), 9, 4), far: { build: corn(rng(321), 7, 2), from: 32 }, thinShade: .5, count: 15000, span: 170, seed: 321, wind: .10, where: at('maize', .72, 1.75, 2.5, 6.6)(x), surface: 'vec3 dry = mix(vec3(.30, .225, .095), vec3(.44, .35, .165), vI.y), grn = mix(vec3(.10, .135, .035), vec3(.19, .22, .065), vI.y); alb = vT.x > 1.5 ? vec3(.52, .33, .06) : mix(dry, grn, smoothstep(.35, .85, vT.x * .7 + (vI.z - .5) * .9)) * (.6 + .5 * vT.x); rough = .7; ao = mix(.4, 1., smoothstep(0., .6, vT.x)); thru = alb * .5; bfGloss = .15;' }),
      P({ name: 'lua', title: 'Engine rice', build: tuft(11, 2, .22, .026, rng(331)), far: { build: tuft(8, 1, .34, .05, rng(331)), from: 40 }, count: 30000, span: 130, seed: 331, wind: .30, where: at('rice', 1, .62, .85, 5.2)(x), surface: 'float gd = clamp(texture2D(uNoise, vW.xz / 67.).b * 1.8 - .4, 0., 1.); alb = mix(vec3(.13, .20, .035), vec3(.40, .33, .07), gd * .8 + (vI.y - .5) * .3) * (.45 + .75 * vT.x); nW = normalize(mix(nW, vec3(0., 1., 0.), .5)); rough = .55; ao = mix(.4, 1., smoothstep(0., .7, vT.x)); thru = alb * .7; bfGloss = .25;' }),
    ];
  },
};

/** The plots themselves in the ground's shader (land-paint.js): the picture's colour as it is, in plants' grain, rows where one stands close; no cinder. */
export const PLOT_GLSL = /* glsl */`
      { vec2 pq = (p + (nz.rg - .5) * 3.4 - uPaintO.xy) * uPaintO.zw; if (pq.x > 0. && pq.y > 0. && pq.x < 1. && pq.y < 1.) { float pr = texture2D(uPaintM, pq).r, ck = smoothstep(.40, .60, pr) * smoothstep(5.0, 6.1, road + (nz.r - .5) * 1.2) * (1. - rock * .92);
        if (ck > .01) { vec3 c = texture2D(uPaintC, pq).rgb; if (pr > .955) c = mix(c, vec3(.13, .15, .05), smoothstep(75., 25., far) * .78); float g1 = texture2D(uNoise, p / 3.1).r, g2 = texture2D(uNoise, p / 9.7).g, close = smoothstep(70., 18., far), rw = smoothstep(.16, .34, abs(fract(dot(p, vec2(.80, .60)) / .95 + (nz.g - .5) * .3) - .5)); vec3 soil = cSoil * (.62 + .5 * g1);
          Surf q = tint(flatS(p, 1.2, 2.), 2., mix(c * (.62 + .50 * g1 + .28 * (g2 - .5)), soil, close * (pr > .85 && pr < .955 ? .12 : .30 + .40 * rw)), .4); q.r = .94; q.n.xy *= .7; s = mixS(s, q, ck); n = normalize(mix(n, bend(nW, q.n), ck * .8)); bfGloss = mix(bfGloss, .1, ck); } } }`;
