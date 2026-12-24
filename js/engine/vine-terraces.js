// Vineyard terraces on a slope, seen from beside the road or from across a lake: pale stone walls along the contour, rows of vines between them, a stair here and there. A scene asks: "vineTerraces": { spots: [[lat, lon, radius m], …] (where they
// lie, laid together), topM (none above), stepM (metres of height from wall to wall), leaf, leaf2, wall, soil: colours }. Drawn in the ground's own shader: far off the walls are taken two, four, eight at a time, so that they stay lines and never shimmer.
// Nothing else grows in them (under.js). A route without vineTerraces has the ground's shader as before, to the letter. [lavaux treatment, 24 Dec 2026]
import * as THREE from '../../vendor/three.js';
import { vineMask, vineAt } from '../world/toolbox/materials/vine-slopes.js';
export { vineMask, vineAt };

const col = (h) => new THREE.Color(h);
export function vineUniforms(cfg, proj) {
  if (!cfg?.spots?.length) return {}; const K = vineMask(cfg.spots.map(([la, lo, r]) => { const p = proj.toLocal(la, lo); return { x: p.x, z: p.z, r }; })), t = new THREE.DataTexture(K.data, K.w, K.h, THREE.RedFormat); t.unpackAlignment = 1; t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true;
  return { uVineM: { value: t }, uVineO: { value: new THREE.Vector4(K.x0 - K.cell / 2, K.z0 - K.cell / 2, 1 / (K.w * K.cell), 1 / (K.h * K.cell)) }, uVineP: { value: new THREE.Vector2(cfg.topM ?? 9000, cfg.stepM ?? 2.6) }, cVine: { value: col(cfg.leaf || '#6f8f2c') }, cVineB: { value: col(cfg.leaf2 || '#a3a83a') }, cVineW: { value: col(cfg.wall || '#cfc3a6') }, cVineS: { value: col(cfg.soil || '#8a7450') }, _vine: { value: K } };
}
const PARS = /* glsl */`uniform sampler2D uVineM; uniform vec4 uVineO; uniform vec2 uVineP; uniform vec3 cVine, cVineB, cVineW, cVineS;
  /** x: how much wall, y: how far up between two walls (0–1), at a step of S metres; w: a pixel's height in steps */
  vec2 vineStep(float hh, float S, float w){ float t = fract(hh / S), a = max(w * 1.2, .02), q = .27 - .11 * smoothstep(.09, .02, w); return vec2(smoothstep(0., a, t) * (1. - smoothstep(q, q + a, t)) , clamp((t - q) / (1. - q), 0., 1.)); }`;
/** After the land's own turf, crops and rock: s the surface; p, h, far, road, sl, slm, nW, n, nz, nm, nb, built, wood, wet, g as there. */
const LATE = /* glsl */`
      { vec2 vq = (p - uVineO.xy) * uVineO.zw; float vm = vq.x > 0. && vq.y > 0. && vq.x < 1. && vq.y < 1. ? texture2D(uVineM, vq).r : 0.; if (vm > .01) {
        float steep = max(slm, sl * .6); vm = smoothstep(.25, .6, vm + (nz.r - .5) * .3) * smoothstep(.07, .15, steep) * (1. - smoothstep(2.1, 2.8, steep)) * (1. - built * .55) * smoothstep(uVineP.x, uVineP.x - 60., h + (nm.r - .5) * 90.) * smoothstep(6.4, 7.6, road) * smoothstep(.9, .6, wet) * (1. - smoothstep(.62, .74, wood * .55 + nm.b * .5)); if (vm > .01) {
          vec2 down = -g / max(length(g), .02); float along = dot(p, vec2(.83, .56)), plot = floor(along / 47. + (nm.g - .5) * 1.5), pf = fract(along / 47. + (nm.g - .5) * 1.5), ph = fract(sin(plot * 12.7) * 43.1), S = uVineP.y * (1. + .25 * ph), hh = h + ph * S * 1.7 + (nz.g - .5) * .5;
          float w = max(fwidth(h) / S, 1e-4), lod = max(0., log2(w * 5.5)), l0 = floor(lod), k0 = exp2(l0); vec2 A = vineStep(hh, S * k0, w / k0), B = vineStep(hh, S * k0 * 2., w / k0 * .5); float f = smoothstep(.2, .9, lod - l0), wall = mix(A.x, B.x, f), up = mix(A.y, B.y, f), near = smoothstep(.09, .02, w), farK = smoothstep(.6, 3.5, lod);
          float row = abs(fract(up * 4.) - .5) * 2., leafy = mix(.80, smoothstep(.96, .55, row + (texture2D(uNoise, p / 1.9).r - .5) * .5), near); vec3 vc = mix(cVine, cVineB, clamp(.18 + .75 * ph * nm.a + (nb.g - .5) * .9, 0., 1.)) * (.78 + .44 * texture2D(uNoise, p / 6.3).g) * (.90 + .22 * nz.b);
          Surf v = tint(flatS(p, 1.2, 2.), 2., vc, .45), e = tint(flatS(p, 1.6, 7.), 7., cVineS, .5), q = tint(flatS(vec2(along, h * 1.6), 2.1, 8.), 8., cVineW * (.80 + .36 * texture2D(uNoise, vec2(along / 7., h / 2.3)).r), .5); v.o *= mix(1., .62 + .38 * leafy, near); e = mixS(e, v, leafy);
          float stair = smoothstep(.013, .008, abs(pf - .5)) * smoothstep(700., 250., far) * step(.4, ph); wall = max(wall * mix(.96, .80, farK), stair * .85); q.o *= mix(1., .82, smoothstep(.0, .25, up)); s = mixS(s, mixS(e, q, wall), vm); s.r = mix(s.r, .86, vm);
          vec3 flat_ = normalize(mix(nW, vec3(0., 1., 0.), .30 * (1. - farK * .6))), face_ = normalize(vec3(down.x, .9, down.y)); n = normalize(mix(n, normalize(mix(flat_, face_, wall) + vec3(s.n.x, 0., s.n.y) * .35), vm)); rock *= 1. - vm; bfRock *= 1. - vm; bfGloss = mix(bfGloss, .12, vm); } } }`;
export const vineGround = (U) => (U.uVineM ? { key: '-vines', pars: PARS, late: LATE } : { key: '', pars: '', late: '' });
