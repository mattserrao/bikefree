// The engine's sky: sunlight scattered through real air (worked out once into a small table for the ride's fixed sun), the
// clouds marched offline (tools/showcase/clouds.c), the sun's disc, and the light all of it casts (the environment map).
import * as THREE from '../../vendor/three.js';
import { G, SUN, COMMON } from './lit.js';

const RAY = [5.8e-6, 13.5e-6, 33.1e-6], OZ = [.65e-6, 1.88e-6, .085e-6], MIE = 7.5e-6, HR = 8000, HM = 1300, RE = 6371000, RA = 6431000, E = 21;
const len = (oy, dy) => { const b = oy * dy; return -b + Math.sqrt(b * b - oy * oy + RA * RA); };
function depth(y, mu) {                                                    // [air, haze, ozone] along a ray to space
  const L = len(y, mu), n = 10, o = [0, 0, 0];
  for (let i = 0; i < n; i++) { const t = L * ((i + .5) / n) ** 2, dt = (L * (2 * i + 1)) / (n * n), h = Math.sqrt(y * y + t * t + 2 * y * t * mu) - RE; o[0] += Math.exp(-h / HR) * dt; o[1] += Math.exp(-h / HM) * dt; o[2] += Math.max(0, 1 - Math.abs(h - 25000) / 15000) * dt; }
  return o;
}
const through = (o, c) => Math.exp(-(RAY[c] * o[0] + MIE * 1.1 * o[1] + OZ[c] * o[2]));
/** The sun's colour at the sea. */
export function sunColour() { const o = depth(RE + 20, SUN.y); return new THREE.Color(...[0, 1, 2].map((c) => through(o, c) * E)); }
export function skyTable(W = 128, Hh = 64) {
  const px = new Float32Array(W * Hh * 4), r0 = RE + 20;
  for (let j = 0; j < Hh; j++) {
    const e = j / (Hh - 1), dy = Math.max(.0008, e * e), hz = Math.sqrt(1 - dy * dy);
    for (let i = 0; i < W; i++) {
      const a = ((i + .5) / W) * Math.PI * 2, dx = Math.cos(a) * hz, dz = Math.sin(a) * hz, mu = dx * SUN.x + dy * SUN.y + dz * SUN.z;
      const pr = .0597 * (1 + mu * mu), g = .78, pm = .1194 * ((1 - g * g) * (1 + mu * mu)) / ((2 + g * g) * (1 + g * g - 2 * g * mu) ** 1.5);
      const L = Math.min(len(r0, dy), 400000), n = 22, od = [0, 0, 0], sum = [0, 0, 0];
      for (let k = 0; k < n; k++) {
        const t = L * ((k + .5) / n) ** 2, dt = (L * (2 * k + 1)) / (n * n), y = Math.sqrt(r0 * r0 + t * t + 2 * r0 * t * dy), h = y - RE, mus = (r0 * SUN.y + t * mu) / y;
        const R = Math.exp(-h / HR), M = Math.exp(-h / HM); od[0] += R * dt; od[1] += M * dt; od[2] += Math.max(0, 1 - Math.abs(h - 25000) / 15000) * dt;
        const s = depth(y, mus);
        for (let c = 0; c < 3; c++) { const T = through([od[0] + s[0], od[1] + s[1], od[2] + s[2]], c), Tv = through(od, c); sum[c] += dt * (T * (RAY[c] * R * pr + MIE * M * pm) + Tv * (RAY[c] * R + MIE * M) * .024 * (.6 + SUN.y)); }
      }
      const q = (j * W + i) * 4; for (let c = 0; c < 3; c++) px[q + c] = sum[c] * E; px[q + 3] = 1;
    }
  }
  const t = new THREE.DataTexture(px, W, Hh, THREE.RGBAFormat, THREE.FloatType); const h = new Uint16Array(px.length); for (let i = 0; i < h.length; i++) h[i] = THREE.DataUtils.toHalfFloat(px[i]);
  t.image.data = h; t.type = THREE.HalfFloatType; t.wrapS = THREE.RepeatWrapping; t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true;
  return t;
}

/** The sky as a function of direction, clouds and all (the sky itself, and what the sea reflects). lod softens the clouds. */
export const SKY_GLSL = /* glsl */`
uniform sampler2D uClouds; uniform float uSkyTurn, uNight, uCloudK; uniform vec2 uAurora;      // (uAurora: how bright the northern lights are, and how far they spread: a look's "aurora": [1, 0] [lofoten treatment])
vec3 aurora(vec3 d){ if (d.y < .03) return vec3(0.); vec3 c = vec3(0.); for (int i = 0; i < 18; i++) { float h = 1. + float(i) * .085, t = h / (d.y + .10); vec2 p = d.xz * t * .55; float w = texture2D(uNoise, p * .045 + uTime * vec2(.0011, .0007)).r * 2.6, b = texture2D(uNoise, vec2(p.x * .13 + p.y * .05 + w * .42, p.y * .028 - uTime * .0016)).g, r = smoothstep(.52 - uAurora.y * .10, .60 - uAurora.y * .05, b) * smoothstep(.74 + uAurora.y * .10, .62 + uAurora.y * .05, b), ray = .45 + .9 * texture2D(uNoise, vec2(p.x * 1.7 + w * 3., uTime * .012)).b; if (uAurora.y > 0.) { ray *= mix(1., .35 + 1.5 * texture2D(uNoise, vec2(p.x * .8 - w * 2., uTime * .035)).r, uAurora.y); c += r * ray * vec3(.85, .16, .42) * uAurora.y * exp(-float(i) * 1.1) * .9; } c += r * ray * mix(vec3(.10, .95, .42), vec3(.55, .18, .75), smoothstep(6., 17., float(i))) * exp(-float(i) * .10); } return c * .10 * smoothstep(.03, .22, d.y); }
vec3 skyFull(vec3 d, float lod){ vec3 s = skyLut(d); if (d.y < 0.) return s; float el = asin(clamp(d.y, 0., 1.)); vec2 uv = vec2(atan(d.z, d.x) / PI2x + uSkyTurn + uTime * .0000035, sqrt(el / 1.5707963)); uv.y = clamp(uv.y, .001, .999);
  vec2 px = vec2(.6 / 4096., .6 / 1024.); vec3 c = (textureLod(uClouds, uv + px, lod).rgb + textureLod(uClouds, uv - px, lod).rgb + textureLod(uClouds, uv + vec2(px.x, -px.y), lod).rgb + textureLod(uClouds, uv + vec2(-px.x, px.y), lod).rgb) * .25; { float k = smoothstep(.10, .92, c.b); c.rg *= mix(.8, 1., k); c.b = k; } float dim = 1. - .72 * uLook.w * smoothstep(-.35, .75, -dot(normalize(d.xz + 1e-5), normalize(uSunDir.xz))); vec3 lit = uCloudK * dim * uSunCol * (c.r * c.r * 6. / 3.14159 * .62) + uSkyAmb * c.g * .92; float far = exp(-max(0., 1200. / max(d.y, .02) - 2500.) * .0000165);
  if (uNight > 0.) { vec3 g = floor(d * 210.), f = fract(d * 210.) - .5; float st = hash12(g.xy + g.z * 37.7); s += vec3(.9, .95, 1.1) * step(.9935, st) * smoothstep(.34, .0, length(f)) * (1.2 + 5. * fract(st * 917.)) * smoothstep(.02, .2, d.y) * step(lod, .5) * clamp(uNight * 1.12, 0., 1.); s += aurora(d) * uNight * uAurora.x; } return s * (1. - c.b) + mix(s * c.b, lit, far); }`;

/** The blue hour's sky by height (e: 0 the horizon, 1 overhead) and by how near the sunset's side (w 0–1); and what light is left. */
export function duskAt(e, w) {
  const mix = (a, b, t) => a + (b - a) * t, ss = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); }, low = Math.exp(-e / .055), mid = Math.exp(-e / .22), g = w * w * w, up = ss(.0, .9, e);
  const c = [mix(.040, .0085, up), mix(.092, .030, up), mix(.235, .105, up)], away = (1 - w) * Math.exp(-(((e - .11) / .08) ** 2)); c[0] += .75 * g * low + .085 * w * mid + .050 * away; c[1] += .27 * g * low + .070 * w * mid + .020 * away; c[2] += .055 * g * low + .075 * w * mid + .040 * away; return c;
}
export const DUSK_SUN = [.42, .30, .34];
/** Blue hour: the sun is down where SUN points; a deep blue sky, the last orange low over there, a dim violet band opposite, and what light is left comes from that side. */
function duskSky(k) {
  const h = G.uSky.value.image.data, T = THREE.DataUtils.toHalfFloat, W = 128, a0 = Math.atan2(SUN.z, SUN.x);
  for (let j = 0; j < 64; j++) for (let i = 0; i < W; i++) {
    const q = (j * W + i) * 4, c = duskAt((j / 63) ** 2, .5 + .5 * Math.cos(((i + .5) / W) * Math.PI * 2 - a0));
    for (let n = 0; n < 3; n++) h[q + n] = T(c[n] * k);
  }
  G.uSunCol.value.setRGB(...DUSK_SUN).multiplyScalar(k);
}
/** The sky's average, as the light things in the air take. */
export function skyMean() { const h = G.uSky.value.image.data, f = THREE.DataUtils.fromHalfFloat; let r = 0, g = 0, b = 0, w = 0; for (let j = 8; j < 64; j++) for (let i = 0; i < 128; i++) { const q = (j * 128 + i) * 4, k = j; r += f(h[q]) * k; g += f(h[q + 1]) * k; b += f(h[q + 2]) * k; w += k; } G.uSkyAmb.value.setRGB(r / w, g / w, b / w); }
/** [central park, second round, 24 Dec 2026] A golden hour's sky, a look's own (`amber`: 0–1; 0: the air as it is): amber low towards the sun, peach and rose round the rest of the horizon, a softer blue overhead, the sunlight itself warmer. The light keeps its strength. */
export const amber = { k: 0 };
/** [sleepy hollow, 28 Dec 2026] how bright a night's sky is against its moonlight (a look's `skyK`; 1: as it was): a darker one lets the moon's shadows stand out. `cloudK`: how brightly the moon lights the clouds, `halo`: how wide it glares. A look's `lamp` is the strength of the bike's own lamp at night (3.4; 0: none). */
export const nightSky = { k: 1 };
export function amberAt(e, w) {      // (e: 0 the horizon, 1 overhead; w: 0 away from the sun, 1 towards it) → what red, green and blue are multiplied by, and how much of that colour there is        pure
  const low = Math.exp(-e / .11), mid = Math.exp(-e / .34), g = w * w, warm = [1.30 + .34 * g, .97 - .01 * g, .70 - .36 * g], high = [1.0, .99, .93], c = [0, 1, 2].map((i) => high[i] + (warm[i] - high[i]) * Math.min(1, low + .35 * mid)); return { c, wash: Math.min(1, low * .92 + mid * .30) };
}
/** (h, s: another table and sunlight than the ones in use, the sun where SUN has it) */
export function amberSky(k, h = G.uSky.value.image.data, s = G.uSunCol.value) {
  const F = THREE.DataUtils.fromHalfFloat, T = THREE.DataUtils.toHalfFloat, W = 128, a0 = Math.atan2(SUN.z, SUN.x);
  for (let j = 0; j < 64; j++) for (let i = 0; i < W; i++) {
    const q = (j * W + i) * 4, r = F(h[q]), g = F(h[q + 1]), b = F(h[q + 2]), l = r * .3 + g * .59 + b * .11, { c, wash } = amberAt((j / 63) ** 2, .5 + .5 * Math.cos(((i + .5) / W) * Math.PI * 2 - a0)), n = c[0] * .3 + c[1] * .59 + c[2] * .11;
    [r, g, b].forEach((v, m) => { const to = (v + (l - v) * wash) * c[m] / n * (1 - .10 * wash); h[q + m] = T(v + (to - v) * k); });
  }
  s.setRGB(s.r * (1 + .05 * k), s.g * (1 - .035 * k), s.b * (1 - .20 * k));
}
/** A night's sky out of the day's: how bright r, g, b become at height e (1 the horizon, 0 overhead); and its moonlight.        pure */
export const NIGHT_SUN = [.80, 1.0, 1.42];
export const nightTone = (r, g, b, e, N) => { const l = r * .3 + g * .5 + b * .2; return [(l * .070 + .0045 + .012 * e ** 6) * N, (l * .125 + .0085 + .022 * e ** 6) * N, (l * .27 + .023 + .036 * e ** 6) * N]; };
/** The table, the sun's colour and the sky's average, for where the sun is now. */
export function lightSky() {
  G.uSky.value?.dispose();
  G.uSky.value = skyTable(); G.uSunCol.value.copy(sunColour()); if (G.uNight.value > 0) { const N = G.uNight.value * nightSky.k, h = G.uSky.value.image.data, F = THREE.DataUtils.fromHalfFloat, T = THREE.DataUtils.toHalfFloat, W = 128; for (let j = 0; j < 64; j++) for (let i = 0; i < W; i++) { const q = (j * W + i) * 4, e = 1 - j / 63; nightTone(F(h[q]), F(h[q + 1]), F(h[q + 2]), e, N).forEach((v, n) => { h[q + n] = T(v); }); } G.uSunCol.value.setRGB(...NIGHT_SUN).multiplyScalar(G.uNight.value); }
  if (amber.k > 0 && !(G.uDusk.value > 0) && !(G.uNight.value > 0)) amberSky(amber.k);
  if (G.uDusk.value > 0) duskSky(G.uDusk.value);
  skyMean();
}
export function makeSky(renderer, deck = null, earth = [.030, .050, .045]) {      // (deck: storm-deck.js, for the routes that ask; earth: what the ground gives back of the light; white salt lights things from below)
  lightSky();
  const mat = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, uniforms: { ...G, ...(deck ? { uDeck: deck.DECK } : {}), uDisc: { value: 1 }, uGround: { value: 0 }, uSunset: { value: 0 } },
    vertexShader: 'varying vec3 vD; void main(){ vD = position; vec4 p = projectionMatrix * vec4(mat3(viewMatrix) * position, 1.); gl_Position = p.xyww;\n#ifdef USE_REVERSED_DEPTH_BUFFER\ngl_Position.z = 0.;\n#endif\n }',
    fragmentShader: (deck ? deck.hideDisc : (s) => s)(`${COMMON}${deck ? deck.decked(SKY_GLSL) : SKY_GLSL} varying vec3 vD; uniform float uDisc, uGround, uDusk, uSunset, uHalo;
      void main(){ vec3 d = normalize(vD); vec3 c = skyFull(vec3(d.x, max(d.y, 0.), d.z), 0.); float mu = dot(d, uSunDir);
        float el = asin(clamp(d.y, 0., 1.)); float cov = textureLod(uClouds, vec2(atan(d.z, d.x) / PI2x + uSkyTurn + uTime * .0000035, sqrt(el / 1.5707963)), 0.).b;
        c += (uSunset > .5 ? max(0., 1. - uDusk * 2.) : 1. - step(.001, uDusk)) * uDisc * uSunCol * ((uNight > 0. ? smoothstep(.99988, .99992, mu) * 6. : smoothstep(.99994, .99997, mu) * 60.) + uHalo * (.9 * pow(max(mu, 0.), 900.) + .10 * pow(max(mu, 0.), 60.))) * pow(1. - cov * .98, 3.);
        if (uLook.y > .5 && uGround < .5) { float a = degrees(acos(clamp(-mu, -1., 1.))), k = (a - 40.4) / 2.2, k2 = (53. - a) / 3.4; vec3 b1 = clamp(1.5 - abs(vec3(k) * 4. - vec3(3.3, 2., .7)), 0., 1.) * step(0., k) * step(k, 1.), b2 = clamp(1.5 - abs(vec3(k2) * 4. - vec3(3.3, 2., .7)), 0., 1.) * step(0., k2) * step(k2, 1.); c += uSunCol * (b1 * .030 + b2 * .007 + .004 * smoothstep(40.4, 36., a)) * smoothstep(-.01, .03, d.y) * smoothstep(.62, .25, d.y); }
        if (uGround > .5 && d.y < 0.) c = mix(c, vec3(${earth.map((v) => v.toFixed(3)).join(', ')}) * (uSunCol * .32 + uSkyAmb) , smoothstep(0., -.08, d.y));
        if (uCam.y < uSea - 1.5 && uGround < .5) c = vec3(.006, .085, .115) * uSkyAmb.g * 1.6;
        gl_FragColor = vec4(c, 1.); }`) });
  const mesh = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 32), mat); mesh.name = 'Sky'; mesh.frustumCulled = false; mesh.renderOrder = -5;
  /** The light the sky casts, once the clouds are in. (keep: a light worked out again and again keeps its shaders) */
  let kept = null; const environment = (keep = false) => {
    const pm = keep ? (kept ||= new THREE.PMREMGenerator(renderer)) : new THREE.PMREMGenerator(renderer), s = new THREE.Scene(); mat.uniforms.uDisc.value = 0; mat.uniforms.uGround.value = 1; s.add(mesh);
    const rt = pm.fromScene(s, 0, .1, 10); mat.uniforms.uDisc.value = 1; mat.uniforms.uGround.value = 0; s.remove(mesh); if (!keep) pm.dispose(); return rt;
  };
  return { mesh, environment, sunset(on) { mat.uniforms.uSunset.value = +on; }, dispose() { kept?.dispose(); mesh.geometry.dispose(); mat.dispose(); G.uSky.value?.dispose(); } };
}
