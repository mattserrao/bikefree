// The frame pipeline (visual rework, 6 Dec 2026): one quality post stack for every map, paid for by what the rework
// removed (the 8-bit "plain" path, MSAA on the scene, the planar water reflection, screen-space reflections, motion
// blur, cartoon ink, FXAA, the Ultra tier). The goal is a better picture, not a cheaper one: the time saved is spent here.
//
//   scene ─▶ HDR target (half float, no MSAA: TAA does the anti-aliasing; depth as a float texture, read directly)
//     │
//     ├─▶ GTAO + contact shadows   one pass (half size on Balanced, full on High): R ambient visibility, G sun visibility
//     │                            from a short screen-space ray toward the sun, B view depth (for the upsample)
//     ├─▶ sun shafts               two quarter-size radial passes, only when the sun is near the frame
//     ▼
//   resolve (full size): AO and contact shadows applied (depth-aware upsample), the air (height fog + aerial perspective
//     │                  with sun in-scattering), the shafts added
//     ▼
//   TAA: sub-pixel jittered camera, history reprojected through the depth, Catmull-Rom history read, YCoCg variance
//     │  clipping (no ghosts), more of this frame within ~8 m (the rider moves with the camera)
//     ▼
//   bloom: energy-conserving mip chain (13-tap down with a Karis average on the first level, tent up), mixed in, not added
//     ▼
//   finish (to the screen): sharpening matched to the TAA, corner-only colour fringing, bloom, the sun's halo, exposure
//     (map exposure × slow auto-exposure), vignette, Neutral tone mapping, the map's 3D LUT grade, film grain, dither
//
// Each map's look is data (grade presets below, a map's own "grade" block on top), not code.
import { HASH_GLSL } from '../materials/glsl-noise.js';   // [Long Valley visual pass] (the cloud shadows' value noise)
import * as THREE from '../../../../vendor/three.js';
import { ATMO_GLSL } from './atmosphere-model.js';

/** Per tier: AO resolution and taps, contact-shadow steps, shaft taps, bloom levels. Phone ('low') draws no post. */
export const POST_TIERS = {
  balanced: { aoScale: .25, aoSlices: 2, aoSteps: 4, contactSteps: 6, shaftTaps: 16, bloomLevels: 5, dofTaps: 12, dofRadius: 5 },
  high: { aoScale: .5, aoSlices: 2, aoSteps: 6, contactSteps: 10, shaftTaps: 24, bloomLevels: 4, dofTaps: 20, dofRadius: 6 },
};
/** Kept for the worlds' old call sites: the finish pass's sharpening strength. */
export const SHARPEN = .28;
/** [user 7 Dec] depth of field: soft from `start` m, fully by `full` m (a grade's dof / dofStart / dofFull override; dof 0 = off). */
export const DOF = { start: 150, full: 1200 };
/** The grades' vignette, now applied after the tone mapping (where it shows): scaled to stay slight, ~12–17 % at the corners. */
export const VIGNETTE_K = .6;

// ---------------------------------------------------------------------------------------------------------------------
// The grade: a 32³ LUT built from a few numbers, applied after the tone mapping (display space)

/** The grade presets by time of day; a map's "grade" block is laid over its time's preset. */
export const GRADES = {   // ([user 7 Dec, from the tuner] exposure 1.25, saturation 1.1, vignette 0.5 by day; night in the same proportion)
  midday: { exposure: 1.25, temperature: 0, tint: 0, contrast: 1.09, saturation: 1.1, lift: [0, 0, 0], gamma: 1, gain: [1, 1, 1], shadows: [.5, .5, .52], highlights: [.52, .51, .49], split: .25, bloom: .045, grain: .022, fringe: .0018, vignette: .5 },
  morning: { exposure: 1.25, temperature: .06, tint: 0, contrast: 1.05, saturation: 1.1, lift: [0, .003, .01], gamma: 1, gain: [1.02, 1, .97], shadows: [.47, .5, .56], highlights: [.56, .51, .45], split: .4, bloom: .055, grain: .024, fringe: .0018, vignette: .5 },
  afternoon: { exposure: 1.25, temperature: .03, tint: 0, contrast: 1.09, saturation: 1.1, lift: [0, 0, .004], gamma: 1, gain: [1.01, 1, .98], shadows: [.48, .5, .54], highlights: [.54, .51, .47], split: .3, bloom: .05, grain: .022, fringe: .0018, vignette: .5 },
  golden: { exposure: 1.25, temperature: .05, tint: 0, contrast: 1.1, saturation: 1.1, lift: [0, 0, .01], gamma: .99, gain: [1.02, 1, .97], shadows: [.46, .49, .56], highlights: [.56, .51, .45], split: .4, bloom: .065, grain: .026, fringe: .002, vignette: .5 },
  night: { exposure: 1.375, temperature: -.12, tint: 0, contrast: 1.04, saturation: 0.952, lift: [0, .004, .014], gamma: 1.04, gain: [.97, 1, 1.05], shadows: [.44, .49, .6], highlights: [.56, .52, .46], split: .5, bloom: .09, grain: .03, fringe: .0018, vignette: .5 },
};
/** The grade for a time of day with a map's overrides. */
export function gradeFor(time = 'midday', over = null) {
  const g = { ...(GRADES[time] || GRADES[time === 'evening' ? 'golden' : 'midday']) };
  if (over) Object.assign(g, over);
  return g;
}

const lut01 = (x) => Math.min(1, Math.max(0, x));
/** A 32³ RGBA8 LUT for a grade (display-space in, display-space out). Exported for the tests and the gallery. */
export function buildGradeLUT(g, N = 32) {
  const data = new Uint8Array(N * N * N * 4);
  const wb = [1 + g.temperature * .5 + g.tint * .1, 1 - g.tint * .3, 1 - g.temperature * .5 + g.tint * .1];
  const L = (c) => .2126 * c[0] + .7152 * c[1] + .0722 * c[2];
  let i = 0;
  for (let b = 0; b < N; b++) for (let gg = 0; gg < N; gg++) for (let r = 0; r < N; r++) {
    let c = [r / (N - 1), gg / (N - 1), b / (N - 1)];
    // white balance in (roughly) linear light, back to display
    c = c.map((v, k) => Math.pow(Math.pow(v, 2.2) * wb[k], 1 / 2.2));
    // lift / gamma / gain (ASC CDL-like)
    c = c.map((v, k) => Math.pow(Math.max(0, v * g.gain[k] + g.lift[k] * (1 - v)), 1 / g.gamma));
    // contrast: an S round mid-grey that keeps black and white where they are
    c = c.map((v) => { const x = lut01(v), s = x < .5 ? .5 * Math.pow(2 * x, g.contrast) : 1 - .5 * Math.pow(2 * (1 - x), g.contrast); return s; });
    // saturation
    const l = L(c);
    c = c.map((v) => l + (v - l) * g.saturation);
    // split toning: shadows and highlights pushed toward their tints, weighted by luminance
    const ws = Math.pow(1 - l, 2) * g.split, wh = Math.pow(l, 2) * g.split;
    c = c.map((v, k) => v + (g.shadows[k] - .5) * ws * .35 + (g.highlights[k] - .5) * wh * .35);
    data[i++] = Math.round(lut01(c[0]) * 255); data[i++] = Math.round(lut01(c[1]) * 255); data[i++] = Math.round(lut01(c[2]) * 255); data[i++] = 255;
  }
  const t = new THREE.Data3DTexture(data, N, N, N);
  t.format = THREE.RGBAFormat; t.type = THREE.UnsignedByteType;
  t.minFilter = t.magFilter = THREE.LinearFilter; t.wrapS = t.wrapT = t.wrapR = THREE.ClampToEdgeWrapping;
  t.unpackAlignment = 1; t.needsUpdate = true;
  return t;
}

// ---------------------------------------------------------------------------------------------------------------------
// Shared GLSL

// A pixel's view depth (metres in front of the camera) and view position, from the scene's depth texture
const depthChunk = /* glsl */`
  #include <packing>
  uniform sampler2D tDepth; uniform vec2 uNearFar; uniform mat4 uProj, uInvProj; uniform vec2 uTexel;
  float viewZ(vec2 uv) {
    float d = texture2D(tDepth, uv).x;
    #ifdef USE_LOGARITHMIC_DEPTH_BUFFER
      return exp2(d * log2(uNearFar.y + 1.)) - 1.;
    #else
      return -perspectiveDepthToViewZ(d, uNearFar.x, uNearFar.y);
    #endif
  }
  bool isSky(vec2 uv) { return texture2D(tDepth, uv).x >= .99999; }
  vec3 viewPos(vec2 uv, float z) {
    vec4 v = uInvProj * vec4(uv * 2. - 1., 1., 1.); v.xyz /= v.w;
    return v.xyz * (z / max(-v.z, 1e-6));
  }
  vec2 toUv(vec3 p) { vec4 c = uProj * vec4(p, 1.); return c.xy / c.w * .5 + .5; }
  float ign(vec2 p) { return fract(52.9829189 * fract(dot(p, vec2(.06711056, .00583715)))); }`;

const quadVertex = /* glsl */`
  varying vec2 vUv;
  void main() { vUv = position.xy * .5 + .5; gl_Position = vec4(position.xy, 0., 1.); }`;

// GTAO (Jimenez et al. 2016, "Practical Real-Time Strategies for Accurate Indirect Occlusion"): per pixel, a few slices
// through the hemisphere round the view vector; in each, the highest horizon on either side found by marching the depth,
// and the visible arc integrated against the normal projected into the slice. Rotation and step offsets change every
// frame (interleaved gradient noise), so the TAA averages them into a clean result.
// Contact shadows: a short ray from the pixel toward the sun through the depth buffer — the small shadows the shadow map
// is too coarse for (under a kerb's lip, a bench's legs, a wheel on the road, the rider on the tarmac).
const aoFrag = /* glsl */`
  ${depthChunk}
  uniform vec4 uAO;        // strength, radius (m), max radius (px), fade end (m)
  uniform vec4 uContact;   // strength, length (m), thickness (m), fade end (m)
  uniform vec3 uSunV;      // the sun's direction in view space
  uniform float uFrame, uFocalPx;
  varying vec2 vUv;
  #define PI 3.14159265
  #define HALF_PI 1.5707963
  float fastAcos(float x) { float a = abs(x); float r = (-.156583 * a + HALF_PI) * sqrt(1. - a); return x >= 0. ? r : PI - r; }
  vec3 normalAt(vec2 uv, vec3 P) {
    vec3 pr = viewPos(uv + vec2(uTexel.x, 0.), viewZ(uv + vec2(uTexel.x, 0.))), pl = viewPos(uv - vec2(uTexel.x, 0.), viewZ(uv - vec2(uTexel.x, 0.)));
    vec3 pu = viewPos(uv + vec2(0., uTexel.y), viewZ(uv + vec2(0., uTexel.y))), pd = viewPos(uv - vec2(0., uTexel.y), viewZ(uv - vec2(0., uTexel.y)));
    vec3 dx = abs(pr.z - P.z) < abs(P.z - pl.z) ? pr - P : P - pl;
    vec3 dy = abs(pu.z - P.z) < abs(P.z - pd.z) ? pu - P : P - pd;
    vec3 n = normalize(cross(dx, dy));
    return dot(n, -P) < 0. ? -n : n;
  }
  void main() {
    // (at a full-size texel's centre: the depth is read nearest, and a read on a texel boundary picked either row — the
    //  stored depth and the shade then disagreed at a grazing angle: bands across the road in the upsample)
    vec2 uv = (floor(vUv / uTexel - .5) + .5) * uTexel;
    float z = viewZ(uv);
    if (isSky(uv) || z > uAO.w) { gl_FragColor = vec4(1., 1., z, 1.); return; }
    vec3 P = viewPos(uv, z), V = normalize(-P), N = normalAt(uv, P);
    float n0 = ign(gl_FragCoord.xy + uFrame * vec2(5.588, 9.231)), n1 = ign(gl_FragCoord.xy * 1.37 + uFrame * vec2(2.17, 7.13));
    // --- GTAO
    float vis = 1.;
    float rPx = min(uAO.y * uFocalPx / max(z, .1), uAO.z);
    if (uAO.x > 0. && rPx > 1.5) {
      float acc = 0.;
      for (int s = 0; s < AO_SLICES; s++) {
        float phi = (float(s) + n0) * PI / float(AO_SLICES);
        vec2 d2 = vec2(cos(phi), sin(phi));
        vec3 dirV = vec3(d2, 0.);
        vec3 axis = normalize(cross(dirV, V));
        vec3 pn = N - axis * dot(N, axis);
        float pl = length(pn) + 1e-4;
        vec3 ortho = dirV - V * dot(dirV, V);
        float n = sign(dot(ortho, pn)) * fastAcos(clamp(dot(pn, V) / pl, -1., 1.));
        float hc0 = -1., hc1 = -1.;
        for (int j = 0; j < AO_STEPS; j++) {
          float t = (float(j) + n1) / float(AO_STEPS); t = t * t * rPx + 1.;
          vec2 o = d2 * t * uTexel;
          vec3 s0 = viewPos(uv + o, viewZ(uv + o)) - P, s1 = viewPos(uv - o, viewZ(uv - o)) - P;
          float l0 = length(s0), l1 = length(s1);
          float f0 = clamp(1. - l0 * l0 / (uAO.y * uAO.y), 0., 1.), f1 = clamp(1. - l1 * l1 / (uAO.y * uAO.y), 0., 1.);
          hc0 = max(hc0, mix(-1., dot(s0, V) / max(l0, 1e-4), f0));
          hc1 = max(hc1, mix(-1., dot(s1, V) / max(l1, 1e-4), f1));
        }
        float h0 = n + max(-fastAcos(hc1) - n, -HALF_PI), h1 = n + min(fastAcos(hc0) - n, HALF_PI);
        float sn = sin(n), cn = cos(n);
        acc += pl * .25 * ((-cos(2. * h0 - n) + cn + 2. * h0 * sn) + (-cos(2. * h1 - n) + cn + 2. * h1 * sn));
      }
      vis = clamp(acc / float(AO_SLICES), 0., 1.);
      vis = mix(1., vis, uAO.x * (1. - smoothstep(uAO.w * .6, uAO.w, z)));
    }
    // --- contact shadow
    float sun = 1.;
    if (uContact.x > 0. && z < uContact.w && dot(N, uSunV) > .05) {
      float len = uContact.y * mix(1., 3., smoothstep(8., uContact.w, z));
      vec3 o = P + N * (.01 + z * .0015);
      float occ = 0.;
      for (int i = 1; i <= CONTACT_STEPS; i++) {
        vec3 q = o + uSunV * len * (float(i) - n1) / float(CONTACT_STEPS);
        vec2 uq = toUv(q);
        if (uq.x < 0. || uq.y < 0. || uq.x > 1. || uq.y > 1.) break;
        float dz = -q.z - viewZ(uq), th = uContact.z * (1. + z * .02);
        // ([7 Dec] user: "grasses and shrubs have black sparkle", "windows and shutters … also have the black sparkle") an
        // occluder within a few cm of the surface — a shutter on its wall, a blade on the turf, a casing round a window —
        // is the surface's own relief, not a thing standing in the sun's way: its speckle under the ray's jitter read as
        // black sparkle. Only an occluder a hand's breadth clear shadows.
        if (dz > .06 && dz < th) { occ = max(occ, (1. - float(i - 1) / float(CONTACT_STEPS) * .6) * smoothstep(.06, .16, dz) * (1. - smoothstep(th * .6, th, dz))); }
      }
      sun = max(.35, 1. - occ * uContact.x * (1. - smoothstep(uContact.w * .6, uContact.w, z)));   // ([7 Dec] never black: the sky still lights a contact shadow)
    }
    // [fidelity2] ambient occlusion only dims the ambient light: on a face lit by the sun (facing it, not in contact
    // shadow) most of its light is direct, so the occlusion there is weaker — the sun's share from N·L and the contact
    // shadow, the sky's from the rest (a forward renderer's stand-in for applying GTAO to the indirect term alone)
    float direct = clamp(dot(N, uSunV), 0., 1.) * sun * uAO.x;
    vis = mix(vis, 1., direct * .55);
    gl_FragColor = vec4(vis, sun, z, 1.);
  }`;

// The resolve: AO and contact shadows applied, the air, the shafts
const resolveFrag = /* glsl */`
  ${depthChunk}
  uniform sampler2D tScene, tAO, tShaft; uniform vec2 uAOTexel; uniform float uAOOn, uShaft;
  uniform vec4 uAtmo;        // density (1/m), height falloff (1/m), base height (m), strength (0: off)
  uniform vec2 uAtmoFar;     // the air gives way to the sky dome's own haze from x to y metres (0: off)
  uniform vec3 uSunDirW, uSunCol, uHaze, uCamPos; uniform mat4 uCamWorld;
  uniform vec3 uShadeTint;   // the colour a contact shadow darkens toward (the sky's light, not black)
  // [sky and atmosphere, 8 Dec] the atmosphere model's aerial perspective (atmosphere-model.js: rgb in-scatter, a
  // transmittance, by azimuth from the sun, elevation and √distance) and the valley mist (valley-mist.js)
  uniform highp sampler3D tAP; uniform float uAPOn; uniform vec2 uAP;   // uAP: the scale (the sun's intensity), the table's reach (m)
  uniform sampler2D tValley; uniform vec4 uValleyBox; uniform vec4 uMist; uniform vec3 uMistCol;   // uMist: on, density (1/m), jitter, reach (m)
  // [10 Dec, Long Valley's desert coast] sea fog (look plan 4): uSeaFog on, density at the water (1/m), height scale (m),
  // time (s); uSeaLine: the coast (local x, z), west of it the sea; uSeaZ: the stretch of coast it covers (z from, to);
  // uSeaFogCol: its colour (lit)
  uniform vec4 uSeaFog; uniform vec2 uSeaLine[6]; uniform vec2 uSeaZ; uniform vec3 uSeaFogCol;
  uniform vec2 uShimmer;   // [10 Dec, desert pass 3] the heat shimmer: strength (the desert's weight), time (s)
  ${ATMO_GLSL}
  // [Long Valley visual pass, 9 Dec] cloud shadows (user: "cloud shadows"; ?look=photo): a world-fixed field of soft
  // cumulus shadows drifting with the wind, cast along the sun from a layer 1.6 km up onto whatever the pixel shows
  // (the ground, the trees, the houses, the sea) — uCloudSh: strength (0: off), cover, time (s); uCloudWind m/s
  uniform vec4 uCloudSh; uniform vec2 uCloudWind;
  ${HASH_GLSL}
  varying vec2 vUv;
  vec3 aoUp(vec2 uv, float z) {
    vec3 t1 = texture2D(tAO, uv).rgb;
    if (abs(t1.z - z) < .01 * z + .03) return t1;
    vec2 p = uv / uAOTexel - .5, f = fract(p), b = (floor(p) + .5) * uAOTexel;
    vec3 s = vec3(0.); float ws = 0., best = 0.;
    for (int j = 0; j < 2; j++) for (int i = 0; i < 2; i++) {
      vec3 t = texture2D(tAO, b + vec2(float(i), float(j)) * uAOTexel).rgb;
      float wb = (i == 0 ? 1. - f.x : f.x) * (j == 0 ? 1. - f.y : f.y);
      float wz = 1. / (1. + abs(t.z - z) / (.02 * z + .05));
      best = max(best, wz);
      float w = wb * wz * wz + 1e-4; s += t * w; ws += w;
    }
    // ([7 Dec] the black sparkle) a thin thing the small target never saw — a grass blade, a shutter's edge — took the
    // shading of the surface behind it: none of the four texels at its depth, so it's left unshaded
    return best < .5 ? vec3(1., 1., z) : s / ws;
  }
  vec3 worldDir(vec2 uv) { vec4 v = uInvProj * vec4(uv * 2. - 1., 1., 1.); v /= v.w; return normalize((uCamWorld * vec4(v.xyz, 0.)).xyz); }
  vec3 cloudShadow(vec3 col, vec2 uv, float z) {
    vec3 dir = worldDir(uv);
    float dist = z / max(dot(dir, -normalize(uCamWorld[2].xyz)), .05);
    vec3 p = uCamPos + dir * dist, s = uSunDirW;
    vec2 c = p.xz + s.xz / max(s.y, .2) * (1600. - p.y) - uCloudWind * uCloudSh.z;
    vec2 q = c / 1100.;
    float n = vn2(q) * .55 + vn2(q * 2.07 + vec2(7.3, 1.9)) * .28 + vn2(q * 4.6 + vec2(1.7, 9.2)) * .17;
    float sh = smoothstep(1. - uCloudSh.y * .66, 1.1 - uCloudSh.y * .6, n) * (1. - smoothstep(7000., 16000., dist));
    float lum = dot(col, vec3(.2126, .7152, .0722));
    col *= 1. - sh * uCloudSh.x * (.28 + .2 * smoothstep(.03, .5, lum));   // (the sunlit parts lose more: the sun is what the cloud takes)
    return mix(col, col * vec3(.93, .97, 1.06), sh * uCloudSh.x);
  }
  // the sea fog: 8 steps along the ray to ~2.6 km — dense low over the water, thinning with height (~uSeaFog.z) and
  // inland (gone ~600 m in), torn into drifting banks and holes; over the coast road it comes and goes in patches
  float seaFogAt(vec3 p) {
    float z0 = min(uSeaZ.x, uSeaZ.y), z1 = max(uSeaZ.x, uSeaZ.y);
    float along = smoothstep(z0 - 600., z0 + 200., p.z) * (1. - smoothstep(z1 - 200., z1 + 600., p.z));
    if (along <= 0.) return 0.;
    float cx = uSeaLine[0].x;
    for (int i = 0; i < 5; i++) { vec2 a = uSeaLine[i], b = uSeaLine[i + 1]; if ((p.z - a.y) * (p.z - b.y) <= 0. && abs(b.y - a.y) > 1.) cx = mix(a.x, b.x, (p.z - a.y) / (b.y - a.y)); }
    float inl = p.x - cx;
    vec2 q = p.xz * .0028 + vec2(uSeaFog.w * .009, uSeaFog.w * .0025);
    float n = vn2(q) * .6 + vn2(q * 2.7 + 5.1) * .4;
    float bank = smoothstep(.44, .76, n);   // (banks and clear lanes: the sea seen between them)
    // ([10 Dec, desert pass 3] thicker and seen: a layer ~30 m deep, its top torn by the noise so the banks stand up
    //  (a soft top, not a flat lid); off the land beyond ~400 m)
    float top = uSeaFog.z * (.55 + .9 * n);
    return uSeaFog.y * along * exp(-max(p.y - .5, 0.) / top) * (1. - smoothstep(-60., 400., inl)) * (1. - smoothstep(-4200., -2400., inl) * .6) * bank;
  }
  vec3 seaFog(vec3 col, vec3 dir, float dist) {
    float L = min(dist, 2600.), od = 0.;
    float j = fract(fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) + uMist.z + .37);
    for (int i = 0; i < 8; i++) { float t = L * (float(i) + j) / 8.; od += seaFogAt(uCamPos + dir * t) * (L / 8.); }
    float fT = exp(-od), mu = max(dot(dir, uSunDirW), 0.);
    return col * fT + uSeaFogCol * (1. + .5 * pow(mu, 5.)) * (1. - fT);
  }
  vec3 applyAP(vec3 col, vec3 dir, float dist) {
    vec2 ab = atmoUV(dir, uSunDirW);
    float w = sqrt(clamp(dist / uAP.y, 0., 1.)) - .5 / 32.;
    vec4 ap = texture(tAP, vec3((ab.x * 15. + .5) / 16., (ab.y * 23. + .5) / 24., max(w, .5 / 32.)));
    vec3 res = col * ap.a + ap.rgb * uAP.x;
    if (uMist.x > .5) {
      // the valley mist: 8 steps along the ray (jittered each frame: the TAA smooths it), a thin layer over the
      // valleys — thicker the deeper the valley, thinning out with height above the ground
      float L = min(dist, uMist.w), od = 0.;
      float j = fract(fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) + uMist.z);
      for (int i = 0; i < 8; i++) {
        float t = L * (float(i) + j) / 8.;
        vec3 p = uCamPos + dir * t;
        vec2 vg = texture2D(tValley, (p.xz - uValleyBox.xy) / (uValleyBox.zw - uValleyBox.xy)).rg;
        float hab = p.y - vg.g;
        od += uMist.y * smoothstep(12., 70., vg.r) * exp(-max(hab, 0.) / (4. + vg.r * .2)) * (L / 8.);
      }
      float mT = exp(-od);
      float mu = max(dot(dir, uSunDirW), 0.);
      res = res * mT + uMistCol * (1. + .6 * pow(mu, 6.)) * (1. - mT);
    }
    if (uSeaFog.x > .5) res = seaFog(res, dir, dist);
    return res;
  }
  vec3 applyAtmo(vec3 col, vec2 uv, float z) {
    vec3 dir = worldDir(uv);
    float dist = z / max(dot(dir, -normalize(uCamWorld[2].xyz)), .05);
    if (uAPOn > .5) return applyAP(col, dir, dist);
    float k = uAtmo.y, y0 = uCamPos.y - uAtmo.z, dy = dir.y * dist;
    float h = abs(dy) > .01 ? (exp(-k * y0) - exp(-k * (y0 + dy))) / (k * dy) : exp(-k * y0);
    float f = (1. - exp(-uAtmo.x * dist * clamp(h, 0., 4.))) * uAtmo.w;
    if (uAtmoFar.y > 0.) f *= 1. - smoothstep(uAtmoFar.x, uAtmoFar.y, dist);
    float mu = max(dot(dir, uSunDirW), 0.);
    // in-scatter: the haze's own colour plus the sun's forward glow (a Henyey-Greenstein-like lobe, two widths)
    vec3 ins = uHaze + uSunCol * (pow(mu, 8.) * .55 + pow(mu, 48.) * .9);
    return mix(col, ins, f);
  }
  void main() {
    vec2 uvS = vUv;
    // ([10 Dec, desert pass 3] the heat shimmer: over far ground near the horizon, the picture wavers a pixel or two)
    if (uShimmer.x > 0. && !isSky(vUv)) {
      float zs = viewZ(vUv);
      if (zs > 250.) {
        float g = smoothstep(.07, .005, abs(worldDir(vUv).y)) * smoothstep(250., 900., zs) * uShimmer.x;
        vec2 sq = vUv * vec2(70., 260.) + vec2(0., uShimmer.y * 2.3);
        uvS += (vec2(vn2(sq), vn2(sq + 17.3)) - .5) * uTexel * vec2(1.4, 3.2) * g;
      }
    }
    vec3 c = texture2D(tScene, uvS).rgb;
    if (!isSky(vUv)) {
      float z = viewZ(vUv);
      if (uAOOn > 0.) {
        vec3 a = aoUp(vUv, z);
        // [fidelity2] multi-bounce (Jimenez 2016): light bounced between lit surfaces fills their creases, more so the
        // brighter the surface — the albedo stood in for by the pixel's own colour, normalised (no G-buffer here)
        vec3 alb = clamp(c / max(max(c.r, max(c.g, c.b)), 1e-3) * .6, 0., .9);
        vec3 ma = 2.0404 * alb - .3324, mb = -4.7951 * alb + .6417, mc = 2.7552 * alb + .6903;
        c *= max(vec3(a.x), ((a.x * ma + mb) * a.x + mc) * a.x);
        c *= mix(uShadeTint, vec3(1.), a.y);
      }
      if (uCloudSh.x > 0.) c = cloudShadow(c, vUv, z);
      if (uAtmo.w > 0.) c = applyAtmo(c, vUv, z);
    }
    else if (uSeaFog.x > .5 && uAPOn > .5) c = seaFog(c, worldDir(vUv), 1e5);   // (the fog bank over the horizon: in front of the sky)
    if (uShaft > 0.) c += texture2D(tShaft, vUv).rgb * uShaft;
    gl_FragColor = vec4(c, 1.);
  }`;

// TAA
const taaFrag = /* glsl */`
  ${depthChunk}
  uniform sampler2D tCur, tHist, tMove; uniform float uReset, uMoveOn; uniform mat4 uPrevVP, uCamWorld; varying vec2 vUv;
  vec3 tm(vec3 c) { return c / (1. + max(c.r, max(c.g, c.b))); }
  vec3 itm(vec3 c) { return c / max(1. - max(c.r, max(c.g, c.b)), 1e-3); }
  vec3 toYC(vec3 c) { return vec3(.25 * c.r + .5 * c.g + .25 * c.b, .5 * c.r - .5 * c.b, -.25 * c.r + .5 * c.g - .25 * c.b); }
  vec3 fromYC(vec3 y) { return vec3(y.x + y.y - y.z, y.x + y.z, y.x - y.y - y.z); }
  vec3 histAt(vec2 uv) {   // Catmull-Rom in 5 bilinear taps
    vec2 sz = 1. / uTexel, p = uv * sz, c = floor(p - .5) + .5, f = p - c;
    vec2 w0 = f * (-.5 + f * (1. - .5 * f)), w1 = 1. + f * f * (-2.5 + 1.5 * f), w2 = f * (.5 + f * (2. - 1.5 * f)), w3 = f * f * (-.5 + .5 * f);
    vec2 w12 = w1 + w2, t0 = (c - 1.) * uTexel, t3 = (c + 2.) * uTexel, t12 = (c + w2 / w12) * uTexel;
    vec3 r = texture2D(tHist, vec2(t12.x, t0.y)).rgb * w12.x * w0.y + texture2D(tHist, vec2(t0.x, t12.y)).rgb * w0.x * w12.y
           + texture2D(tHist, t12).rgb * w12.x * w12.y + texture2D(tHist, vec2(t3.x, t12.y)).rgb * w3.x * w12.y + texture2D(tHist, vec2(t12.x, t3.y)).rgb * w12.x * w3.y;
    return max(r / (w12.x * w0.y + w0.x * w12.y + w12.x * w12.y + w3.x * w12.y + w12.x * w3.y), 0.);
  }
  void main() {
    vec3 c = toYC(tm(texture2D(tCur, vUv).rgb)), m1 = c, m2 = c * c;
    for (int i = -1; i <= 1; i++) for (int j = -1; j <= 1; j++) {
      if (i == 0 && j == 0) continue;
      vec3 n = toYC(tm(texture2D(tCur, vUv + vec2(float(i), float(j)) * uTexel).rgb)); m1 += n; m2 += n * n;
    }
    m1 /= 9.; vec3 sd = sqrt(max(m2 / 9. - m1 * m1, 0.));
    float z = isSky(vUv) ? 4000. : viewZ(vUv);
    vec3 wp = (uCamWorld * vec4(viewPos(vUv, min(z, 4000.)), 1.)).xyz;
    vec4 pc = uPrevVP * vec4(wp, 1.);
    vec2 puv = pc.xy / pc.w * .5 + .5;
    // [open items, 6 Dec] the movers' own motion (the velocity pass: rg = this frame's uv − last frame's, b = a mover,
    // a = its motion known): the nearest mover over a 3×3 (their edges), history read from where it was
    float mv = 0., known = 0.;
    if (uMoveOn > 0.) {
      vec4 best = vec4(0.);
      for (int i = -1; i <= 1; i++) for (int j = -1; j <= 1; j++) { vec4 s = texture2D(tMove, vUv + vec2(float(i), float(j)) * uTexel * 2.); if (s.b > mv) { mv = s.b; best = s; } }
      if (mv > 0. && best.a > .5) { known = 1.; puv = vUv - best.xy; pc.w = 1.; }
    }
    bool off = uReset > .5 || pc.w <= 0. || puv.x < 0. || puv.y < 0. || puv.x > 1. || puv.y > 1.;
    vec3 h = toYC(tm(histAt(puv)));
    // variance clipping: toward the neighbourhood's mean, inside 1.25 sigma
    vec3 lo = m1 - sd * 1.25, hi = m1 + sd * 1.25, ctr = (lo + hi) * .5, ext = max((hi - lo) * .5, vec3(1e-5));
    vec3 v = (h - ctr) / ext; float mx = max(abs(v.x), max(abs(v.y), abs(v.z)));
    float clipped = mx > 1. ? 1. : 0.;
    if (mx > 1.) h = ctr + (h - ctr) / mx;
    float w = off ? 1. : mix(.32, .08, smoothstep(5., 9., z));
    w = max(w, clipped * .14);
    // things that move on their own (traffic, riders, people, animals): the camera's reprojection is wrong for them, so
    // they take most of this frame (no smear behind a passing car); the mask read over a 3×3 for their edges
    // (a mover whose motion is known keeps a history, a little shorter; one whose isn't — instanced traffic and crowds:
    //  their previous instance matrices aren't kept — takes most of this frame, as before)
    if (mv > 0.) w = known > .5 ? max(w, .16) : max(w, mv * .6);
    gl_FragColor = vec4(itm(fromYC(mix(h, c, w))), 1.);
  }`;

// Bloom: 13-tap downsample (Jimenez 2014), the first level with a Karis average (no fireflies); 9-tap tent upsample
const downFrag = /* glsl */`
  uniform sampler2D tSrc; uniform vec2 uTexel; uniform float uKaris; varying vec2 vUv;
  vec3 s(vec2 o) { return texture2D(tSrc, vUv + o * uTexel).rgb; }
  float kw(vec3 c) { return 1. / (1. + dot(c, vec3(.2126, .7152, .0722))); }
  void main() {
    vec3 a = s(vec2(-2., 2.)), b = s(vec2(0., 2.)), c = s(vec2(2., 2.)), d = s(vec2(-2., 0.)), e = s(vec2(0.)), f = s(vec2(2., 0.));
    vec3 g = s(vec2(-2., -2.)), h = s(vec2(0., -2.)), i = s(vec2(2., -2.)), j = s(vec2(-1., 1.)), k = s(vec2(1., 1.)), l = s(vec2(-1., -1.)), m = s(vec2(1., -1.));
    vec3 o;
    if (uKaris > .5) {
      vec3 g0 = (a + b + d + e) * .25, g1 = (b + c + e + f) * .25, g2 = (d + e + g + h) * .25, g3 = (e + f + h + i) * .25, g4 = (j + k + l + m) * .25;
      float w0 = kw(g0), w1 = kw(g1), w2 = kw(g2), w3 = kw(g3), w4 = kw(g4);
      o = (g0 * w0 * .125 + g1 * w1 * .125 + g2 * w2 * .125 + g3 * w3 * .125 + g4 * w4 * .5) / (w0 * .125 + w1 * .125 + w2 * .125 + w3 * .125 + w4 * .5);
    } else o = e * .125 + (a + c + g + i) * .03125 + (b + d + f + h) * .0625 + (j + k + l + m) * .125;
    gl_FragColor = vec4(min(o, vec3(64.)), 1.);
  }`;
const upFrag = /* glsl */`
  uniform sampler2D tSrc, tBase; uniform vec2 uTexel; uniform float uRadius; varying vec2 vUv;
  void main() {
    vec2 r = uTexel * uRadius;
    vec3 c = texture2D(tSrc, vUv).rgb * 4.;
    c += (texture2D(tSrc, vUv + vec2(r.x, 0.)).rgb + texture2D(tSrc, vUv - vec2(r.x, 0.)).rgb + texture2D(tSrc, vUv + vec2(0., r.y)).rgb + texture2D(tSrc, vUv - vec2(0., r.y)).rgb) * 2.;
    c += texture2D(tSrc, vUv + r).rgb + texture2D(tSrc, vUv - r).rgb + texture2D(tSrc, vUv + vec2(r.x, -r.y)).rgb + texture2D(tSrc, vUv - vec2(r.x, -r.y)).rgb;
    gl_FragColor = vec4(texture2D(tBase, vUv).rgb + c / 16., 1.);
  }`;

// Sun shafts: the sky's bright pixels near the sun, smeared toward it (radial blur at a quarter size, twice)
const shaftFrag = /* glsl */`
  uniform sampler2D tSrc, tDepth; uniform vec2 uSun; uniform vec3 uSunCol; uniform float uFirst; varying vec2 vUv;
  float src(vec2 uv) {
    if (uFirst < .5) return texture2D(tSrc, uv).r;
    return step(.99999, texture2D(tDepth, uv).x) * max(0., 1. - distance(uv, uSun) * 2.2);
  }
  void main() {
    vec2 d = (vUv - uSun) * (uFirst > .5 ? .55 : .3) / float(SHAFT_TAPS);
    float acc = 0., w = 1.; vec2 uv = vUv;
    for (int i = 0; i < SHAFT_TAPS; i++) { acc += src(uv) * w; w *= 1. - 1.5 / float(SHAFT_TAPS); uv -= d; }
    acc /= float(SHAFT_TAPS) * .56;
    gl_FragColor = uFirst > .5 ? vec4(vec3(acc), 1.) : vec4(uSunCol * acc, 1.);
  }`;

// Auto-exposure: the frame's mean log luminance, two running means (quick: the eye; slow: the map's look)
const lumFrag = /* glsl */`
  uniform sampler2D tSrc; varying vec2 vUv;
  void main() {
    float s = 0.;
    for (int i = 0; i < 2; i++) for (int j = 0; j < 2; j++) s += log2(max(dot(texture2D(tSrc, vUv + (vec2(float(i), float(j)) - .5) / 64.).rgb, vec3(.2126, .7152, .0722)), 1e-4));
    gl_FragColor = vec4(s * .25, 0., 0., 1.);
  }`;
const adaptFrag = /* glsl */`
  uniform sampler2D tLum, tPrev; uniform vec3 uK;
  void main() {
    float m = 0.;
    for (int i = 0; i < 32; i++) for (int j = 0; j < 32; j++) m += texelFetch(tLum, ivec2(i, j), 0).r;
    m /= 1024.;
    vec2 p = texelFetch(tPrev, ivec2(0), 0).rg;
    if (uK.z > .5) p = vec2(m);
    gl_FragColor = vec4(mix(p.x, m, uK.x), mix(p.y, m, uK.y), 0., 1.);
  }`;

// Depth of field ([user 7 Dec] "add depth of field"): the far distance softened, the rider and the road ahead sharp.
// A half-size gather: a golden-angle spiral of DOF_TAPS samples within this pixel's circle of confusion, each sample
// counted only as far as its own circle reaches (a sharp near thing isn't smeared over the blurred distance behind it);
// the finish mixes it in by the full-size depth's own circle, so the edges stay crisp.
const DOF_GLSL = /* glsl */`
  uniform vec4 uDof;   // start m, full m, radius (px at full size), strength
  float dofCoc(float z) { return clamp((z - uDof.x) / max(uDof.y - uDof.x, 1.), 0., 1.) * uDof.w; }`;
const dofFrag = /* glsl */`
  ${depthChunk}
  uniform sampler2D tSrc; varying vec2 vUv;
  ${DOF_GLSL}
  float cocAt(vec2 uv) { return dofCoc(isSky(uv) ? 1e5 : viewZ(uv)); }
  void main() {
    float c0 = cocAt(vUv), R = c0 * uDof.z;
    vec3 sum = texture2D(tSrc, vUv).rgb; float wsum = 1.;
    if (R > .5) {
      for (int i = 1; i <= DOF_TAPS; i++) {
        float fi = float(i), r = sqrt(fi / float(DOF_TAPS)) * R, a = fi * 2.39996;
        vec2 o = vec2(cos(a), sin(a)) * r * uTexel;
        float cs = cocAt(vUv + o) * uDof.z, w = smoothstep(r - 1., r, cs);
        sum += texture2D(tSrc, vUv + o).rgb * w; wsum += w;
      }
    }
    gl_FragColor = vec4(sum / wsum, c0);
  }`;

// The finish
const finishFrag = /* glsl */`
  ${depthChunk}
  uniform sampler2D tSrc, tBloom, tExpo, tDof; uniform highp sampler3D tLut;
  ${DOF_GLSL}
  uniform float uDofOn;
  uniform vec3 uSharp;      // strength, texel x, y
  uniform vec4 uLook;       // bloom mix, exposure, vignette, fringe
  uniform vec2 uGrain;      // strength, frame
  uniform float uExpoOn, uLutOn, uDither, uBloomN;
  uniform vec4 uFlare; uniform vec3 uSunCol;
  varying vec2 vUv;
  float lumP(vec3 c) { float l = dot(c, vec3(.2126, .7152, .0722)); return l / (1. + l); }
  vec3 cas(vec2 uv, vec3 e) {   // contrast-adaptive sharpening (after AMD FidelityFX CAS)
    if (uSharp.x <= 0.) return e;
    vec3 a = texture2D(tSrc, uv - vec2(0., uSharp.z)).rgb, b = texture2D(tSrc, uv - vec2(uSharp.y, 0.)).rgb;
    vec3 d = texture2D(tSrc, uv + vec2(uSharp.y, 0.)).rgb, f = texture2D(tSrc, uv + vec2(0., uSharp.z)).rgb;
    float la = lumP(a), lb = lumP(b), ld = lumP(d), lf = lumP(f), le = lumP(e);
    float mn = min(le, min(min(la, lb), min(ld, lf))), mx = max(le, max(max(la, lb), max(ld, lf)));
    float amp = sqrt(clamp(min(mn, 1. - mx) / max(mx, 1e-4), 0., 1.));
    float w = -amp / mix(8., 5., uSharp.x);
    return max((e + w * (a + b + d + f)) / (1. + 4. * w), 0.);
  }
  vec3 flare(vec2 uv) {   // riding into the sun: a warm halo and a few faint ghosts through the centre
    vec2 sp = uFlare.xy, toC = vec2(.5) - sp, A = vec2(uFlare.w, 1.);
    float vis = 0.;
    for (int k = 0; k < 5; k++) { vec2 o = k == 0 ? vec2(0.) : vec2(k == 1 ? .012 : k == 2 ? -.012 : 0., k == 3 ? .012 : k == 4 ? -.012 : 0.); vis += step(.99999, texture2D(tDepth, clamp(sp + o, .001, .999)).x); }
    vis /= 5.; if (vis <= 0.) return vec3(0.);
    float dd = length((uv - sp) * A);
    vec3 f = vec3(1., .82, .55) * (exp(-dd * 9.) * .1 + exp(-dd * 30.) * .45);
    float g1 = smoothstep(.07, .03, length((uv - (sp + toC * .7)) * A)), g2 = smoothstep(.04, .015, length((uv - (sp + toC * 1.3)) * A));
    f += vec3(.55, .75, 1.) * g1 * .05 + vec3(1., .7, .45) * g2 * .07;
    return f * uFlare.z * vis;
  }
  void main() {
    vec2 d = vUv - .5; float r2 = dot(d, d);
    vec3 c = cas(vUv, texture2D(tSrc, vUv).rgb);
    // depth of field: the half-size blur, mixed in by this pixel's own circle of confusion (full-size depth: crisp edges)
    if (uDofOn > 0.) { float k = dofCoc(isSky(vUv) ? 1e5 : viewZ(vUv)) * uDof.z; c = mix(c, texture2D(tDof, vUv).rgb, clamp(k * .5, 0., 1.)); }
    // colour fringing at the corners only (a lens, not a glitch)
    // ([cdb polish 2, 12 Dec] owner: "a faint green ring round the sun" — not on the sky: the sun's disc near a corner split
    //  into its red and blue outward and inward, leaving a green circle at its rim (every map; the land's edges keep it))
    if (uLook.w > 0. && !isSky(vUv)) {
      vec2 o = d * uLook.w * smoothstep(.12, .5, r2);
      c.r = mix(c.r, texture2D(tSrc, vUv + o).r, .85); c.b = mix(c.b, texture2D(tSrc, vUv - o).b, .85);
    }
    c = mix(c, texture2D(tBloom, vUv).rgb / uBloomN, uLook.x);   // (the chain's sum: each level added once)
    if (uFlare.z > 0.) c += flare(vUv) * uSunCol;
    float ex = uLook.y;
    if (uExpoOn > 0.) { vec2 e = texelFetch(tExpo, ivec2(0), 0).rg; ex *= exp2(clamp((e.y - e.x) * .7, -.5, .5)); }
    c *= ex;
    gl_FragColor = vec4(c, 1.);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
    if (uLutOn > 0.) gl_FragColor.rgb = texture(tLut, clamp(gl_FragColor.rgb, 0., 1.) * (31. / 32.) + .5 / 32.).rgb;
    // [user 7 Dec: "slight vignette"] after the tone mapping and the grade (before them the bright sky had swallowed it),
    // round on the screen whatever its shape: 1 at the corners
    if (uLook.z > 0.) { float asp = uSharp.z > 0. ? uSharp.z / uSharp.y : 1.78; vec2 vd = d * vec2(asp, 1.) / (.5 * sqrt(asp * asp + 1.));
      gl_FragColor.rgb *= 1. - uLook.z * smoothstep(.45, 1.05, length(vd)); }
    // film grain: fine, animated, strongest in the mid-tones (none in the blacks and whites)
    if (uGrain.x > 0.) {
      float l = dot(gl_FragColor.rgb, vec3(.2126, .7152, .0722));
      float g = ign(gl_FragCoord.xy + uGrain.y * vec2(47.3, 17.9)) + ign(gl_FragCoord.xy * 1.7 + uGrain.y * vec2(13.1, 31.7)) - 1.;
      gl_FragColor.rgb += g * uGrain.x * 4. * l * (1. - l);
    }
    gl_FragColor.rgb += vec3((ign(gl_FragCoord.xy) + ign(gl_FragCoord.xy + vec2(5.588, 9.231)) - 1.) / 255.) * uDither;
  }`;

const HALTON = Array.from({ length: 16 }, (_, i) => {
  const h = (b, n) => { let f = 1, r = 0; for (n += 1; n > 0; n = Math.floor(n / b)) { f /= b; r += f * (n % b); } return r; };
  return [h(2, i), h(3, i)];
});

const mat = (fragmentShader, uniforms, defines = {}) => new THREE.ShaderMaterial({ uniforms, vertexShader: quadVertex, fragmentShader, defines, depthTest: false, depthWrite: false });
const depthU = () => ({ tDepth: { value: null }, uNearFar: { value: new THREE.Vector2() }, uProj: { value: new THREE.Matrix4() }, uInvProj: { value: new THREE.Matrix4() }, uTexel: { value: new THREE.Vector2() } });

/**
 * [open items, 6 Dec] The movers' velocity pass (the TAA's motion vectors): each moving mesh drawn with its this-frame
 * and last-frame clip positions (its own matrix last frame, kept per object; the camera's last view-projection) →
 * rg = uv now − uv then, b = 1 (a mover), a = 1 when the motion is known. Skinned meshes (the rider) use this frame's
 * bones for both (the pedalling's own motion left to the clipping); instanced meshes (traffic, crowds) move instance by
 * instance, and their last matrices aren't kept: a = 0, the TAA falls back to the mask.
 */
export function velocityMaterial() {
  const prev = new WeakMap();
  const m = new THREE.ShaderMaterial({
    uniforms: { uPrevModel: { value: new THREE.Matrix4() }, uPrevVP: { value: new THREE.Matrix4() }, uValid: { value: 1 } },
    vertexShader: /* glsl */`
      #include <common>
      #include <skinning_pars_vertex>
      uniform mat4 uPrevModel, uPrevVP; varying vec4 vCur, vPrev;
      void main() {
        #include <skinbase_vertex>
        #include <begin_vertex>
        #include <skinning_vertex>
        vec4 lp = vec4(transformed, 1.);
        #ifdef USE_INSTANCING
          lp = instanceMatrix * lp;
        #endif
        vCur = projectionMatrix * viewMatrix * (modelMatrix * lp); vPrev = uPrevVP * (uPrevModel * lp);
        gl_Position = vCur;
      }`,
    fragmentShader: /* glsl */`
      uniform float uValid; varying vec4 vCur, vPrev;
      void main() { gl_FragColor = vec4(vCur.xy / vCur.w * .5 - vPrev.xy / vPrev.w * .5, 1., uValid); }`,
    depthTest: false, depthWrite: false,
  });
  m.onBeforeRender = (renderer, scene, camera, geometry, object) => {
    let p = prev.get(object);
    const known = !!p && !m.userData.reset;
    m.uniforms.uPrevModel.value.copy(known ? p : object.matrixWorld);
    m.uniforms.uValid.value = object.isInstancedMesh || object.isBatchedMesh ? 0 : 1;
    if (!p) prev.set(object, (p = new THREE.Matrix4()));
    p.copy(object.matrixWorld);
    m.uniformsNeedUpdate = true;
  };
  return m;
}

export class PostFX {
  /** tier: 'balanced' | 'high' (POST_TIERS). */
  constructor(renderer, { tier = 'high' } = {}) {
    this.renderer = renderer;
    this.tier = POST_TIERS[tier] ? tier : 'high';
    this.T = POST_TIERS[this.tier];
    this._size = [2, 2];
    // [user 7 Dec, from the tuner] no ambient occlusion on any map (the GTAO loop is skipped: setAO() can still turn it on);
    // contact shadows stronger and longer: 1.5 over 1 m
    this.ao = null;
    this.contact = { strength: 1.5, lengthM: 1, thicknessM: .35, fadeM: 70 };
    this.atmo = null;
    this.grade = gradeFor('midday');
    this._lutKey = null; this.lut = null;
    this._frame = 0; this._prevVP = new THREE.Matrix4(); this._prevPos = new THREE.Vector3(); this._hasPrev = false; this._reset = true;
    const tri = new THREE.BufferGeometry();
    tri.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3));
    this.geometry = tri;
    this.camera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    this.aoMat = mat(aoFrag, { ...depthU(), uAO: { value: new THREE.Vector4() }, uContact: { value: new THREE.Vector4() }, uSunV: { value: new THREE.Vector3(0, 1, 0) }, uFrame: { value: 0 }, uFocalPx: { value: 1 } },
      { AO_SLICES: this.T.aoSlices, AO_STEPS: this.T.aoSteps, CONTACT_STEPS: this.T.contactSteps });
    this.resolveMat = mat(resolveFrag, { ...depthU(), tScene: { value: null }, tAO: { value: null }, uAOTexel: { value: new THREE.Vector2() }, uAOOn: { value: 0 }, tShaft: { value: null }, uShaft: { value: 0 },
      uAtmo: { value: new THREE.Vector4() }, uAtmoFar: { value: new THREE.Vector2() }, uSunDirW: { value: new THREE.Vector3(0, 1, 0) }, uSunCol: { value: new THREE.Color() }, uHaze: { value: new THREE.Color() },
      uCamPos: { value: new THREE.Vector3() }, uCamWorld: { value: new THREE.Matrix4() }, uShadeTint: { value: new THREE.Color(.42, .47, .58) },
      tAP: { value: null }, uAPOn: { value: 0 }, uAP: { value: new THREE.Vector2(1, 40000) }, tValley: { value: null }, uValleyBox: { value: new THREE.Vector4(0, 0, 1, 1) }, uCloudSh: { value: new THREE.Vector4() }, uCloudWind: { value: new THREE.Vector2(6.5, 2.5) }, uMist: { value: new THREE.Vector4() }, uMistCol: { value: new THREE.Color() }, uSeaFog: { value: new THREE.Vector4() }, uSeaLine: { value: Array.from({ length: 6 }, () => new THREE.Vector2()) }, uSeaZ: { value: new THREE.Vector2() }, uSeaFogCol: { value: new THREE.Color() }, uShimmer: { value: new THREE.Vector2() } });
    this.taaMat = mat(taaFrag, { ...depthU(), tCur: { value: null }, tHist: { value: null }, tMove: { value: null }, uMoveOn: { value: 0 }, uReset: { value: 1 }, uPrevVP: { value: new THREE.Matrix4() }, uCamWorld: { value: new THREE.Matrix4() } });
    this.downMat = mat(downFrag, { tSrc: { value: null }, uTexel: { value: new THREE.Vector2() }, uKaris: { value: 0 } });
    this.upMat = mat(upFrag, { tSrc: { value: null }, tBase: { value: null }, uTexel: { value: new THREE.Vector2() }, uRadius: { value: 1 } });
    this.shaftMat = mat(shaftFrag, { tSrc: { value: null }, tDepth: { value: null }, uSun: { value: new THREE.Vector2(.5, .5) }, uSunCol: { value: new THREE.Color() }, uFirst: { value: 1 } }, { SHAFT_TAPS: this.T.shaftTaps });
    this.lumMat = mat(lumFrag, { tSrc: { value: null } });
    this.adaptMat = mat(adaptFrag, { tLum: { value: null }, tPrev: { value: null }, uK: { value: new THREE.Vector3(1, 1, 1) } });
    this.dofMat = mat(dofFrag, { ...depthU(), tSrc: { value: null }, uDof: { value: new THREE.Vector4() } }, { DOF_TAPS: this.T.dofTaps });
    this.finishMat = mat(finishFrag, { ...depthU(), tSrc: { value: null }, tBloom: { value: null }, tExpo: { value: null }, tDof: { value: null }, uDof: { value: new THREE.Vector4() }, uDofOn: { value: 0 }, tLut: { value: null },
      uSharp: { value: new THREE.Vector3() }, uLook: { value: new THREE.Vector4() }, uGrain: { value: new THREE.Vector2() }, uExpoOn: { value: 0 }, uLutOn: { value: 0 }, uDither: { value: 1 }, uBloomN: { value: 1 },
      uFlare: { value: new THREE.Vector4() }, uSunCol: { value: new THREE.Color() } });
    this.finishMat.toneMapped = true;
    this.quad = new THREE.Mesh(tri, this.aoMat); this.quad.frustumCulled = false;
    this.quadScene = new THREE.Scene(); this.quadScene.add(this.quad);
    this._sunV = new THREE.Vector3(); this._sp = new THREE.Vector3(); this._fwd = new THREE.Vector3(); this._vp = new THREE.Matrix4();
  }

  // ------------------------------------------------------------------- settings
  /** GTAO: { strength, radiusM } or null. */
  setAO(ao) { this.ao = ao || null; }
  /** Contact shadows: { strength, lengthM, thicknessM, fadeM } or null. */
  setContact(c) { this.contact = c || null; }
  /** The air and shafts: { density, falloff, baseY, strength, farM, haze, sunDir, sunColor, shafts, flare } or null. */
  setAtmosphere(a) { this.atmo = a || null; }
  /** The map's grade (gradeFor(time, map.grade)). The LUT is rebuilt only when it changes. */
  setGrade(g) { this.grade = g || gradeFor('midday'); }
  /** The sun's direction (world), for the contact shadows (also taken from the air settings when set). */
  setSun(dir) { this._sunW = dir; }
  /** The objects that move on their own this frame (pipeline.js collects them): masked for the TAA. */
  setMoving(list, others = null) { this.moving = list || []; this._others = others; }
  /** (kept for the old call sites: MSAA, TAA and reflections are the pipeline's now) */
  setSamples() {} setTAA() {} setReflect() {} setInk() {}

  /** ([7 Dec] user: "riders shadow became very pixelated as the auto resolution dropped") The AO and contact-shadow
   *  target's scale: the tier's, held to the same size as at the frame's full resolution when the governor lowers it
   *  (at half resolution a quarter-size target was an eighth of the screen across: the rider's contact shadow in blocks). */
  _aoScale(W) { return Math.min(1, this.T.aoScale * Math.max(1, (this._fullW || W) / Math.max(1, W))); }

  setSize(width, height) {
    this._fullW = Math.max(this._fullW || 0, width);
    width = Math.max(2, Math.floor(width)); height = Math.max(2, Math.floor(height));
    if (width === this._size[0] && height === this._size[1]) return;
    this._size = [width, height]; this._reset = true;
    for (const k of Object.keys(this)) if (this[k]?.isWebGLRenderTarget && k !== 'exA' && k !== 'exB' && k !== 'lumT') { this[k].dispose(); this[k] = null; }
  }

  // ------------------------------------------------------------------- targets
  _rt(key, w, h, opts = {}) {
    w = Math.max(2, Math.ceil(w)); h = Math.max(2, Math.ceil(h));
    if (this[key] && (this[key].width !== w || this[key].height !== h)) this[key].setSize(w, h);
    return (this[key] ||= new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, depthBuffer: false, ...opts }));
  }
  /** The scene's HDR target (also the shader warm-up's and the bake's: what a frame really draws into). */
  _target() {
    const [w, h] = this._size;
    if (this.sceneT && (this.sceneT.width !== w || this.sceneT.height !== h)) { this.sceneT.dispose(); this.sceneT = null; }
    return (this.sceneT ||= new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, depthBuffer: true, samples: 0,
      depthTexture: new THREE.DepthTexture(w, h, THREE.FloatType), minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter }));
  }
  get scene() { return this.sceneT || null; }

  _pass(material, target) { this.quad.material = material; this.renderer.setRenderTarget(target); this.renderer.render(this.quadScene, this.camera); }
  _depthU(u, target, camera, w, h) {
    u.tDepth.value = target.depthTexture; u.uNearFar.value.set(camera.near, camera.far);
    u.uProj.value.copy(camera.projectionMatrix); u.uInvProj.value.copy(camera.projectionMatrixInverse); u.uTexel.value.set(1 / w, 1 / h);
  }

  // ------------------------------------------------------------------- the frame
  /** opts: { bloom?, exposure?, sharpen?, autoExposure? } — overrides on the grade for this frame. */
  /**
   * [user 7 Dec: the post-effects tuner, tools/post-tuner.html] `globalThis.BF_POST_TUNE`, when set, laid over the map's
   * own look for this frame: { grade: {…GRADES fields, dof, dofStart, dofFull}, ao: { strength, radiusM },
   * contact: { strength, lengthM }, air: { strength, density, falloff, farM, shafts, flare }, sharpen, autoExposure,
   * off: { taa, ao, contact, air, dof } }. Nothing is kept: clear it and the map's look is back. Normal rides never set it.
   */
  render(scene, camera, opts = {}) {
    const TU = globalThis.BF_POST_TUNE;
    if (!TU) return this._render(scene, camera, opts);
    const keep = [this.grade, this.ao, this.contact, this.atmo];
    if (TU.grade) this.grade = { ...this.grade, ...TU.grade };
    if (TU.ao) this.ao = { ...(this.ao || {}), ...TU.ao };
    if (TU.contact) this.contact = { ...(this.contact || {}), ...TU.contact };
    if (TU.air && this.atmo) this.atmo = { ...this.atmo, ...TU.air };
    const o = { ...opts }; if (TU.sharpen != null) o.sharpen = TU.sharpen;
    // ([7 Dec] the frame passes its bloom in — the map's, less any overcast — which had overruled the tuner's: the tuner's
    //  value scaled by the same overcast share)
    if (TU.grade?.bloom != null) o.bloom = TU.grade.bloom * (opts.bloom != null && keep[0]?.bloom ? opts.bloom / keep[0].bloom : 1); if (TU.autoExposure != null) o.autoExposure = TU.autoExposure;
    try { return this._render(scene, camera, o); } finally { [this.grade, this.ao, this.contact, this.atmo] = keep; }
  }

  _render(scene, camera, opts = {}) {
    const r = this.renderer, [W, H] = this._size, g = this.grade;
    // ([perf pass, 8 Dec] every pass's program built on the first frame — the sun shafts' had first compiled mid-ride,
    //  the first time the sun came into view)
    if (!this._warm) { this._warm = true; const q = this.quad.material; for (const m of [this.aoMat, this.shaftMat, this.resolveMat, this.taaMat, this.downMat, this.upMat, this.dofMat, this.finishMat, this.lumMat, this.adaptMat]) { if (!m) continue; this.quad.material = m; try { r.compile(this.quadScene, this.camera); } catch { /* (compiled at its first draw instead) */ } } this.quad.material = q; }
    camera.updateMatrixWorld();
    const jump = !this._hasPrev || this._prevPos.distanceTo(camera.position) > 30;
    // 1. the scene, the camera jittered by a sub-pixel (Halton 2, 3) for the TAA
    const target = this._target();
    const e = camera.projectionMatrix.elements, e8 = e[8], e9 = e[9];
    const [hx, hy] = HALTON[this._frame++ % HALTON.length];
    e[8] += (hx - .5) * 2 / W; e[9] += (hy - .5) * 2 / H; camera.projectionMatrixInverse.copy(camera.projectionMatrix).invert();
    // ([perf pass 2, 9 Dec] the sky dome drawn alone at half size and laid behind the scene as its background: its
    //  atmosphere table and clouds cost 0.7 ms a frame at full size on the user's Mac — per sky pixel, wherever it was
    //  drawn in the order. It's smooth; the TAA, jittered at full size, keeps its edges against the land sharp, and the
    //  land draws over it at full size as before)
    const sky = this.skyMesh, skyLow = sky && sky.visible && sky.parent && !globalThis.BF_POST_OFF?.skyLow;
    let bgWas;
    if (skyLow) {
      const skyT = this._rt('skyT', W / 2, H / 2, { minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter });
      this._skyScene ||= Object.assign(new THREE.Scene(), { matrixWorldAutoUpdate: false });
      const par = sky.parent; sky.parent = this._skyScene; this._skyScene.children[0] = sky; this._skyScene.children.length = 1;
      const sm = r.shadowMap.autoUpdate; r.shadowMap.autoUpdate = false;
      try { r.setRenderTarget(skyT); r.render(this._skyScene, camera); } finally { sky.parent = par; this._skyScene.children.length = 0; r.shadowMap.autoUpdate = sm; }
      bgWas = scene.background; scene.background = skyT.texture; sky.visible = false;
    }
    r.setRenderTarget(target); r.render(scene, camera);
    if (skyLow) { sky.visible = true; scene.background = bgWas; }
    e[8] = e8; e[9] = e9; camera.projectionMatrixInverse.copy(camera.projectionMatrix).invert();
    // 1b. the moving things' mask (half size, silhouettes, no depth test: one cheap draw each)
    const mov = (this.moving || []).filter((o) => o.visible !== false && o.parent);
    let moveT = null;
    if (mov.length) {
      moveT = this._rt('moveT', W / 2, H / 2, { type: THREE.HalfFloatType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
      this._maskMat ||= velocityMaterial();
      this._maskMat.uniforms.uPrevVP.value.copy(this._hasPrev ? this._prevVP : this._vp.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse));
      this._maskMat.userData.reset = !this._hasPrev || this._reset;
      this._maskScene ||= Object.assign(new THREE.Scene(), { matrixWorldAutoUpdate: false });
      const bg = scene.background, ov = scene.overrideMaterial, fog = scene.fog, auto = r.autoClear, clear = r.getClearColor(this._cc ||= new THREE.Color()), ca = r.getClearAlpha();
      // ([open items, 6 Dec] the movers alone: their own layer (pipeline.js MOVER_LAYER), the camera set to it for this draw)
      const layers = camera.layers.mask; camera.layers.set(30);
      scene.background = null; scene.overrideMaterial = this._maskMat; scene.fog = null; r.setClearColor(0x000000, 1); r.autoClear = true;
      const sm = r.shadowMap.autoUpdate; r.shadowMap.autoUpdate = false;
      // ([perf pass, 8 Dec] the movers drawn as their own little scene — the override material, no lights, no fog — not
      //  the whole scene walked again to find the few on layer 30: thousands of objects culled and sorted for a dozen)
      this._maskScene.overrideMaterial = this._maskMat;
      r.setRenderTarget(moveT); r.clear();
      const ac = r.autoClear; r.autoClear = false;
      for (const o of mov) { const par = o.parent, ma = o.matrixWorldAutoUpdate; o.matrixWorldAutoUpdate = false; this._maskScene.children[0] = o; this._maskScene.children.length = 1; o.parent = this._maskScene; try { r.render(this._maskScene, camera); } finally { o.parent = par; o.matrixWorldAutoUpdate = ma; } }
      this._maskScene.children.length = 0; r.autoClear = ac;
      r.shadowMap.autoUpdate = sm; camera.layers.mask = layers;
      scene.background = bg; scene.overrideMaterial = ov; scene.fog = fog; r.setClearColor(clear, ca); r.autoClear = auto;
    }
    // 2. GTAO + contact shadows
    const sunW = this.atmo?.sunDir || this._sunW;
    let aoT = null;
    const off = { ...(globalThis.BF_POST_OFF || {}), ...(globalThis.BF_POST_TUNE?.off || {}) };   // (look review: { ao, contact, air, taa, dof } switched off by hand)
    if (this.grade?.contact === 0) off.contact = 1;   // [central park, 19 Dec 2026] (a scene's "grade": { "contact": 0 }: no screen-space contact shadows — at half size thin bars and the paint's edges came out as blocks — and the whole pass saved)
    if ((this.ao && !off.ao) || (this.contact && !off.contact)) {
      const s = this._aoScale(W); aoT = this._rt('aoT', W * s, H * s, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
      const u = this.aoMat.uniforms; this._depthU(u, target, camera, W, H);
      u.uTexel.value.set(1 / W, 1 / H);
      const ao = off.ao ? null : this.ao; u.uAO.value.set(ao?.strength ?? 0, ao?.radiusM ?? 1, 64, 220);   // (radius capped at 64 full-size pixels)
      const c = off.contact ? null : this.contact; u.uContact.value.set(c && sunW ? c.strength : 0, c?.lengthM ?? .5, c?.thicknessM ?? .35, c?.fadeM ?? 70);
      if (sunW) u.uSunV.value.copy(sunW).transformDirection(camera.matrixWorldInverse);
      u.uFrame.value = this._frame % 64; u.uFocalPx.value = camera.projectionMatrix.elements[5] * .5 * H;
      this._pass(this.aoMat, aoT);
    }
    // 3. sun shafts
    const R = this.resolveMat.uniforms; R.uShaft.value = 0;
    const F = this.finishMat.uniforms; F.uFlare.value.z = 0;
    const A = this.atmo;
    if (A?.shafts > 0 && A.sunDir) {
      const sp = this._sp.copy(A.sunDir).multiplyScalar(10000).add(camera.position).project(camera);
      const inFront = A.sunDir.dot(camera.getWorldDirection(this._fwd)) > 0;
      if (inFront && Math.abs(sp.x) < 1.6 && Math.abs(sp.y) < 1.6) {
        const S = this.shaftMat.uniforms;
        S.uSun.value.set(sp.x * .5 + .5, sp.y * .5 + .5); S.uSunCol.value.copy(A.sunColor); S.tDepth.value = target.depthTexture;
        const C = this._rt('shA', W / 4, H / 4), D = this._rt('shB', W / 4, H / 4);
        // (the first tap reads depth only, but tSrc stays bound: never the target being drawn — WebGL refuses a feedback
        //  loop with INVALID_OPERATION and drops the draw, so the shafts' first step was lost every frame after the first)
        S.uFirst.value = 1; S.tSrc.value = D.texture; this._pass(this.shaftMat, C);
        S.uFirst.value = 0; S.tSrc.value = C.texture; this._pass(this.shaftMat, D);
        const edge = 1 - Math.min(1, Math.max(0, Math.hypot(sp.x, sp.y) - .6));
        R.tShaft.value = D.texture; R.uShaft.value = A.shafts * edge;
        if (Math.abs(sp.x) < 1.1 && Math.abs(sp.y) < 1.1) { F.uFlare.value.set(sp.x * .5 + .5, sp.y * .5 + .5, 1.6 * edge * (A.flare ?? 1), W / H); F.uSunCol.value.copy(A.sunColor); }
      }
    }
    // 4. resolve
    this._depthU(R, target, camera, W, H);
    R.tScene.value = target.texture; R.tAO.value = aoT?.texture || null; R.uAOOn.value = aoT ? 1 : 0;
    if (aoT) R.uAOTexel.value.set(1 / aoT.width, 1 / aoT.height);
    if (A && A.strength > 0) {
      R.uAtmo.value.set(A.density, A.falloff, A.baseY, A.strength);
      if (A.farM > 0) R.uAtmoFar.value.set(A.farM * .75, A.farM); else R.uAtmoFar.value.set(0, 0);
      R.uSunDirW.value.copy(A.sunDir); R.uSunCol.value.copy(A.sunColor); R.uHaze.value.copy(A.haze);
      // ([sky and atmosphere] the model's aerial perspective in place of the authored haze, and the valley mist)
      const ap = A.ap; R.uAPOn.value = ap?.texture ? 1 : 0;
      if (ap?.texture) {
        R.tAP.value = ap.texture; R.uAP.value.set(ap.k, ap.reach);
        const M = ap.mist; R.uMist.value.set(M ? 1 : 0, M?.density || 0, (this._frame * .6180339887) % 1, M?.reach || 3000);
        if (M) { R.tValley.value = M.texture; R.uValleyBox.value.copy(M.box); R.uMistCol.value.copy(M.color); }
        R.uShimmer.value.set(ap.shimmer || 0, (ap.clouds?.t || 0));
        const SF = ap.seaFog; R.uSeaFog.value.set(SF ? 1 : 0, SF?.density || 0, SF?.height || 20, SF?.t || 0);   // [10 Dec] Long Valley's desert coast
        if (SF) { SF.line.forEach((q, i) => R.uSeaLine.value[i].set(q[0], q[1])); R.uSeaZ.value.set(SF.z[0], SF.z[1]); R.uSeaFogCol.value.copy(SF.color); }
      }
    } else { R.uAtmo.value.set(0, 0, 0, 0); R.uAPOn.value = 0; R.uSeaFog.value.x = 0; R.uShimmer.value.x = 0; }
    const cs = A?.ap?.clouds; R.uCloudSh.value.set(cs ? cs.k : 0, cs?.cover || 0, cs?.t || 0, 0);   // [Long Valley visual pass] cloud shadows
    R.uCamPos.value.copy(camera.position); R.uCamWorld.value.copy(camera.matrixWorld);
    if (A?.haze) R.uShadeTint.value.copy(A.haze).multiplyScalar(.55).lerp(this._tint ||= new THREE.Color(.42, .47, .58), .5);
    const lit = this._rt('litT', W, H, { minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter });
    this._pass(this.resolveMat, lit);
    // 5. TAA
    const T = this.taaMat.uniforms; this._depthU(T, target, camera, W, H);
    const out = this._rt(this._ping ? 'hA' : 'hB', W, H, { minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter }), hist = this._rt(this._ping ? 'hB' : 'hA', W, H, { minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter });
    T.tCur.value = lit.texture; T.tHist.value = hist.texture; T.tMove.value = moveT?.texture || null; T.uMoveOn.value = moveT ? 1 : 0; T.uReset.value = jump || this._reset || off.taa ? 1 : 0;
    T.uPrevVP.value.copy(this._prevVP); T.uCamWorld.value.copy(camera.matrixWorld);
    this._pass(this.taaMat, out); this._ping = !this._ping; this._reset = false;
    this._vp.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse);
    this._prevVP.copy(this._vp); this._prevPos.copy(camera.position); this._hasPrev = true;
    // 6. bloom
    const levels = this.T.bloomLevels, D = this.downMat.uniforms, U = this.upMat.uniforms;
    let src = out, w = W, h = H;
    for (let k = 0; k < levels; k++) {
      w /= 2; h /= 2; const dst = this._rt(`bd${k}`, w, h, { minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter });
      D.tSrc.value = src.texture; D.uTexel.value.set(1 / src.width, 1 / src.height); D.uKaris.value = k === 0 ? 1 : 0;
      this._pass(this.downMat, dst); src = dst;
    }
    for (let k = levels - 2; k >= 0; k--) {
      const base = this[`bd${k}`], dst = this._rt(`bu${k}`, base.width, base.height, { minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter });
      U.tSrc.value = src.texture; U.tBase.value = base.texture; U.uTexel.value.set(1 / src.width, 1 / src.height);
      this._pass(this.upMat, dst); src = dst;
    }
    // 7. auto-exposure, then the finish
    this._adapt(out, opts.autoExposure !== false);
    const key = JSON.stringify(g);
    if (key !== this._lutKey) { this.lut?.dispose(); this.lut = buildGradeLUT(g); this._lutKey = key; }
    // 8. depth of field (half size): the far distance from DOF.start m, fully soft by DOF.full m
    const dofOn = !off.dof && (g.dof ?? 1) > 0;
    this._depthU(F, target, camera, W, H);
    if (dofOn) {
      const Q = this.dofMat.uniforms; this._depthU(Q, target, camera, W, H);
      Q.uDof.value.set(g.dofStart ?? DOF.start, g.dofFull ?? DOF.full, this.T.dofRadius, g.dof ?? 1); F.uDof.value.copy(Q.uDof.value);
      Q.tSrc.value = out.texture; const dofT = this._rt('dofT', W / 2, H / 2, { minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter });
      this._pass(this.dofMat, dofT); F.tDof.value = dofT.texture;
    }
    F.uDofOn.value = dofOn ? 1 : 0;
    F.tSrc.value = out.texture; F.tBloom.value = src.texture; F.tDepth.value = target.depthTexture; F.tLut.value = this.lut; F.uLutOn.value = 1;
    F.uSharp.value.set(opts.sharpen ?? SHARPEN, 1 / W, 1 / H);
    F.uBloomN.value = levels; F.uLook.value.set(opts.bloom ?? g.bloom, (opts.exposure ?? 1) * g.exposure, g.vignette * VIGNETTE_K, g.fringe);
    F.uGrain.value.set(g.grain, this._frame % 997);
    this._pass(this.finishMat, null);
  }

  _adapt(src, on) {
    const F = this.finishMat.uniforms; F.uExpoOn.value = on ? 1 : 0;
    if (!on) { this._expoT = 0; return; }
    const mk = (n) => new THREE.WebGLRenderTarget(n, n, { type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
    this.lumT ||= mk(32); this.exA ||= mk(1); this.exB ||= mk(1);
    const now = performance.now(), dt = this._expoT ? Math.min(.5, (now - this._expoT) / 1000) : 0;
    this.lumMat.uniforms.tSrc.value = src.texture; this._pass(this.lumMat, this.lumT);
    const A = this.adaptMat.uniforms;
    A.tLum.value = this.lumT.texture; A.tPrev.value = this.exA.texture;
    A.uK.value.set(1 - Math.exp(-dt / 1.5), 1 - Math.exp(-dt / 40), this._expoT ? 0 : 1);
    this._pass(this.adaptMat, this.exB);
    [this.exA, this.exB] = [this.exB, this.exA];
    F.tExpo.value = this.exA.texture;
    this._expoT = now;
  }

  /** The passes and their sizes this frame (for the cost ledger and the tests). */
  passes() {
    const [W, H] = this._size, s = this._aoScale(W), out = [['scene', W, H], ['ao+contact', W * s, H * s], ['resolve', W, H], ['taa', W, H]];
    let w = W, h = H; for (let k = 0; k < this.T.bloomLevels; k++) { w /= 2; h /= 2; out.push([`bloom down ${k}`, w, h]); }
    for (let k = this.T.bloomLevels - 2; k >= 0; k--) out.push([`bloom up ${k}`, W / 2 ** (k + 1), H / 2 ** (k + 1)]);
    out.push(['shafts ×2', W / 4, H / 4], ['dof', W / 2, H / 2], ['finish', W, H]);
    return out;
  }

  dispose() {
    for (const k of Object.keys(this)) if (this[k]?.isWebGLRenderTarget) { this[k].depthTexture?.dispose(); this[k].dispose(); this[k] = null; }
    for (const m of [this.aoMat, this.resolveMat, this.taaMat, this.downMat, this.upMat, this.shaftMat, this.lumMat, this.adaptMat, this.dofMat, this.finishMat]) m.dispose();
    this.lut?.dispose(); this.geometry.dispose();
  }
}
