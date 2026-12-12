// A sky for the graph worlds and Endless (and, through SKY_GLSL, the route scenes' sky effect): a dome that follows the camera, its colour running from the
// fog's at the horizon (so the land fades into it without a seam) up to a deeper blue overhead; a glow round the sun;
// and a layer of soft fair-weather cumulus painted in the shader (fbm on a plane at cloud height), drifting slowly
// on the breeze and lit warm on their sun side. One draw call, no textures. (User, 24 Nov: Zwift parity, item 2 —
// "the sky is one flat colour".)
import * as THREE from '../../../../vendor/three.js';
import { NOISE_GLSL } from '../materials/glsl-noise.js';   // [blocks] shared GLSL
import { ATMO_GLSL } from './atmosphere-model.js';

/** The sky's colours, for things that reflect it (the canal): the horizon's and overhead (linear), the sun's. */
export const SKY_REFLECT = { horizon: { value: new THREE.Color('#cfdde8') }, zenith: { value: new THREE.Color('#5d8fd0') }, sun: { value: new THREE.Color('#ffffff') }, sunDir: { value: new THREE.Vector3(0, 1, 0) } };
/**
 * [fidelity2, user 6 Dec: "realistic sky, soft clouds"] The shared sky: single-scattering air (Rayleigh's blue that pales
 * toward the horizon and warms as the sun gets low, Mie's forward glow round the sun — Henyey-Greenstein, g 0.76), the
 * map's haze colour kept for the last few degrees above the horizon (the land still melts into the fog without a seam),
 * and two cloud layers: soft cumulus with a light march toward the sun (lit tops, darker bellies, a silver lining round
 * the sun) and thin high cirrus streaks. bfSky(d, sunDir, horizon, zenith, sunCol, cover, time, night).
 */
export const SKY_GLSL = /* glsl */`
  vec3 bfSkyAir(vec3 d, vec3 sunDir, vec3 horizon, vec3 zenith, vec3 sunCol) {
    float el = max(d.y, 0.), sunEl = sunDir.y;
    // optical depth along the view (thicker toward the horizon): Rayleigh's blue fades to the haze, more so at a low sun
    float od = 1. / (el + .08 * exp(-el * 12.) + .02);
    vec3 ray = zenith * (1.05 - .25 * smoothstep(.0, .9, el));   // (deepest a little below the zenith)
    vec3 air = mix(ray, horizon, 1. - exp(-od * .085));
    // the low sun warms the lower sky on its side and the whole horizon a little (the light came the long way)
    float mu = dot(d, sunDir);
    float low = 1. - smoothstep(.05, .45, sunEl);
    air += sunCol * low * (.18 + .3 * max(mu, 0.)) * exp(-el * 5.);
    // Mie: the forward glow (Henyey-Greenstein, g .76), and the sun's disc
    float g = .76, hg = (1. - g * g) / pow(1. + g * g - 2. * g * mu, 1.5) / (4. * 3.14159);
    air += sunCol * hg * .055;
    air += mix(sunCol, vec3(dot(sunCol, vec3(.333))), .75) * (smoothstep(.99982, .99994, mu) * 8. + smoothstep(.999, .99994, mu) * .6);   // ([cdb polish] near white, soft edged: no green rim)
    return air;
  }
  float bfCloudDensity(vec2 q, float cover, float t) {
    vec2 w = q + vec2(t * .006, t * .0025);
    float n = fbm(w * .9) * .68 + fbm(w * 2.7 + 5.3) * .24 + fbm(w * 7.9 + 11.) * .08;
    return smoothstep(1. - cover * .78, 1.12 - cover * .55, n);
  }
  float bfCloudLo(vec2 q, float cover, float t) {   // (the light march's samples: the big shapes only)
    return smoothstep(1. - cover * .78, 1.12 - cover * .55, fbm((q + vec2(t * .006, t * .0025)) * .9) * .92 + .04);
  }
  vec3 bfSky(vec3 d, vec3 sunDir, vec3 horizon, vec3 zenith, vec3 sunCol, float cover, float t, float night) {
    vec3 col = bfSkyAir(d, sunDir, horizon, zenith, sunCol);
    float mu = max(dot(d, sunDir), 0.);
    if (d.y > .01 && night < .5) {
      // cirrus: thin streaks high up, drawn along the wind
      vec2 cq = d.xz / (d.y + .03) * .8;
      float ci = smoothstep(.55, .85, fbm(vec2(cq.x * .7 + t * .002, cq.y * 3.2))) * smoothstep(.02, .25, d.y) * (.25 + cover * .35);
      col = mix(col, mix(col, vec3(1.) * (.9 + sunCol * .1), .7), ci * .55);
      // cumulus on a plane ~1.5 km up, seen from beneath
      vec2 q = d.xz / (d.y + .05) * 1.6;
      float dens = bfCloudDensity(q, cover, t);
      if (dens > .001) {
        // light: how much cloud lies toward the sun from here (two steps) — lit tops, dark bellies
        vec2 sd2 = normalize(sunDir.xz + 1e-4) * .22;
        float occ = bfCloudLo(q + sd2, cover, t) * .6 + bfCloudLo(q + sd2 * 2.2, cover, t) * .4;
        float lit = exp(-occ * 1.6);
        vec3 shade = mix(horizon, vec3(.58, .62, .7), .55) * (.62 + .25 * sunDir.y);
        vec3 cc = mix(shade, vec3(1.) + sunCol * .25, lit);
        // the silver lining: thin edges round the sun glow
        cc += sunCol * pow(mu, 12.) * (1. - dens) * 1.4;
        float fade = smoothstep(.01, .14, d.y);
        col = mix(col, cc, dens * fade * .95);
      }
    }
    col = mix(col, horizon, smoothstep(.045, .0, d.y));   // the haze's own colour at the horizon: land melts into it
    return col;
  }`;

export function makeSkyDome({ radius = 8000, order = -1000 } = {}) {
  const uniforms = {
    uZenith: { value: new THREE.Color('#5d8fd0') },
    uHorizon: { value: new THREE.Color('#cfdde8') },
    uSunCol: { value: new THREE.Color('#ffffff') },
    uSunDir: { value: new THREE.Vector3(0, 1, 0) },
    uTime: { value: 0 },
    uCloud: { value: .5 },     // cloud cover 0–1
    uNight: { value: 0 },
    // [sky and atmosphere, 8 Dec] the atmosphere model's sky (atmosphere-model.js): its table, on/off, its scale (the
    // sun's intensity: the sky in the lit ground's units), and the clouds' bellies darkened (a more dramatic sky)
    uSkyLut: { value: null }, uSkyLutOn: { value: 0 }, uSkyK: { value: 1 }, uCloudDark: { value: 0 },
  };
  const material = new THREE.ShaderMaterial({
    uniforms, side: THREE.BackSide, depthWrite: false, depthTest: true, fog: false, toneMapped: false,   // (as the flat background was: not tone-mapped)
    vertexShader: /* glsl */`
      varying vec3 vDir;
      void main() {
        vDir = normalize(position);
        vec4 p = projectionMatrix * modelViewMatrix * vec4(position, 1.);
        gl_Position = p.xyww;   // (on the far plane: behind everything)
        // [legacy restore, 12 Dec] a reversed depth buffer's far plane is 0 (toolbox/effects/sky.js: the same fix)
        #ifdef USE_REVERSED_DEPTH_BUFFER
        gl_Position.z = 0.;
        #endif
      }`,
    fragmentShader: /* glsl */`
      uniform vec3 uZenith, uHorizon, uSunCol, uSunDir; uniform float uTime, uCloud, uNight;
      uniform sampler2D uSkyLut; uniform float uSkyLutOn, uSkyK, uCloudDark;
      varying vec3 vDir;
      ${NOISE_GLSL}
      ${ATMO_GLSL}
      // ([cdb polish, 11 Dec] review item 10, "the sun is a small disc with a green ring": the disc's core near white (a warm
      //  colour × 30 clipped channel by channel, red first, and its rim went yellow-green), its edge soft, a small aureole)
      vec3 bfSunDisc(float mu, vec3 sunCol) {
        vec3 w = mix(sunCol, vec3(dot(sunCol, vec3(.333))), .75);
        return w * (smoothstep(.99982, .99994, mu) * 22. + smoothstep(.9990, .99994, mu) * 1.6);
      }
      vec3 bfAirLut(vec3 d, vec3 s) { vec2 uv = atmoUV(d, s); uv = (uv * vec2(47., 63.) + .5) / vec2(48., 64.); return texture2D(uSkyLut, uv).rgb * uSkyK; }
      ${SKY_GLSL
        // ([sky and atmosphere] with the model on: the air from its table, the sun's disc on it; the clouds' bellies
        //  darker; no authored horizon band — the model's own horizon is the haze the land fades into)
        .replace('vec3 col = bfSkyAir(d, sunDir, horizon, zenith, sunCol);', 'vec3 col = uSkyLutOn > .5 ? bfAirLut(d, sunDir) + bfSunDisc(dot(d, sunDir), sunCol) : bfSkyAir(d, sunDir, horizon, zenith, sunCol);')
        .replace('vec3 cc = mix(shade, vec3(1.) + sunCol * .25, lit);', 'vec3 cc = mix(shade * (1. - uCloudDark), (vec3(1.) + sunCol * .25) * (1. + uCloudDark * 1.2), lit);')
        .replace('col = mix(col, horizon, smoothstep(.045, .0, d.y));', 'col = mix(col, horizon, smoothstep(.045, .0, d.y) * (1. - uSkyLutOn));')}
      void main() {
        vec3 d = normalize(vDir);
        // [fidelity2] the shared realistic sky (SKY_GLSL)
        vec3 col = d.y < -.05 ? (uSkyLutOn > .5 ? bfAirLut(normalize(vec3(d.x, -.02, d.z)), normalize(uSunDir)) * .9 : uHorizon * .9) : bfSky(d, normalize(uSunDir), uHorizon, uZenith, uSunCol * (1. - uNight * .85), uCloud, uTime, uNight);
        gl_FragColor = vec4(col, 1.);
        #include <colorspace_fragment>
        // [render wave 1, V1] ±1/255 triangular dither: the sky's long gradient without 8-bit steps where it's drawn
        // straight to an 8-bit target (Balanced, phones); under the HDR path the composite dithers again (harmless)
        { vec2 p = gl_FragCoord.xy; float a = fract(52.9829189 * fract(dot(p, vec2(.06711056, .00583715)))), b = fract(52.9829189 * fract(dot(p + vec2(5.588, 9.231), vec2(.06711056, .00583715))));
          gl_FragColor.rgb += (a + b - 1.) / 255.; }
      }`,
  });
  const mesh = new THREE.Mesh(new THREE.SphereGeometry(radius, 32, 16), material);
  // centred on whichever camera draws it (the world's, a snapshot's)
  mesh.onBeforeRender = (r, sc, cam) => { mesh.position.setFromMatrixPosition(cam.matrixWorld); mesh.updateMatrixWorld(); };   // ([8 Dec] the camera's world position: a cube capture's cameras have a local one, (0, 0, 0))
  // ([perf pass 2, 9 Dec] graph-world's drawn after the solid scene (order: 1), not first: it sits on the far plane and writes no depth,
  //  so drawn first it was shaded under every pixel and then covered — 0.7 ms on the user's Mac; drawn after, the depth
  //  test leaves it only the pixels where the sky shows. Before the grass tufts (order 2), which write no depth either.
  //  The same picture, so no need to draw it at a reduced size.)
  mesh.name = 'Sky'; mesh.frustumCulled = false; mesh.renderOrder = order; mesh.userData.bake = false;   // (graph-world: 1; the endless world keeps -1000)
  return {
    mesh,
    /** A time of day's colours: { sky, fog, sun, night } and the sun's direction. */
    set(t, sunDir, cloud = .5) {
      uniforms.uHorizon.value.set(t.fog);
      // overhead: the time's sky colour, deepened (the old flat colour sat between the two)
      uniforms.uZenith.value.set(t.sky).multiplyScalar(t.night ? .8 : .82);
      uniforms.uSunCol.value.set(t.sun);
      uniforms.uSunDir.value.copy(sunDir);
      uniforms.uNight.value = t.night ? 1 : 0;
      uniforms.uCloud.value = cloud;
      SKY_REFLECT.horizon.value.copy(uniforms.uHorizon.value); SKY_REFLECT.zenith.value.copy(uniforms.uZenith.value); SKY_REFLECT.sun.value.copy(uniforms.uSunCol.value); SKY_REFLECT.sunDir.value.copy(sunDir);
    },
    /** [sky and atmosphere] the atmosphere model's sky (null: the shader's own): k the sun's intensity; cover, dark the
     *  clouds' share and how dark their bellies. The horizon colour (the clouds' shade, the reflections) from the model. */
    setAtmo(atmo, k = 1, { cover = null, dark = 0 } = {}) {
      uniforms.uSkyLutOn.value = atmo ? 1 : 0; uniforms.uSkyLut.value = atmo?.skyTexture || null; uniforms.uSkyK.value = k; uniforms.uCloudDark.value = atmo ? dark : 0;
      if (!atmo) return;
      if (cover != null) uniforms.uCloud.value = cover;
      uniforms.uHorizon.value.copy(atmo.horizon).multiplyScalar(k); uniforms.uZenith.value.copy(atmo.zenith).multiplyScalar(k);
      uniforms.uSunCol.value.copy(atmo.sunColor);
      SKY_REFLECT.horizon.value.copy(uniforms.uHorizon.value); SKY_REFLECT.zenith.value.copy(uniforms.uZenith.value); SKY_REFLECT.sun.value.copy(atmo.sunColor);
    },
    tick(cam, seconds) { uniforms.uTime.value = seconds; },
    dispose() { mesh.geometry.dispose(); material.dispose(); },
  };
}
