// Red tussock, the high country's own grass: waist-high fountains of copper blades with straw-pale tips, standing close, and gusts that run over the whole hillside as waves of light. [crownrange treatment, 26 Dec 2026]
// A route's ENGINE_ROUTES entry: under: { more: ['redtussock'] } plants it from where ground.high begins; ground: { windWaves: { k: how strong the waves are, .55; reachM: how far off the eye still sees them, 1700; clump: how lumpy the hill reads past the plants, .8; glow: how much brighter it stands against the sun, as the blades do, 0 } } lets the same gusts run over the slopes behind.
// ground.high.tilt: [x0, z0, x1, z1, down, up]: where the heights begin is told by the way along the ride too: on the line from the first place to the second (metres on the route's plan) the land counts as so many metres lower before it and higher past it, so that level farmland ends at a line.
// Both read one field of wind (plants.js WIND), so a wave seen far off arrives in the blades beside the road. A route that does not ask has its shaders as before.
import * as THREE from '../../vendor/three.js';
import { Build, rng, ss } from './plants.js';
import { moorAt } from './paramo-grass.js';

const v3 = (x, y, z) => new THREE.Vector3(x, y, z);
/** One fountain: its blades leave a tight foot, stand up and arch over, the outer ones lower */
export function fountain(r, blades, segs, wide, B = new Build(), x0 = 0, z0 = 0, size = 1) {
  for (let k = 0; k < blades; k++) {
    const a = k * 2.39996 + r() * .5, e = Math.sqrt((k + .5) / blades), out = (.24 + .56 * e) * size, H = (1.04 - .32 * e) * (.86 + .28 * r()) * size, fx = Math.cos(a), fz = Math.sin(a), c = r(), w = wide * (.75 + .5 * r()), n = v3(fx * .45, .9, fz * .45).normalize(); let q = null;
    for (let s = 0; s <= segs; s++) { const t = s / segs, o = .06 * size + out * t ** 1.7, y = H * (t * 1.34 - .42 * t ** 2.6), ww = w * (1 - t ** 2.2) * .5, P = (g) => v3(x0 + fx * o - fz * ww * g, y, z0 + fz * o + fx * ww * g); if (s === segs) { const z = B.v(P(0), n, 1, 0, c); B.tri(q[0], q[1], z); } else { const p = [B.v(P(-1), n, t, -1, c), B.v(P(1), n, t, 1, c)]; if (q) { B.tri(q[0], q[1], p[0]); B.tri(q[1], p[1], p[0]); } q = p; } } }
  return B;
}
/** So many fountains standing close, for one plant of the sward: they touch, and hide the earth between them */
export function stand(r, n, blades, segs, wide, spread) { const B = new Build(); for (let i = 0; i < n; i++) { const a = i * 6.283 / n + r() * .8, d = spread * (.75 + .5 * r()); fountain(r, blades, segs, wide, B, Math.cos(a) * d, Math.sin(a) * d, .78 + .4 * r()); } return B; }
const GUST = 'texture2D(uNoise, vW.xz / 46. - uTime * vec2(.075, .05)).r';      // (plants.js WIND's own gust)
const BLADES = (deep) => /* glsl */`float t_ = clamp(vT.x, 0., 1.), g_ = smoothstep(.40, .74, ${GUST}); vec3 foot = mix(vec3(.150, .082, .034), vec3(.215, .118, .046), vT.z), mid = mix(vec3(.400, .205, .078), vec3(.500, .290, .110), vI.y), tip = mix(vec3(.620, .440, .215), vec3(.720, .550, .290), vT.z);
  alb = mix(mix(foot, mid, smoothstep(0., .5, t_)), tip, smoothstep(.55, 1., t_ + (vI.y - .5) * .25) * (.50 + .50 * g_)); alb *= (.80 + .34 * vI.y) * (1. + .26 * g_ * t_); nW = normalize(mix(nW, vec3(0., 1., 0.), .5)); rough = .72; ao = mix(${deep}, 1., smoothstep(0., .62, t_)); thru = alb * .42 * ao; bfGloss = .14;`;
export const MORE_TUSSOCK = {
  redtussock: (x) => {
    const m = x.uni.uHigh.value, tilt = x.place?.high?.tilt, on = (c) => (tilt ? ss(m.x, m.y, c.h + tiltAt(tilt, c.x, c.z) + (c.nz[0] - .5) * 36) : moorAt(c.h, [m.x, m.y], c.nz[0])) * (c.wild ?? 1) * (1 - c.crop) * (1 - c.built) * ss(1.45, 1.05, c.sl) * (c.hard ? 0 : 1), snow = x.place?.snow || [9e3, 9e3], bald = (c) => ss(snow[1] + 40, snow[0], c.h), gap = (c) => .55 + .45 * ss(.30, .46, c.nz[1] * .55 + c.nz[2] * .45), edge = (a, b) => (c) => .45 + .55 * ss(a, b, c.road);
    return [
      { name: 'rtus1', title: 'Engine red tussock near', build: stand(rng(71), 2, 17, 3, .036, .42), far: { build: stand(rng(71), 2, 10, 2, .062, .42), from: 15 }, count: 8200, span: 78, seed: 71, wind: .52, road: 3.95, where: (c) => { x.read(c); c.s = (.84 + .50 * c.r) * edge(4.2, 6.6)(c); return ss(4.1, 4.8, c.road) * on(c) * gap(c) * bald(c); }, surface: BLADES('.22') },
      { name: 'rtus2', title: 'Engine red tussock', build: stand(rng(72), 3, 6, 2, .105, .95), far: { build: stand(rng(73), 3, 4, 1, .24, 1.05), from: 95 }, count: 34000, span: 300, seed: 72, wind: .40, road: 6, where: (c) => { x.read(c); c.s = (1.0 + .60 * c.r) * edge(6.5, 13)(c); return ss(6.4, 9, c.road) * on(c) * gap(c) * bald(c); }, surface: BLADES('.34') }];
  },
};
/** metres the land counts for higher at (x, z)        pure */
export const tiltAt = (t, x, z) => { if (!t) return 0; const [x0, z0, x1, z1, lo, hi] = t, dx = x1 - x0, dz = z1 - z0, k = Math.max(0, Math.min(1, ((x - x0) * dx + (z - z0) * dz) / (dx * dx + dz * dz))); return lo + (hi - lo) * k; };
const TILT = 'uniform vec4 uTiltP; uniform vec2 uTiltH; float highUp(vec2 p){ vec2 d = uTiltP.zw - uTiltP.xy; return mix(uTiltH.x, uTiltH.y, clamp(dot(p - uTiltP.xy, d) / dot(d, d), 0., 1.)); } ';
/** the plants' own reading of the height, with the tilt in it */
export const tiltBlades = (glsl, U) => { if (!U.uTiltP) return glsl; const a = 'float hiK(){', b = 'uHigh.y + 15., vW.y)'; if (!glsl.includes(a) || !glsl.includes(b)) throw new Error('red-tussock: hiK has changed'); return glsl.replace(a, TILT + a).replace(b, 'uHigh.y + 15., vW.y + highUp(vW.xz))'); };
/** the text that tells how high up a place lies, with the tilt in it, for a route that has one */
export const tiltHigh = (glsl, U) => { if (!U.uTiltP) return glsl; const a = 'float highK(){', b = 'vW.y + (textureLod(uNoise, vW.xz / 540., 3.).g - .5) * 170.', c = 'vW.y > uHigh.x - 90. ?'; if (!glsl.includes(a) || !glsl.includes(b) || !glsl.includes(c)) throw new Error('red-tussock: highK has changed'); return glsl.replace(a, TILT + a).replace(b, 'vW.y + highUp(vW.xz) + (textureLod(uNoise, vW.xz / 540., 3.).g - .5) * 60.').replace(c, 'vW.y > uHigh.x - 150. ?'); };
export const tussockUniforms = (p) => ({ ...(p.high?.tilt ? { uTiltP: { value: new THREE.Vector4(...p.high.tilt.slice(0, 4)) }, uTiltH: { value: new THREE.Vector2(...p.high.tilt.slice(4)) } } : {}), ...(p.windWaves ? { uWaves: { value: new THREE.Vector4(p.windWaves.k ?? .55, p.windWaves.reachM ?? 1700, p.windWaves.clump ?? .8, p.windWaves.glow ?? 0) } } : {}) });
/** After the ground's rock: the hill past the plants has their colour, their lumps and their waves. s, n, h, far, sl, road, rock, wood, built, nz, nm, nb as there. */
const LATE = /* glsl */`
      { float up_ = smoothstep(uHigh.x, uHigh.y, h + (nz.r - .5) * NOISE_TILT) * (1. - built) * (1. - wood * .8) * (1. - rock) * smoothstep(1.35, .95, sl) * smoothstep(5., 8., road); if (up_ > .01) {
        float g0 = texture2D(uNoise, p / 46. - uTime * vec2(.075, .05)).r, g1 = texture2D(uNoise, p / 190. - uTime * vec2(.018, .012)).g, w_ = smoothstep(.40, .74, g0) * (.55 + .9 * smoothstep(.38, .66, g1)), seen = smoothstep(uWaves.y, uWaves.y * .35, far);
        vec4 c0 = texture2D(uNoise, p / 3.1), c1 = texture2D(uNoise, p / 7.7); float lump = smoothstep(.28, .72, c0.r * .6 + c1.g * .4), fine = 1. - smoothstep(120., 520., far); vec3 low_ = mix(cHigh, cHighDry, smoothstep(.36, .64, nm.g * .6 + nz.g * .4));
        vec4 c2 = texture2D(uNoise, p / 15.), c3 = texture2D(uNoise, p / 61.); float mid2 = smoothstep(.30, .70, c2.g * .55 + c1.r * .45), wide = smoothstep(.32, .68, c3.r * .5 + c2.b * .5), far2 = 1. - smoothstep(700., 2600., far); vec3 q_ = low_ * mix(1., .50 + .86 * lump, uWaves.z * (.30 + .70 * fine)) * mix(1., .62 + .72 * mid2, uWaves.z * smoothstep(50., 190., far) * far2) * mix(1., .88 + .24 * wide, uWaves.z * far2) * (.88 + .24 * nz.r); q_ = mix(q_, q_ * vec3(1.42, 1.44, 1.46) + vec3(.030, .022, .010), w_ * uWaves.x * seen); { vec3 v_ = normalize(vW - uCam); float to_ = max(dot(normalize(v_.xz), normalize(uSunDir.xz)), 0.); q_ *= 1. + uWaves.w * to_ * to_ * smoothstep(90., 260., far); q_.b *= 1. - .12 * uWaves.w * to_; } s.a = mix(s.a, q_, up_ * .92); s.r = mix(s.r, .92, up_); n = normalize(n + vec3(c0.r - .5, 0., c0.g - .5) * .55 * fine * up_); } }`;
export const tussockGround = (U) => (U.uWaves ? { key: U.uTiltP ? '-waves-tilt' : '-waves', pars: 'uniform vec4 uWaves;', late: LATE.replace('NOISE_TILT', U.uTiltP ? '36. + highUp(p)' : '90.') } : { key: '', pars: '', late: '' });
