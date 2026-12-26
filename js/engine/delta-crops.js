// Rice on a river plain, for the engine: young plants in rows, green as a traffic light, and ripe ones bowed under their ears, gold. They grow on plots painted from above (scene "landPaint" with plots: true; tools/ninhbinh/surface.py):
// the red under a plot's colour says which: .85–.90 young, .90–.955 ripe. A route asks with under: { more: ['deltarice'] }. Off unless named. [ninhbinh treatment, 25 Dec 2026]
import * as THREE from '../../vendor/three.js';
import { Build, leaf, tuft, ss, rng } from './plants.js';

const v3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
/** Which rice a field's red stands for        pure */
export const riceOf = (k) => (k > .955 || k < .85 ? null : k > .90 ? 'ripe' : 'young');
/** A clump of ripe rice: stiff leaves, and stalks that bow over under a heavy ear (the ear's vT.x is 2 and more). */
function ears(r, blades, stalks, wide) {
  const B = new Build(); for (let k = 0; k < blades; k++) { const a = r() * 6.283, d = r() * .16; leaf(B, v3(Math.cos(a) * d, 0, Math.sin(a) * d), v3(Math.cos(a) * .42, 1, Math.sin(a) * .42).normalize(), v3(-Math.sin(a), 0, Math.cos(a)), .62 + .3 * r(), .018 * wide, .5 + .4 * r(), r(), v3(0, 1, 0)); }
  for (let k = 0; k < stalks; k++) { const a = r() * 6.283, c = r(), f = v3(Math.cos(a), 0, Math.sin(a)), s = v3(-f.z, 0, f.x), h = .80 + .16 * r(), o = f.clone().multiplyScalar(.10 + .10 * r()).setY(h); leaf(B, o, f.clone().multiplyScalar(.9).setY(.34).normalize(), s, .15, .021 * wide, 2 + .3 * c, c, v3(f.x * .3, .9, f.z * .3)); leaf(B, o.clone().addScaledVector(f, .13).setY(h + .035), f.clone().multiplyScalar(.7).setY(-.75).normalize(), s, .17, .025 * wide, 2.3 + .4 * c, c, v3(f.x * .6, .7, f.z * .6)); }
  return B;
}
const on = (want, s0, s1, a) => (x) => (c) => { x.read(c); if (riceOf(c.paint || 0) !== want || c.hard) return 0; c.s = s0 + (s1 - s0) * c.r; return ss(a, a + .8, c.road) * ss(.5, .3, c.sl); };
const skin = (lo, hi, ear) => `{ float w = clamp(texture2D(uNoise, vW.xz / 71.).g * 1.8 - .4 + (vI.y - .5) * .4, 0., 1.), e = step(1.5, vT.x), t = min(vT.x, 1.); alb = mix(mix(${lo}, ${hi}, clamp(t * .8 + w * .35, 0., 1.)), ${ear} * (.80 + .40 * w), e) * mix(.36 + .74 * t, 1., e); nW = normalize(mix(nW, vec3(0., 1., 0.), .5)); rough = .6; ao = mix(mix(.32, 1., smoothstep(0., .7, t)), 1., e); thru = alb * .72; bfGloss = .2; }`;
const YOUNG = skin('vec3(.085, .185, .020)', 'vec3(.300, .455, .050)', 'vec3(.30, .38, .08)'), RIPE = skin('vec3(.17, .165, .035)', 'vec3(.40, .315, .070)', 'vec3(.56, .400, .085)');

export const MORE_DELTA = {
  deltarice(x) {
    const P = (o) => ({ uniforms: x.uni, pars: x.pars, ...o });
    return [
      P({ name: 'lua1', title: 'Engine young rice near', build: tuft(9, 2, .20, .020, rng(441)), far: { build: tuft(6, 1, .26, .034, rng(441)), from: 16 }, count: 15000, span: 70, seed: 441, wind: .30, where: on('young', .58, .80, 7.4)(x), surface: YOUNG }),
      P({ name: 'lua2', title: 'Engine young rice', build: tuft(7, 1, .40, .060, rng(442)), far: { build: tuft(4, 1, .55, .12, rng(442)), from: 70 }, count: 26000, span: 230, seed: 442, wind: .26, where: on('young', .62, .84, 7.8)(x), surface: YOUNG }),
      P({ name: 'luachin1', title: 'Engine ripe rice near', build: ears(rng(443), 8, 8, 1), far: { build: ears(rng(443), 5, 5, 1.4), from: 15 }, count: 15000, span: 70, seed: 443, wind: .20, where: on('ripe', .86, 1.12, 7.4)(x), surface: RIPE }),
      P({ name: 'luachin2', title: 'Engine ripe rice', build: ears(rng(444), 5, 5, 1.9), far: { build: ears(rng(444), 3, 3, 3.6), from: 70 }, count: 26000, span: 230, seed: 444, wind: .18, where: on('ripe', .88, 1.14, 7.8)(x), surface: RIPE }),
    ];
  },
};
