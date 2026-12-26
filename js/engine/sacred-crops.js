// The fields of a high Andean valley for the engine: tall green maize under golden tassels, quinoa in red, gold and orange plumes, ripe barley. They grow on plots painted from above (scene "landPaint" with plots: true; tools/vallesagrado/fields.py):
// the red under a plot's colour says which: .62–.68 red quinoa, –.74 golden, –.80 orange, –.86 maize, .88–.94 barley. A route asks with under: { more: ['sacredcrops'] }. Off unless named. [vallesagrado treatment, 26 Dec 2026]
import * as THREE from '../../vendor/three.js';
import { Build, leaf, tuft, ss, rng } from './plants.js';

const v3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), UP = v3(0, 1, 0);
/** Which crop a field's red stands for        pure */
export const sacredOf = (k) => (k < .60 || k > .95 ? null : k < .68 ? 'red' : k < .74 ? 'gold' : k < .80 ? 'orange' : k < .87 ? 'maize' : 'barley');
/** Quinoa: a stem, broad leaves low down, a heavy plume of seed on top (its vT.x is 2 and more). */
function plume(r, stems, rings, wide) {
  const B = new Build(); for (let k = 0; k < stems; k++) {
    const a = r() * 6.283, d = stems > 1 ? .12 + .30 * Math.sqrt(r()) : 0, x = Math.cos(a) * d, z = Math.sin(a) * d, h = .80 + .22 * r(), c = r(), lx = (r() - .5) * .10, lz = (r() - .5) * .10; { const b = r() * 3; leaf(B, v3(x, 0, z), v3(lx, 1, lz).normalize(), v3(Math.cos(b), 0, Math.sin(b)), h * .62, .016 * wide, .3, c, UP); }
    for (let j = 0; j < 4; j++) { const b = j * 2.4 + c * 6, dir = v3(Math.cos(b), .45, Math.sin(b)).normalize(); leaf(B, v3(x, h * (.16 + .11 * j), z), dir, v3(-Math.sin(b), 0, Math.cos(b)), .24, .060 * wide, .35 + .15 * j, c, v3(dir.x * .3, .95, dir.z * .3)); }
    const sides = rings > 5 ? 5 : 3, seg = rings > 5 ? 4 : rings > 3 ? 2 : 1, heads = rings > 5 ? 5 : rings > 3 ? 3 : 1;      // (each head: a knobbly spindle, the tallest in the middle)
    for (let q = 0; q < heads; q++) { const b = q * 2.4 + c * 6, out = q ? .55 : .06, dir = v3(Math.cos(b) * out, 1, Math.sin(b) * out).normalize(), H = (q ? .24 : .46) * (.9 + .2 * r()) * (heads === 1 ? 1.12 : 1), o = v3(x + lx * h, h * (q ? .50 + .06 * q : .54), z + lz * h), R = (q ? .042 : .058) * wide * (heads === 1 ? 1.35 : 1), e1 = v3(dir.y, -dir.x, 0).normalize(), e2 = e1.clone().cross(dir); let last = null;
      for (let i = 0; i <= seg; i++) { const u = i / seg, w = R * (i === seg ? .12 : i === 0 ? .55 : 1.05 - .55 * u), p = o.clone().addScaledVector(dir, H * u), ring = []; for (let k2 = 0; k2 < sides; k2++) { const a2 = k2 / sides * 6.283 + i * .6, n = e1.clone().multiplyScalar(Math.cos(a2)).addScaledVector(e2, Math.sin(a2)); ring.push(B.v(p.clone().addScaledVector(n, w * (.85 + .3 * r())), n.clone().multiplyScalar(.8).add(v3(0, .35, 0)).normalize(), 2 + .75 * u + .2 * r(), 0, c)); } if (last) for (let k2 = 0; k2 < sides; k2++) { const k3 = (k2 + 1) % sides; B.tri(last[k2], ring[k2], ring[k3]); B.tri(last[k2], ring[k3], last[k3]); } last = ring; } }
  } return B;
}
/** Maize in full height: long bowed leaves on both sides of the stalk, a cob in its husk, a spread tassel. */
function stalk(r, leaves, segs, wide = 1) {
  const B = new Build(), turn = r() * 3; for (const t of [0, 1.57]) leaf(B, v3(0, 0, 0), v3(0, 1, 0), v3(Math.cos(t), 0, Math.sin(t)), .95, .013 * wide, .2, .4, v3(0, .4, 1));
  for (let k = 0; k < leaves; k++) { const y = .10 + .74 * k / leaves, a = turn + (k % 2) * 3.1416 + (r() - .5) * .9, L = .36 + .14 * r(), c = r(), f = v3(Math.cos(a), 0, Math.sin(a)), s = v3(-f.z, 0, f.x); let q = null; for (let i = 0; i <= segs; i++) { const t = i / segs, p = f.clone().multiplyScalar(L * t).setY(y + L * (.95 * t - 1.20 * t * t)), w = .034 * wide * Math.sin(Math.min(1, t * .8 + .2) * Math.PI) ** .7 * (i === segs ? 0 : 1), n = v3(f.x * .4 * (t - .3), .9, f.z * .4 * (t - .3)).normalize(), nq = [B.v(p.clone().addScaledVector(s, -w), n, y, -1, c), B.v(p.clone().addScaledVector(s, w), n, y, 1, c)]; if (q) { B.tri(q[0], q[1], nq[1]); B.tri(q[0], nq[1], nq[0]); } q = nq; } }
  for (let k = 0; k < (segs > 2 ? 6 : 3); k++) { const b = k * 1.05 + turn; leaf(B, v3(0, .92), v3(Math.cos(b) * .55, 1, Math.sin(b) * .55).normalize(), v3(-Math.sin(b), 0, Math.cos(b)), .17, .012 * wide, 2.5, .9, UP); }
  { const b = turn + .8; leaf(B, v3(.02, .44), v3(Math.cos(b) * .5, 1, Math.sin(b) * .5).normalize(), v3(-Math.sin(b), 0, Math.cos(b)), .17, .034 * wide, 3.3, .5, v3(Math.cos(b), .4, Math.sin(b))); } return B;
}
const at = (want, s0, s1, a, k = 1) => (x) => (c) => { x.read(c); if (sacredOf(c.paint || 0) !== want || c.hard) return 0; c.s = s0 + (s1 - s0) * c.r; return k * ss(a, a + .8, c.road) * ss(1.5, 1.1, c.sl); };
const quinoa = (lo, hi) => `{ float fl = step(1.5, vT.x), w = clamp(texture2D(uNoise, vW.xz / 37.).g * 1.7 - .35 + (vI.y - .5) * .7, 0., 1.); vec3 lf = mix(vec3(.050, .080, .022), vec3(.155, .165, .045), clamp(vT.x * 1.4, 0., 1.)), pk = mix(${lo}, ${hi}, w); alb = mix(lf, pk * (.62 + .55 * (vT.x - 2.)), fl); nW = normalize(mix(nW, vec3(0., 1., 0.), .4)); rough = .85; ao = mix(.30 + .6 * min(vT.x, 1.), .92, fl); thru = alb * .55; bfGloss = .1; }`;
const RED = quinoa('vec3(.34, .025, .035)', 'vec3(.62, .085, .060)'), GOLD = quinoa('vec3(.62, .36, .045)', 'vec3(.86, .58, .110)'), ORANGE = quinoa('vec3(.60, .17, .030)', 'vec3(.82, .36, .090)');
const MAIZE = 'vec3 g = mix(vec3(.060, .125, .020), vec3(.185, .280, .045), clamp(vT.x * .9 + (vI.y - .5) * .5, 0., 1.)); alb = vT.x > 3. ? vec3(.40, .42, .10) : vT.x > 1.5 ? vec3(.66, .48, .16) : g * (.50 + .70 * vT.x); rough = .62; ao = mix(.35, 1., smoothstep(0., .6, vT.x)); thru = alb * .65; bfGloss = .2;';
const BARLEY = 'float gd = texture2D(uNoise, vW.xz / 53.).b; alb = mix(vec3(.42, .29, .085), vec3(.66, .50, .19), clamp(gd * 1.3 - .1 + (vI.y - .5) * .4, 0., 1.)) * (.45 + .70 * vT.x); nW = normalize(mix(nW, vec3(0., 1., 0.), .5)); rough = .7; ao = mix(.4, 1., smoothstep(0., .7, vT.x)); thru = alb * .6; bfGloss = .15;';

export const MORE_SACRED = {
  sacredcrops(x) {
    const P = (o) => ({ uniforms: x.uni, pars: x.pars, ...o }), q = [plume(rng(511), 5, 8, 1), plume(rng(512), 4, 4, 1.35), plume(rng(513), 3, 2, 2.3)], two = (name, title, want, surface, seed) => [
      P({ name: `${name}1`, title: `Engine ${title} near`, build: q[0], far: { build: q[1], from: 12 }, count: 7000, span: 60, seed, wind: .13, where: at(want, 1.35, 1.80, 6.2)(x), surface }),
      P({ name: `${name}2`, title: `Engine ${title}`, build: q[1], far: { build: q[2], from: 52 }, count: 19000, span: 210, seed: seed + 1, wind: .11, where: at(want, 1.45, 1.95, 6.8)(x), surface })];
    return [...two('kinwared', 'red quinoa', 'red', RED, 511), ...two('kinwagold', 'golden quinoa', 'gold', GOLD, 521), ...two('kinwaorange', 'orange quinoa', 'orange', ORANGE, 531),
      P({ name: 'sara1', title: 'Engine tall maize near', shadow: true, build: stalk(rng(541), 11, 4), far: { build: stalk(rng(541), 7, 2, 1.5), from: 24 }, thinShade: .4, count: 6500, span: 90, seed: 541, wind: .09, where: at('maize', 2.3, 2.95, 7.2)(x), surface: MAIZE }),
      P({ name: 'sara2', title: 'Engine tall maize', build: stalk(rng(542), 6, 2, 2.0), far: { build: stalk(rng(542), 4, 1, 3.6), from: 90 }, count: 15000, span: 270, seed: 542, wind: .08, where: at('maize', 2.3, 2.9, 7.8)(x), surface: MAIZE }),
      P({ name: 'cebada', title: 'Engine ripe barley', build: tuft(11, 2, .22, .024, rng(551)), far: { build: tuft(7, 1, .36, .055, rng(551)), from: 36 }, count: 24000, span: 130, seed: 551, wind: .30, where: at('barley', .72, .95, 5.8)(x), surface: BARLEY })];
  },
};
