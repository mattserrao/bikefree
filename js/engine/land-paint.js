// Painted land in the engine's ground (scene "landPaint", js/world/toolbox/materials/land-paint.js): loose cinder in the picture's colours, coarser close by, and young lava: black, broken, with pits between its blocks.
// under: { more: ['aa'] } sets the lava's own blocks on it (land-kinds.js MORE). A route without paint has the ground's shader as before, to the letter. [haleakala treatment, 24 Dec 2026]
import { block } from './talus.js';
import { rng, ss } from './plants.js';
import { paintAt } from '../world/toolbox/materials/land-paint.js';

const PARS = /* glsl */`uniform sampler2D uPaintC, uPaintM; uniform vec4 uPaintO;
  float aaH(vec2 p){ return texture2D(uNoise, p / 27.).r * 1.0 + texture2D(uNoise, p / 8.1).g * .60 + texture2D(uNoise, p / 2.9).b * .30; }`;
/** After the land's own turf, scrub and rock: s the surface; p, h, far, road, sl, n, nW, nz, nm, rock as there. */
const LATE = /* glsl */`
      { vec2 pw = p + (nz.rg - .5) * 34. + (texture2D(uNoise, p / 6.7).ba - .5) * 9., pq = (pw - uPaintO.xy) * uPaintO.zw; if (pq.x > 0. && pq.y > 0. && pq.x < 1. && pq.y < 1.) { vec2 pm = texture2D(uPaintM, pq).rg; float edge = smoothstep(4.7, 6.8, road + (nz.r - .5) * 1.6), ck = pm.r * edge * smoothstep(.10, .45, pm.r + (nz.b - .5) * .5 + (nm.g - .5) * .3), lk = smoothstep(.30, .62, pm.g + (nz.a - .5) * .35) * edge;
        if (ck > .01) { vec3 c = texture2D(uPaintC, pq).rgb * .62; float l = clamp(dot(s.a, vec3(.333)) / max(dot(mix(cRock, cRock2, .5), vec3(.333)), .01), .55, 1.5);
          Surf q = tint(flatS(p, .9, 3.), 3., c, .15), q2 = tint(flatS(p + 7., 5.2, 3.), 3., c, .15); q = mixS(q, q2, .30 + .5 * smoothstep(20., 90., far)); float g1 = texture2D(uNoise, p / 41. + h / 170.).g, g2 = texture2D(uNoise, p / 118.).r, wide = smoothstep(60., 380., far); q.a *= (.80 + .40 * nz.g) * (.88 + .26 * texture2D(uNoise, p / 5.1).r) * mix(1., (.62 + .76 * g1) * (.74 + .52 * g2), wide * .85);
          { vec2 e = vec2(7., 0.); float a0 = texture2D(uNoise, p / 73.).b * 9. + g1 * 4., ax = texture2D(uNoise, (p + e) / 73.).b * 9. + texture2D(uNoise, (p + e) / 41. + h / 170.).g * 4., ay = texture2D(uNoise, (p + e.yx) / 73.).b * 9. + texture2D(uNoise, (p + e.yx) / 41. + h / 170.).g * 4.; q.n = normalize(q.n + vec3((a0 - ax) / 7., (a0 - ay) / 7., 0.) * .8 * wide * smoothstep(9000., 3500., far)); } q.r = .95; q.n.xy *= mix(1.1, .5, smoothstep(60., 400., far));
          vec3 rc = c * mix(l, 1., .25); float loose = 1. - rock * .8; s = mixS(s, q, ck * loose); s.a = mix(s.a, rc, ck * rock * .72); n = normalize(mix(n, bend(nW, q.n), ck * loose * .85)); s.o = mix(s.o, 1., ck * .4 * loose); }
        if (lk > .01) { float e = far < 160. ? .30 : 1.3, h0 = aaH(p), hx = aaH(p + vec2(e, 0.)), hy = aaH(p + vec2(0., e)); vec2 lg = vec2(h0 - hx, h0 - hy) / e * mix(1.5, .8, smoothstep(40., 400., far)); float pit = smoothstep(1.02, .62, h0);
          Surf a = tint(flatS(p, 2.4, 0.), 0., mix(vec3(.0225, .0200, .0205), vec3(.060, .030, .021), smoothstep(.60, .74, nm.g * .6 + nz.r * .4)) * (.55 + .72 * h0), .30); a.a = mix(a.a, vec3(.085, .088, .070), .42 * smoothstep(.56, .76, nz.a) * smoothstep(.9, 1.25, h0)); a.a *= 1. - .62 * pit; a.o *= 1. - .55 * pit; a.n = normalize(vec3(a.n.xy * 1.2 + lg, 1.)); a.r = .82;
          s = mixS(s, a, lk); n = normalize(mix(n, bend(nW, a.n), lk)); bfRock = max(bfRock, lk * .8); rock *= 1. - lk; } } }`;
export const paintGround = (U) => (U.uPaintC ? { key: '-paint', pars: PARS, late: LATE } : { key: '', pars: '', late: '' });

/** The planting's word on it: nothing green on the lava, little on deep cinder; c.lava for the blocks. */
export function barePaint(P, c) { const l = paintAt(P, c.x, c.z, 1), k = paintAt(P, c.x, c.z, 0), q = (1 - ss(.15, .5, l)) * (1 - .8 * k); c.lava = l; c.ok *= q; c.turf *= q; c.wild *= q; }
/** Rough blocks of the lava's own crust, from a fist to a car. [how many, across how wide a square, smallest and largest (m), how near the road] */
export const MORE_PAINT = { aa: (x) => [[3200, 80, .22, .62, 5.0], [3000, 230, .6, 2.3, 6.8], [420, 380, 1.9, 4.6, 11]].map(([n, span, s0, s1, near], i) => ({ name: `aa${i}`, title: ['Engine lava crust', 'Engine lava blocks', 'Engine lava slabs'][i], shadow: i > 0, stone: true, build: block(rng(81 + i), i ? 3 : 1), far: i ? { build: block(rng(81 + i), 1), from: i > 1 ? 80 : 34 } : null, count: n, span, seed: 81 + i, wind: 0, road: near, uniforms: x.uni, pars: x.sp,
  where: (c) => { x.read(c); c.s = s0 + (s1 - s0) * c.r ** 2.4; return (c.hard ? 0 : 1) * ss(.35, .7, c.lava || 0) * ss(near + c.s * .4, near + c.s * .4 + 1, c.road) * ss(1.5, 1.05, c.sl) * (.35 + .65 * ss(.40, .56, c.nz[0] * .5 + c.nz[2] * .5)); },
  surface: `{ Surf q = stone(vW * 1.9, nW, distance(vW, uCam)); float l = clamp(dot(q.a, vec3(.333)) / max(dot(mix(cRock, cRock2, .5), vec3(.333)), .01), .35, 2.); alb = mix(vec3(.026, .023, .0235), vec3(.082, .038, .026), step(.86, vI.y) * .8) * l * (.72 + .6 * vT.z); alb = mix(alb, vec3(.105, .108, .085), smoothstep(.62, .82, texture2D(uNoise, vW.xz / 1.7 + vW.y).r) * smoothstep(.2, .8, nW.y) * .55); nW = q.n; rough = .86; bfRock = .8; ao = q.o * (.28 + .72 * smoothstep(.02, .5, vT.x)); }` })) };
