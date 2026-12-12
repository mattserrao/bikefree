// The lake surface: wind ripples (a few travelling wave trains, fading with distance so they never shimmer), the sky
// in the water at grazing angles (Fresnel) and the sun's glitter path — on the world's own water material, so every
// water plane (the main level and each pool) gets it. Options: { ripple: 1 (strength), glint: 1, sky: 0.4 (the most of the sky it shows, at grazing angles) }.
import * as THREE from '../../../../vendor/three.js';
import { anchor } from '../core/shader-patch.js';
import { SWELL, SWELL_GLSL } from './sea-swell.js';   // [Long Valley visual pass, 9 Dec] the sea's swell (off unless the seaSwell effect turns it on)
import { REFLECT as PREV, REFLECT_GLSL as SSR_GLSL } from '../atmosphere/reflect-probe.js';   // [visual rework] the cube capture (High) replaces the screen-space reflections   // [render wave 4] screen-space reflections (from the last frame)   // [review 27 Nov] T8: a missing shader anchor throws

export const waterSurface = {
  install(world, opts = {}) {
    const m = world.mats.water;
    const U = {
      uTime: { value: 0 },
      uSunDir: { value: new THREE.Vector3(0, 1, 0) },
      uSunCol: { value: new THREE.Color(1, 1, 1) },
      uSky: { value: new THREE.Color('#cfdde8') },
      uRipple: { value: opts.ripple ?? 1 },
      uGlint: { value: opts.glint ?? 1 },
      uSkyMix: { value: opts.sky ?? 0.4 },
      // [reflections] the scene mirrored in the water (High and Ultra on laptops and desktops): tReflect, its projective
      // matrix, on (0/1)
      tReflect: { value: null }, uReflectMat: { value: new THREE.Matrix4() }, uReflectOn: { value: 0 },
      uWaterOn: { value: 1 },   // [review 27 Nov] dispose() switches the surface off here (see below)
      uHorizonK: { value: opts.horizon ?? 0 },   // ([cdb polish, 11 Dec] the far sea's horizon line)
    };
    const R = null;   // [visual rework] no planar reflection: the cube capture (atmosphere/reflect-probe.js) on High, the sky elsewhere
    // [review 27 Nov] The wrapper stays on the material for good: dispose() used to put back the onBeforeCompile and
    // cache key from before install, dropping the baked-light and look patches chained on after it (their WeakSets
    // never patch a material twice, so they were lost for good). Off is a uniform now; a second install on the same
    // material swaps in its uniforms (H.U) and recompiles, rather than wrapping again.
    const H = m.userData.bfWater;
    if (H) { H.U = U; m.needsUpdate = true; } else install(m, (m.userData.bfWater = { U }));
    return {
      tick(t) {
        U.uTime.value = t;
        R?.tick();
        if (world.sunDir) U.uSunDir.value.copy(world.sunDir);
        if (world.sun) U.uSunCol.value.copy(world.sun.color).multiplyScalar(Math.min(1.4, world.sun.intensity * 0.5));
        // the sky it mirrors: the sky's own colour, a little toward the horizon's haze
        const bg = world.scene?.background;
        if (bg?.isColor) { U.uSky.value.copy(bg); if (world.scene.fog) U.uSky.value.lerp(world.scene.fog.color, 0.3); }
      },
      /** [perf wave A, #10] the reflection drawn now, whatever the frame (the frame audit counts it) */
      prepass() { R?.tick(true); },
      dispose() { R?.dispose(); U.uWaterOn.value = 0; },
      /** [render wave 4] the planar reflection drawn (High and Ultra on laptops and desktops): the world then needs no SSR */
      planar: !!R,
    };
  },
};

/** The surface's shader patch, chained on the water material's own onBeforeCompile (once per material). */
function install(m, H) {
  const prev = m.onBeforeCompile, prevKey = m.customProgramCacheKey();
  m.onBeforeCompile = (shader, renderer) => {
    prev?.call(m, shader, renderer);
    Object.assign(shader.uniforms, H.U, PREV, SWELL);
    shader.vertexShader = shader.vertexShader
      .replace(anchor('#include <common>'), `#include <common>
varying vec3 bfWaterP;
uniform float uTime;
${SWELL_GLSL}`)
      // [Long Valley visual pass] the swell: the sea's fine grid (seaSwell) displaced, its normal tilted; pools (above the
      // sea's level) and the far plane stay flat
      .replace(anchor('#include <beginnormal_vertex>'), `#include <beginnormal_vertex>
vec3 bfWp0 = (modelMatrix * vec4(position, 1.0)).xyz;
float bfSwH = 0.;
if (uSwellOn > .5 && abs(bfWp0.y - uSeaY) < .5) {
  vec4 bfSw = bfSwell(bfWp0.xz, uTime);
  float bfGf = 1. - smoothstep(320. - 60., 320. - 6., max(abs(bfWp0.x - uGridC.x), abs(bfWp0.z - uGridC.z)));
  bfSwH = bfSw.x * bfGf;
  objectNormal = normalize(vec3(-bfSw.y * bfGf, 1., -bfSw.z * bfGf));
}`)
      .replace(anchor('#include <begin_vertex>'), '#include <begin_vertex>\ntransformed.y += bfSwH;')
      .replace(anchor('#include <project_vertex>'), '#include <project_vertex>\nbfWaterP = (modelMatrix * vec4(transformed, 1.0)).xyz;');
    shader.fragmentShader = shader.fragmentShader
      .replace(anchor('#include <common>'), `#include <common>
varying vec3 bfWaterP;
uniform float uTime, uRipple, uGlint, uSkyMix, uHorizonK;
uniform vec3 uSunDir, uSunCol, uSky;
uniform sampler2D tReflect; uniform mat4 uReflectMat; uniform float uReflectOn, uWaterOn;
${SSR_GLSL}
${SWELL_GLSL}
// a wave train's slope: amplitude a, wave number k (rad/m), along d, at speed c (m/s)
vec2 bfWave(vec2 p, vec2 d, float k, float a, float c) { return d * (a * k * cos(dot(p, d) * k - uTime * c * k)); }`)
      .replace(anchor('#include <opaque_fragment>'), `if (uWaterOn > .5) {

  vec3 V = cameraPosition - bfWaterP; float dist = length(V); V /= dist;
  vec2 p = bfWaterP.xz;
  // the ripples: a long swell and three wind trains, their slopes summed; small ones fade first with distance
  float near = 1.0 / (1.0 + dist / 220.0), fine = 1.0 / (1.0 + dist / 70.0);
  vec2 g = bfWave(p, vec2(0.81, 0.59), 0.19, 0.045, 1.7) * near
         + bfWave(p, vec2(0.28, 0.96), 0.47, 0.026, 1.2) * near
         + bfWave(p, vec2(0.99, -0.12), 0.83, 0.016, 0.9) * near
         + bfWave(p, vec2(-0.56, 0.83), 1.37, 0.010, 0.7) * fine
         + bfWave(p, vec2(0.70, -0.71), 2.31, 0.006, 0.55) * fine
         + bfWave(p, vec2(-0.12, 0.99), 3.73, 0.004, 0.45) * fine;
  // cat's-paws: gusts that roughen patches of the lake and leave others glassy (breaks the trains' regular stripes)
  float gust = 0.55 + 0.45 * sin(p.x * 0.013 + uTime * 0.11 + sin(p.y * 0.017 - uTime * 0.07) * 2.3) * sin(p.y * 0.011 + p.x * 0.004 + uTime * 0.05);
  g *= gust;
  // [Long Valley visual pass] the sea's swell (its slopes) and its foam; the ripples quieter in a calm harbour
  // (the open sea is choppier than a lake: the wind's trains stronger, which breaks up the sky's mirror)
  float bfSea = uSwellOn > .5 && abs(bfWaterP.y - uSeaY) < 2.5 ? 1. : 0.;
  vec4 bfSw = bfSea > .5 ? bfSwell(p, uTime) : vec4(0.);   // (its reads at an explicit level: safe in the branch)
  g = g * mix(1., 2.3 * (1. - .6 * (bfSea > .5 ? bfCoast(p).b : 0.)), bfSea) + bfSw.yz;
  vec3 N = normalize(vec3(-g.x * uRipple, 1.0, -g.y * uRipple));
  float ndv = max(dot(N, V), 0.0), fres = 0.03 + 0.97 * pow(1.0 - ndv, 5.0);
  vec3 mirrored = uSky;
  if (uReflectOn > .5) {
    // the mirrored scene, nudged by the ripples' slope (more up close), the sky where it shows nothing
    vec4 rc = uReflectMat * vec4(bfWaterP, 1.0);
    vec2 ruv = rc.xy / rc.w + N.xz * (0.018 * near + 0.004);
    vec4 rs = texture2D(tReflect, clamp(ruv, 0.002, 0.998));
    mirrored = rs.rgb;   // (the target is cleared to the sky's background: alpha-to-coverage leaves read as specks if blended by alpha)
  }
  // the sun's glitter: a sharp highlight broken up by the ripples (wider and softer for a low sun)
  vec3 R = reflect(-V, N);
  float mirrorK = uReflectOn;
  if (uReflectOn < .5) {
    // [render wave 4] no planar reflection (Balanced and lower, phones): the last frame's picture along the reflected
    // ray, the banks and trees where it finds them, the sky where it doesn't
    // ([8 Dec] user: the sea read as sky — a crisp mirror of the clouds out to the horizon) the capture blurred with the
    // distance (the waves' own roughness, a mip a doubling past ~50 m), and the far sea's mirror a little weaker
    vec4 ssr = bfSSRLod(bfWaterP + vec3(0., .05, 0.), normalize(vec3(R.x, max(R.y, .02), R.z)), clamp(log2(1. + dist / 50.), 0., 5.5));
    mirrored = mix(mirrored, ssr.rgb, ssr.a); mirrorK = ssr.a * (1. - .35 * smoothstep(150., 1500., dist));
  }
  outgoingLight = mix(outgoingLight, mirrored, fres * mix(uSkyMix, max(uSkyMix, 0.75), mirrorK));
  float s = max(dot(R, uSunDir), 0.0);
  float sparkle = smoothstep(0.35, 1.0, sin(p.x * 3.1 + uTime * 2.3) * sin(p.y * 2.7 - uTime * 1.9) + 0.4 * sin(p.x * 7.3 - p.y * 5.9 + uTime * 3.1));
  float glint = pow(s, 600.0) * 9.0 * (0.25 + 1.5 * sparkle * fine + 0.3 * near) + pow(s, 60.0) * 0.07;
  outgoingLight += uSunCol * glint * uGlint;
  if (bfSw.w > .001) {
    // foam: broken up (two scales of moving blotches), lit by the sun and the sky
    float fn = .5 + .5 * sin(p.x * .83 + uTime * .7 + sin(p.y * .61) * 2.) * sin(p.y * 1.13 - uTime * .5 + sin(p.x * .47) * 1.7);
    fn = fn * .6 + .4 * (.5 + .5 * sin(p.x * 2.9 - p.y * 2.3 + uTime * 1.3) * sin(p.y * 3.7 + p.x * 1.1));
    float fa = clamp(bfSw.w * smoothstep(.35, .85, fn + bfSw.w * .3), 0., 1.) * .9;
    vec3 foamC = uSky * .5 + uSunCol * (.3 + .45 * max(uSunDir.y, 0.));
    outgoingLight = mix(outgoingLight, foamC, fa);
    diffuseColor.a = mix(diffuseColor.a, 1., fa);
  }
  diffuseColor.a = mix(diffuseColor.a, 1.0, fres * 0.5);
}
#include <opaque_fragment>`)
      // ([cdb polish, 11 Dec] opts.horizon: the far sea a shade deeper than the haze over it, so a horizon line shows — Côte
      //  des Brumes' sea and sky had merged, review item 40)
      .replace(anchor('#include <fog_fragment>'), '#include <fog_fragment>\n  gl_FragColor.rgb *= 1. - uHorizonK * .14 * smoothstep(600., 3500., length(bfWaterP - cameraPosition));');
  };
  m.customProgramCacheKey = () => `${prevKey}|bf-water-8`;
  m.needsUpdate = true;
}


/**
 * [review 27 Nov] Makes the perspective projection P's near plane the world plane `plane` (what is on its normal's side
 * is kept), for a camera with view matrix `view` (Lengyel's oblique near-plane clipping, as three's Reflector does it).
 * The far plane tilts to pass through the frustum's far corner, so the original view volume above the plane stays in.
 * reversed: P is a reversed-depth matrix (near at z = w, far at z = 0) rather than OpenGL's (-w … w). out: a Vector4
 * scratch. Returns P.
 */
export function obliqueNear(P, plane, view, reversed, out = new THREE.Vector4()) {
  const n = _plane.copy(plane).applyMatrix4(view), e = P.elements;
  const C = out.set(n.normal.x, n.normal.y, n.normal.z, n.constant);   // the plane in view space (the camera on its back side)
  // the far corner on the side away from the plane, in view space (w scaled so that clip w = 1)
  const q = _q.set((Math.sign(C.x) + e[8]) / e[0], (Math.sign(C.y) + e[9]) / e[5], -1, reversed ? e[10] / e[14] : (1 + e[10]) / e[14]);
  if (reversed) {
    // near: row4 - row3 = aC; far (row3 = 0) through q: a = 1 / (C·q)
    C.multiplyScalar(1 / C.dot(q));
    e[2] = -C.x; e[6] = -C.y; e[10] = -1 - C.z; e[14] = -C.w;
  } else {
    // near: row4 + row3 = aC; far (row4 - row3 = 0) through q: a = 2 / (C·q)
    C.multiplyScalar(2 / C.dot(q));
    e[2] = C.x; e[6] = C.y; e[10] = C.z + 1; e[14] = C.w;
  }
  return P;
}
const _plane = new THREE.Plane(), _q = new THREE.Vector4();
