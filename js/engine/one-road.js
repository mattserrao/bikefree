// One carriageway from kerb to kerb. The ridden road (ground.js makeRoad) and the lanes beside it (toolbox/roadside/avenue.js, dressed by adopt.js) used to be two asphalts with a seam between
// them; where a scene says "road": { "one": 1 } both ask this for their surface, by the same metres: s along the road, d across it, e to the nearest kerb. [pittsburgh, second polish, 22 Dec 2026]
//   damp asphalt: wheel tracks worn smooth and wet, a haze of salt between them, soft puddles, slush at the kerb · granite setts from kerb to kerb where a zone is cobbled · a stone sill across the
//   whole road where one gives way to the other. "damp" (0–1) in the same block. What the lights do on it: toolbox/city/street-light.js, which reads bfDampK (how wet) and bfDampN (its small slopes).
//   [kigali treatment, 25 Dec 2026] "settRough": 0–1 (0: not at all): setts laid by hand in red earth, their rows wandering, none quite level, some sunk
//   [paris, 23 Dec 2026] "summer": 1 (no salt, slush or frost) with "sett": [across, along] (the stones, m), "arch" (m: how far their rows bow between ribs 1.8 m apart, as Paris lays them), "wear" (the asphalt's tone);
//   "damp" may be [[metre, 0–1], …]: how wet the road is where the rider is, all of it at once (a lap that passes a street twice shows it dry by day and mirroring the lamps at dusk)
import * as THREE from '../../vendor/three.js';
import { G } from './lit.js';
import { rider } from '../world/toolbox/core/ride-spot.js';
import { inlayUniforms, inlayKey, inlayPars, inlayGLSL } from './road-inlay.js';

rider.eye = G.uCam;

const MAX = 6;
export const oneRoad = (scene) => !!scene?.road?.one;
/** The stretches laid in stone, as [from, to, tone], one that runs over the line in one piece (to > the lap's length). */
export function laid(scene, lap) {
  const Z = (scene.road?.zones || []).filter((q) => /cobble|brick/.test(q.surface)).map((q) => [q.fromM, Math.min(q.toM, lap), q.tone ?? 1]).sort((a, b) => a[0] - b[0]), a = Z[0], b = Z.at(-1);
  if (Z.length > 1 && a[0] <= .5 && b[1] >= lap - 1.5) { Z.shift(); b[1] = lap + a[1]; } return Z.slice(0, MAX);
}
let dampAt = 0, dampS = null;
export function wetness(scene) { const L = scene.road.damp, now = performance.now(); if (now - dampAt > 200 || dampS == null) { dampAt = now; const p = G.uRider.value, q = p.x || p.z ? rider.road?.(p.x, p.z) : null; if (q) dampS = q.s; } const s = dampS ?? L[0][0]; let i = 0; while (i < L.length && L[i][0] < s) i++; if (!i) return L[0][1]; if (i === L.length) return L.at(-1)[1]; const [a, u] = L[i - 1], [b, v] = L[i]; return u + (v - u) * (s - a) / (b - a || 1); }
export function oneUniforms(scene, lap) { if (scene.road.summer && rider.lap) lap = rider.lap;   // (the route's own list runs the lap twice: the stone goes on over the line)
  const Z = laid(scene, lap); return { uLaid: { value: Array.from({ length: MAX }, (_, i) => new THREE.Vector4(...(Z[i] || [-99, -98, 1]), 0)) }, uLap: { value: lap }, uDamp: Array.isArray(scene.road.damp) ? { get value() { return wetness(scene); } } : { value: scene.road.damp ?? 0 }, uDry: { value: scene.road.summer ? 1 : 0 }, uSett: { value: new THREE.Vector4(...(scene.road.sett || [.29, .185]), scene.road.arch || 0, scene.road.wear || 0) }, uSettR: { value: scene.road.settRough || 0 }, ...(scene.road.rubber && !scene.road.inlay ? { uRub: { value: rubberTexture(scene, lap) } } : {}), ...(scene.road.inlay ? inlayUniforms(scene, lap, scene.road.rubber ? rubberMap(scene.road.rubber, lap, 8192).data : null) : {}) }; }
const rubberKept = new WeakMap(), rubberTexture = (scene, lap) => { let t = rubberKept.get(scene.road.rubber); if (!t) { const m = rubberMap(scene.road.rubber, lap); t = new THREE.DataTexture(Uint16Array.from(m.data, (v) => THREE.DataUtils.toHalfFloat(v)), m.w, m.h, THREE.RGBAFormat, THREE.HalfFloatType); t.wrapS = THREE.RepeatWrapping; t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; rubberKept.set(scene.road.rubber, t); } return t; };
export const ONE_PARS = /* glsl */`uniform vec4 uLaid[${MAX}]; uniform float uLap, uDamp, uDry, uSettR; uniform vec4 uSett;
#ifndef BF_DAMP
#define BF_DAMP
float bfDampK = 0., bfPoolK = 0.; vec2 bfDampN = vec2(0.);
#endif
float oneTrack(float d){ float q = abs(mod(abs(d), 3.5) - 1.75); return exp(-pow((q - .80) / .30, 2.)) * (1. - smoothstep(6.6, 7.2, abs(d))); }
/** .x how far s lies in stone (m, below 0: outside), .y its tone */
vec2 oneStone(float s){ vec2 r = vec2(-1e3, 1.); for (int i = 0; i < ${MAX}; i++) { vec4 z = uLaid[i]; float a = min(s - z.x, z.y - s), b = min(s + uLap - z.x, z.y - s - uLap); a = max(a, b); if (a > r.x) r = vec2(a, z.z); } return r; }
/** p on the ground, s along, d across (m, right +), e to the kerb: colour, slope (x, z), roughness, shade, how wet */
void oneRoadAt(vec2 p, float s, float d, float e, float tone, out vec3 c, out vec2 n, out float r, out float o, out float wet, out float stone){
  tone = mix(tone, uSett.w, step(.01, uSett.w)); float px = length(fwidth(p)), rain = uLook.y; vec4 nz = texture2D(uNoise, p / 23.), nf = texture2D(uNoise, p / 5.3), nl = texture2D(uNoise, p / 71.), ns = texture2D(uNoise, p / 1.9); vec2 st = oneStone(s); stone = step(0., st.x);
  float sill = step(abs(st.x + .5), .5);   // (a metre of dressed granite just outside the stones, right across)
  float tr = oneTrack(d) * (.75 + .5 * nl.g), pool = smoothstep(.47, .68, nl.r * .52 + texture2D(uNoise, p / 37. + .3).r * .40 + nf.g * .08 + .05 * tr) * .9, slush = smoothstep(.95, .25, e + (nf.r - .5) * .9 + (nz.g - .5) * .7) * (1. - uDry);
  float damp = uDamp * mix(.72 + .28 * smoothstep(.35, .6, nl.g * .6 + nz.r * .4), 1., pool); damp = mix(damp, 1., rain);
  if (stone + sill < .5) {
    Surf a = flatS(p, 1.5, 4.); vec3 base = vec3(.0955, .0940, .0925) * tone, m = max(textureLod(uAlb, vec3(.5, .5, 4.), 12.).rgb, vec3(.06)); m *= m; float near = 1. - smoothstep(.012, .05, px);
    c = base * mix(vec3(1.), a.a / m, .62) * (.90 + .20 * nl.r); n = a.n.xy * .55 * (.35 + .65 * near); r = .86; o = mix(1., a.o, .6);
    c *= mix(1.04, .86, tr); n *= mix(1., .55, tr);
    c *= 1. - .16 * smoothstep(.63, .66, texture2D(uNoise, vec2(floor(s / 9.), floor(d / 3.5 + 9.)) * .137).r) * .6;   // (a trench filled in now and then)
    float salt = smoothstep(.36, .66, nz.r * .5 + nl.g * .4 + ns.r * .1) * (1. - tr) * (1. - .75 * pool) * (1. - rain) * (1. - uDry); c = mix(c, vec3(.26, .265, .275), salt * .15);
    damp *= 1. - .45 * salt; bfPoolK = damp * pool; /*rubber*/ c *= mix(1., .60, damp); r = mix(r, .40, damp * (.8 + .2 * tr)); r = mix(r, .16, damp * pool); n *= 1. - .82 * damp * pool;
  } else if (sill > .5) {
    float k = (d + 40.) / 1.35, j = abs(fract(k) - .5) * 1.35, w = fwidth(k) * 1.35 + .004, y = st.x + .5, jy = .5 - abs(y); float gap = max(smoothstep(.675 - .012 - w, .675 - .006 + w * .3, j), smoothstep(.03 + fwidth(y), .012, jy)); vec4 h = texture2D(uNoise, vec2(floor(k) * .137, .31));
    c = vec3(.34, .335, .33) * (.88 + .24 * h.r) * (.92 + .16 * ns.g); c = mix(c, vec3(.05), gap * .75); n = (ns.rg - .5) * .10; r = mix(.72, .36, damp); c *= mix(1., .78, damp); o = 1. - .4 * gap; damp *= .8; tr = 0.;
  } else {
    // granite setts laid across the street, each a little rounded, frost in the joints
    float bow = fract(d / 1.8) * 2. - 1.; s += uSett.z * bow * bow + uDry * ((nz.r - .5) * .22 + (nl.g - .5) * .6); float L = uLap / floor(uLap / uSett.y + .5), v = s / L, small = uSett.y / .185, row = floor(v), h1 = fract(sin(mod(row, 977.) * 12.9898) * 43758.5453), u = d / uSett.x + h1 * 3.7, col = floor(u); vec2 f = vec2(fract(u) - .5, fract(v) - .5) * vec2(uSett.x, L), q = vec2(uSett.x * .5, L * .5) - abs(f); float jt = min(q.x, q.y), w = max(px * .8, .002);
    vec4 h = texture2D(uNoise, vec2(col * .0713 + .21, mod(row, 977.) * .0617 + .4)); jt -= max(uSettR, 0.) * (.004 + .022 * h.a * h.b); float far = smoothstep(.035 * small, mix(.16, .15, uDry) * small, px), joint = (1. - smoothstep(.006, .016 + w, jt)) * (1. - far); vec3 g = mix(vec3(.150, .148, .150), vec3(.205, .185, .165), step(.62, h.g) * .8) * (.74 + .55 * h.r) * (.93 + .14 * ns.r) * st.y; if (uDry > .5) g = mix(mix(vec3(.205, .196, .185), vec3(.165, .163, .168), step(.55, h.g)), vec3(.240, .208, .178), step(.80, h.g)) * (.78 + .46 * h.r) * (.93 + .14 * ns.r) * st.y;
    vec3 mean = mix(vec3(.150, .145, .142), vec3(.176, .167, .157) * (1.03 - .16 * smoothstep(.70, 1., abs(bow)) * (1. - smoothstep(.15, .7, px))), uDry) * st.y; if (uDry > .5) mean *= .70 + .38 * ns.r + .24 * nf.b; c = mix(g, mean, far); c = mix(c, mix(vec3(.045, .045, .05), vec3(.34, .36, .41), smoothstep(.45, .62, nz.b * .6 + ns.b * .4) * (1. - uDry)), joint * mix(.85, .52, uDry)); c *= .94 + .12 * nl.r;
    vec2 dome = -sign(f) * smoothstep(.055, .0, q) * mix(.34, .26, uDry); n = (dome + (h.ba - .5) * .16) * (1. - far);   // (d, s) for now
    n *= 1. + .6 * min(uSettR, 0.);   // ([guanajuato] settRough below 0: worn flat; every joint across the road caught a low sun as a bright line)
    if (uSettR > 0.) { /* rough setts in red earth: no two level, some sunk, soil in the joints */ float sunk = smoothstep(.66, .74, h.r) * (1. - far); c = mix(c, vec3(.105, .058, .040) * (.7 + .6 * ns.r), min(1., joint * 1.2) * .70 * uSettR); c *= mix(vec3(1.), .80 + .44 * vec3(h.g, h.g * .97, h.g * .94), uSettR * (1. - far)); c *= 1. - uSettR * (.38 * sunk + .20 * smoothstep(.45, .8, nz.g)); n = (n * (1. + .9 * uSettR) + (h.ab - .5) * .34 * uSettR * (1. - far)); }
    r = .74; o = 1. - .45 * joint; damp = uDamp * mix(.62, 1., pool); damp = mix(damp, 1., rain); c *= mix(1., .74, damp); r = mix(r, .32, damp); n *= 1. - .3 * damp;
  }
  // what the plough left: grey slush along the kerb, white where it meets the bank
  slush *= 1. - rain * .5; vec3 sl = mix(vec3(.235, .245, .27), vec3(.60, .64, .72), smoothstep(.42, .10, e + (ns.g - .5) * .3 + (nz.r - .5) * .3)) * (.9 + .2 * ns.r); c = mix(c, sl, slush * .92); n = mix(n, (ns.rg - .5) * .35, slush); r = mix(r, .55, slush); damp *= 1. - .85 * slush; wet = damp;
}`;
/** The stone's own slopes are across and along the road; f: the road's heading here (x, z). */
export const ONE_TURN = 'vec2 oneTurn(vec2 n, vec2 f){ return vec2(-f.y, f.x) * n.x + f * n.y; }';
/** The lanes beside: in place of adopt.js AVENUE's asphalt (vRd: s, d, to the kerb). */
export const ONE_LANE = /* glsl */`{ vec3 c1; vec2 n1; float r1, o1, w1, k1; vec2 f1 = normalize(vec2(dFdx(vRd.x) * dFdy(vW.z) - dFdy(vRd.x) * dFdx(vW.z), dFdy(vRd.x) * dFdx(vW.x) - dFdx(vRd.x) * dFdy(vW.x)) * sign(dFdx(vW.x) * dFdy(vW.z) - dFdy(vW.x) * dFdx(vW.z)) + 1e-9);
  oneRoadAt(vW.xz, vRd.x, vRd.y, vRd.z, 1.3, c1, n1, r1, o1, w1, k1); if (k1 > .5) n1 = oneTurn(n1, f1); diffuseColor.rgb = c1; ao *= o1; bfGn = vec3(n1.x, 0., n1.y); avRough = r1; bfDampK = w1; bfDampN = n1; bfGloss = .5 + .5 * w1; }`;
/** [london treatment, 23 Dec 2026] "colour": [[from, to, "#hex", [x, z, r]?], …]: asphalt of another colour from kerb to kerb (a ceremonial avenue's red), if given only within r metres of x, z in the ride's own frame: a side street counts its metres in its own way. Only a scene that asks has it in its shader; the key keeps the two apart. */
const own = (scene) => scene?.road?.colour || [];
/** [santorini treatment, 25 Dec 2026] "marble": 1 — the stretches laid in stone are a village lane of broad uneven slabs of pale marble with whitewashed joints, worn a little smooth, 2: left rough, for a road that runs at a low sun [olympus treatment] (in place of setts; a tone of 1.8 is the marble as it is: the phones' plain cobbles are dark without it). */
const SETT_END = 'c *= .94 + .12 * nl.r;\n', MARBLE = /* glsl */`c *= .94 + .12 * nl.r;
    vec2 mN; { vec2 mp = vec2(d, s) / vec2(.50, .62), m0 = floor(mp); float m1 = 9., m2 = 9.; vec2 mi = m0; for (int j = -1; j < 2; j++) for (int i = -1; i < 2; i++) { vec2 g = m0 + vec2(float(i), float(j)), a = mod(g, 211.), k = textureLod(uNoise, vec2(a.x * .1371 + a.y * .0719, a.y * .1733 + a.x * .0533), 0.).rg; float l = distance(mp, g + .5 + (clamp(k * 1.7 - .35, 0., 1.) - .5) * .62); if (l < m1) { m2 = m1; m1 = l; mi = g; } else m2 = min(m2, l); }
      vec2 a = mod(mi, 193.); vec4 mh = textureLod(uNoise, vec2(a.x * .0913 + .3, a.y * .1117 + a.x * .037), 0.); float far2 = smoothstep(.05, .22, px), jw = (1. - smoothstep(.050, .085 + px, m2 - m1)); vec3 slab = mix(vec3(.375, .350, .312), vec3(.470, .435, .385), smoothstep(.3, .7, mh.r)); slab = mix(slab, vec3(.330, .318, .305), step(.62, mh.g) * .7) * (.90 + .20 * ns.r); slab *= 1. - .10 * smoothstep(.5, .8, texture2D(uNoise, p / 1.1 + mh.rg).b);
      c = mix(mix(slab, vec3(.70, .68, .64) * (.9 + .16 * ns.g), jw * .88), vec3(.455, .428, .388), far2) * st.y * .55; n = (mh.ba - .5) * .09 * (1. - far2) + (ns.rg - .5) * .05; joint = jw * .3; mN = n; }
`;
/** [olympus treatment, 26 Dec 2026] "ashlar": a metre — with "marble", the lane from there on is laid in great fitted slabs of white marble, thin dark joints between them, and a line of gold let in along either side. */
const ASHLAR = (from) => /* glsl */`if (s > ${from.toFixed(1)}) { float aw = 1.46, al = 2.1, row = floor(s / al), sh = mod(row, 2.) * .5, u = d / aw + sh, col = floor(u); vec2 af = vec2(fract(u) - .5, fract(s / al) - .5) * vec2(aw, al), aq = vec2(aw, al) * .5 - abs(af); float jt = min(aq.x, aq.y), jl = 1. - smoothstep(.008, .018 + px * 1.2, jt); vec4 ah = textureLod(uNoise, vec2(mod(row, 193.) * .0913 + col * .137, mod(row, 211.) * .1117 + .3), 0.); float vein = smoothstep(.035, .0, abs(texture2D(uNoise, p.yx / 3.7 + ah.rg * 3.).g - .5)) * smoothstep(.45, .7, nf.b);
      vec3 am = vec3(.66, .63, .585) * (.88 + .24 * ah.r) * (.96 + .08 * ns.r); am = mix(am, vec3(.44, .42, .42), vein * .30); am = mix(am, vec3(.29, .26, .22), jl * .75 * (1. - smoothstep(.10, .5, px))); float ag = abs(abs(d) - 2.55); am = mix(am, vec3(.72, .47, .13), 1. - smoothstep(.050, .058 + px, ag)); c = am * st.y * .55; n = (ah.ba - .5) * .02 + (ns.rg - .5) * .02; joint = jl * .2; mN = n; }
`;
/** [roubaix treatment, 25 Dec 2026] "pave": 0–1 — the stretches laid in setts are an old farm road of them: two worn wheel ruts, mud and grass along the crown and the edges, lumps that still show from afar, and where it is damp standing water with a soft shore. */
const PAVE = (k) => /* glsl */`c *= .94 + .12 * nl.r;
    float pvPool; { float K = ${k.toFixed(2)}, ad = abs(d), rut = exp(-pow((ad - 1.05) / .46, 2.)), crown = exp(-pow(d / .40, 2.)), side2 = smoothstep(1.75, 2.9, ad), lum = texture2D(uNoise, vec2(d, s * .62) / 1.15).g, lum2 = texture2D(uNoise, vec2(d * .55, s * .36)).r, dirt = smoothstep(.44, .60, nf.r * .42 + lum * .33 + ns.b * .25 + .10 * crown + .14 * side2 - .03) * clamp(crown * .85 + side2 * .95 + .12, 0., 1.), grass = smoothstep(.52, .62, nz.b * .5 + ns.g * .5) * max(crown * .8, smoothstep(2.3, 3.1, ad));
      c *= mix(1., .58 + .84 * lum2, far * .85 * K) * mix(1., .74 + .52 * lum, (.35 + .65 * far) * K); c *= 1. - .24 * rut * K; c = mix(c, vec3(.150, .112, .074) * (.75 + .5 * ns.r), dirt * .80 * K); c = mix(c, vec3(.085, .108, .038) * (.7 + .6 * lum), grass * .55 * K);
      pvPool = K * smoothstep(.30, .55, uDamp) * smoothstep(.560, .600, texture2D(uNoise, p / 9.1 + .37).g * .52 + nz.r * .30 + nf.b * .12 + ns.r * .06 + .035 * rut - .05 * crown); c = mix(c, vec3(.040, .036, .030), pvPool * .80); }
`;
export const oneKey = (scene) => inlayKey(scene) + (scene?.road?.rubber ? '-rubber' : '') + (scene?.road?.marble ? `-marble${scene.road.marble > 1 ? 'matt' : ''}${scene.road.ashlar ? `-ashlar${scene.road.ashlar}` : ''}` : '') + (scene?.road?.pave ? `-pave${scene.road.pave}` : '') + coloured(scene);
const coloured = (scene) => own(scene).length ? `-c${JSON.stringify(own(scene)).replace(/[^\w]/g, '')}` : '';
/** [monaco polish, 28 Dec 2026] "rubber": { "marks": [[from, to, where it begins (m right of the middle), where it ends, how black 0–1], …], "line": [[metre, m right of the middle, how dark 0–1], …] } — a race course's asphalt: pairs of black tyre marks that swell and run out, and the line everybody takes, polished and dark. Part of the road itself, so that it lies under the wet and mirrors as the rest does. At most three marks side by side at one metre. */
export function rubberMap(R, lap, W = Math.min(4096, Math.ceil(lap))) {
  const a = new Float32Array(W * 2 * 4), at = (i) => (i + .5) / W * lap, L = R.line || [], free = [[], [], []];
  for (const [s0, s1, d0, d1, k = .7] of [...(R.marks || [])].sort((p, q) => p[0] - q[0])) { const n = free.findIndex((f) => !f.length || f.at(-1) < s0 - 4); if (n < 0) continue; free[n].push(s1); for (let i = 0; i < W; i++) { const s = at(i); if (s < s0 - 2 || s > s1 + 2) continue; const t = Math.max(0, Math.min(1, (s - s0) / (s1 - s0))), o = (n < 2 ? i * 4 + n * 2 : (W + i) * 4); a[o] = d0 + (d1 - d0) * t * t; a[o + 1] = s < s0 || s > s1 ? 0 : k * Math.min(1, Math.sin(Math.PI * Math.min(1, .02 + t)) * 1.7); } }
  for (let i = 0; i < W && L.length > 1; i++) { const s = at(i); let j = 0; while (j < L.length - 2 && s >= L[j + 1][0]) j++; const p = L[j], q = L[j + 1], t = Math.max(0, Math.min(1, (s - p[0]) / (q[0] - p[0] || 1))), e = t * t * (3 - 2 * t), o = (W + i) * 4 + 2; a[o] = p[1] + (q[1] - p[1]) * e; a[o + 1] = p[2] + (q[2] - p[2]) * e; }
  return { data: a, w: W, h: 2 };
}
const RUB_PARS = `uniform sampler2D uRub; float rubAt(float d, vec2 m, float w){ float g = abs(abs(d - m.x) - .62); return m.y * (1. - smoothstep(.055 + w * .2, .125 + w, g)); }\n`, RUB_READ = 'vec4 ra = texture2D(uRub, vec2(s / uLap, .25)), rb = texture2D(uRub, vec2(s / uLap, .75));', RUB = `{ ${RUB_READ} float w = min(px, .3), k = max(max(rubAt(d, ra.xy, w), rubAt(d, ra.zw, w)), rubAt(d, rb.xy, w)) * (.62 + .5 * ns.r) * (.7 + .5 * nf.g), ln = rb.w * exp(-pow((d - rb.z) / 1.25, 2.)) * (.75 + .5 * nl.g); c *= 1. - .62 * min(1., k); c *= 1. - .34 * ln; r = mix(r, r * .82, min(1., ln + k * .6)); n *= 1. - .35 * min(1., ln + k); }`;
export function onePars(scene) {
  if (scene?.road?.inlay) { const p = onePars({ road: { ...scene.road, inlay: null } }), a = '  // what the plough left: grey slush', b = 'float oneTrack(float d){'; if (!p.includes(a) || !p.includes(b)) throw new Error('one-road: the plough\'s line has moved'); return (scene.road.rubber ? p.replace('uniform sampler2D uRub; ', '').replace(RUB_READ, 'vec4 ra, rb; rubT(s, ra, rb);') : p).replace(a, inlayGLSL(scene) + a).replace(b, inlayPars(scene) + b); }      // [chicago polish] rails, slabs, bands and words (road-inlay.js)
  if (scene?.road?.rubber) { const p = onePars({ road: { ...scene.road, rubber: null } }), a = '/*rubber*/', b = 'float oneTrack(float d){'; if (!p.includes(a) || !p.includes(b)) throw new Error('one-road: the damp line has moved'); return p.replace(a, RUB).replace(b, RUB_PARS + b); }
  if (scene?.road?.marble) { if (!ONE_PARS.includes(SETT_END)) throw new Error('one-road: the setts have moved'); return ONE_PARS.replace(SETT_END, MARBLE + (scene.road.ashlar ? ASHLAR(scene.road.ashlar) : '')).replace('r = .74; o = 1.', `n = mN; r = ${scene.road.marble > 1 ? '.68' : '.50'}; o = 1.`); }
  if (scene?.road?.pave) { const end = 'n *= 1. - .3 * damp;'; if (!ONE_PARS.includes(SETT_END) || !ONE_PARS.includes(end)) throw new Error('one-road: the setts have moved'); return onePars({ road: { colour: own(scene) } }).replace(SETT_END, PAVE(scene.road.pave)).replace(end, `${end} r = mix(r, .045, pvPool); n *= 1. - .97 * pvPool; o = mix(o, 1., pvPool); damp = max(damp, pvPool);`); }
  if (!own(scene).length) return ONE_PARS; const v = (h) => new THREE.Color(h).toArray().map((q) => q.toFixed(4)).join(', '), at = 'c = base * mix(vec3(1.), a.a / m, .62)'; if (!ONE_PARS.includes(at)) throw new Error('one-road: the asphalt line has moved');
  return ONE_PARS.replace(at, `${own(scene).map(([a, b, h, q]) => `base = mix(base, vec3(${v(h)}) * tone, step(${a.toFixed(1)}, s) * step(s, ${b.toFixed(1)})${q ? ` * step(distance(p, vec2(${q[0].toFixed(1)}, ${q[1].toFixed(1)})), ${q[2].toFixed(1)})` : ''});`).join(' ')} ${at}`);
}
