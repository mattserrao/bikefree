// A braided gravel river drawn in the ground itself: grey shingle, streaked the way the water ran, and channels that shine with the sky. A scene asks with "braids" (js/world/toolbox/landscape/braid-plan.js lays them out).
// Drawn in the ground's own surface, so nothing floats, flickers or sinks at any distance. A route without braids has the ground's shader as before, to the letter. [denali treatment, 24 Dec 2026]
import * as THREE from '../../vendor/three.js';
import { GRAVEL_M, WATER_M, MOST } from '../world/toolbox/landscape/braid-plan.js';

const col = (h) => new THREE.Color(h);
/** b: planBraids()'s plan, with the scene's colours: { gravel, silt, water, deep } */
export function braidUniforms(b) {
  if (!b) return {}; const t = new THREE.DataTexture(b.data, b.w, b.h, THREE.RGBAFormat); t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.needsUpdate = true; const v = (a, d) => ({ value: Array.from({ length: MOST }, (_, i) => new THREE.Vector4(...(a[i] || d))) }), c = b.colors || {};
  return { uBraid: { value: t }, uBraidB: v(b.boxes, [1e7, 1e7, 1, 1]), uBraidU: v(b.uv, [0, 0, 0, 0]), cShingle: { value: col(c.gravel || '#a7a39b') }, cSilt: { value: col(c.silt || '#8a857c') }, cGlacier: { value: col(c.water || '#7f959a') }, cGlacierD: { value: col(c.deep || '#4f6b74') } };
}
const PARS = /* glsl */`uniform sampler2D uBraid; uniform vec4 uBraidB[${MOST}], uBraidU[${MOST}]; uniform vec3 cShingle, cSilt, cGlacier, cGlacierD;`;
/** After the land's own rock: s the surface, n its normal; p, far, nz, nm as in ground.js. */
const LATE = /* glsl */`
      for (int i = 0; i < ${MOST}; i++) { vec2 q = (p - uBraidB[i].xy) / uBraidB[i].zw; if (min(q.x, q.y) < .002 || max(q.x, q.y) > .998) continue; vec4 b = texture2D(uBraid, uBraidU[i].xy + q * uBraidU[i].zw); float px = max(fwidth(p.x), fwidth(p.y)), e = (b.r - .502) * ${GRAVEL_M.toFixed(1)} + (nz.g - .5) * 5. * (1. - smoothstep(4., 30., px)), g_ = smoothstep(-1.2 - px * .3, 1.6 + px * .3, e) * max(smoothstep(5.2, 7.5, road), smoothstep(-6., 4., (b.g - .502) * 24.)) * smoothstep(.62, .34, slm); if (b.r < .02) continue; { float wl = smoothstep(.05, .34, b.r) * (1. - g_) * smoothstep(6., 12., road) * .72; s.a = mix(s.a, vec3(.285, .205, .052) * (.62 + .76 * nz.r), wl); } if (g_ < .01) continue;      // (willow turned gold on the bars and along the banks)
        float d = (b.g - .502) * ${WATER_M.toFixed(1)} + (texture2D(uNoise, p / 3.1).r - .5) * .7 * (1. - smoothstep(.4, 3., px)), wet_ = smoothstep(-4.5, -.2, d), aa = max(.22, px * .55), wa = smoothstep(-aa, aa, d);
        // shingle: big stones close by, streaks of sand and dark fines along the flow, paler on the high dry bars
        Surf q1 = tint(flatS(p, 1.25, 3.), 3., mix(cSilt, cShingle, smoothstep(.30, .62, b.b * .7 + nm.r * .3)) * (.76 + .48 * nm.g), .35), q2 = tint(flatS(p, 5.3, 3.), 3., cShingle, .3); q1.a = mix(q1.a, sqrt(q1.a * q2.a), .5); float sw = texture2D(uNoise, p / 151. + b.b * .05).g; q1.a *= mix(.74, 1.16, smoothstep(.36, .62, sw * .6 + b.b * .4)); q1.a = mix(q1.a, q1.a * vec3(1.05, .97, .84), smoothstep(.5, .7, nb.g) * .7); q1.a *= mix(1., .58, wet_); q1.r = mix(q1.r, .42, wet_ * .7);
        // the water: milky over the shallows, blue-grey where it runs deep, broken white where it runs fast
        float an = b.a * 6.28318; vec2 fl = vec2(cos(an), sin(an)); vec2 fp = vec2(dot(p, fl), dot(p, vec2(-fl.y, fl.x))); vec4 r1 = texture2D(uNoise, vec2(fp.x / 9. - uTime * .16, fp.y / 3.6)), r2 = texture2D(uNoise, vec2(fp.x / 3.3 - uTime * .42, fp.y / 1.5)); float calm = 1. - smoothstep(.5, 5., px); vec3 wn = normalize(vec3((r1.r - .5) * .20 + (r2.g - .5) * .16 * calm, 1., (r1.a - .5) * .20 + (r2.a - .5) * .16 * calm));
        float fast = smoothstep(.56, .70, texture2D(uNoise, vec2(fp.x / 74., fp.y / 31.)).g) , white = fast * smoothstep(.52, .70, r2.r * .6 + r1.a * .4) * smoothstep(.3, 1.6, d); vec3 wc = mix(cGlacier, cGlacierD, smoothstep(1., 9., d) * .85); wc = mix(mix(q1.a * .8, wc, smoothstep(0., 2.2, d)), vec3(.62, .66, .67), white * .75);
        s = mixS(s, q1, g_); n = normalize(mix(n, bend(nW, s.n), g_ * .9)); rock *= 1. - g_; bfRock = mix(bfRock, .25, g_); wa *= g_; s.a = mix(s.a, wc, wa); s.r = mix(s.r, mix(.10, .5, white), wa); s.o = mix(s.o, 1., wa); n = normalize(mix(n, wn, wa)); bfGloss = mix(bfGloss, 1., wa); }`;
export const braidGround = (U) => (U.uBraid ? { key: '-braid', pars: PARS, late: LATE } : { key: '', pars: '', late: '' });
