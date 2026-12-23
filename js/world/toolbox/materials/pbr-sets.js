// Toolbox: the PBR surface sets (fidelity plan, steps 3 and 5) — KTX2 textures (textures/ktx2, tools/build_textures.mjs)
// loaded once per renderer, compressed on the GPU, and the GLSL the surface shaders sample them with.
//
//   loadPbrSets(renderer, ['asphalt-worn', 'turf', …])  → Promise<{ [set]: { albedo, nra } }> (shared per renderer)
//   PBR_GLSL                hex-tiled sampling (no visible repeat: three offset samples blended per hexagon cell),
//                           the packed normal (x,y in R,G; z rebuilt), roughness (B) and AO (A)
//
// Each set: albedo (sRGB; A = height) and nra (linear: normal x,y · roughness · AO). A map lists its sets in its JSON
// "assets": { "textures": [...] } (map-definition.js), at most MAP_TEXTURE_MB of them.
import * as THREE from '../../../../vendor/three.js';
import { KTX2Loader } from '../../../../vendor/addons/loaders/KTX2Loader.js';
import { HASH_GLSL } from './glsl-noise.js';   // [review 27 Nov] the shared sin-free hash and value noise

const BASE = new URL('../../../../', import.meta.url);

// neutral stand-ins until a set has loaded (and on Phone, which doesn't load them): mid albedo, flat normal, rough, no AO
const neutral = (rgba, srgb) => { const t = new THREE.DataTexture(new Uint8Array(rgba), 1, 1, THREE.RGBAFormat); t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.needsUpdate = true; return t; };
/** The road surface's set (shared uniforms: every road material reads them; set once the textures arrive). */
export const ROAD_PBR = { albedo: { value: neutral([128, 128, 128, 128], true) }, nra: { value: neutral([128, 128, 230, 255], false) }, on: { value: 0 }, mean: { value: new THREE.Vector3(-1, -1, -1) } };
/** The ground's turf set (lawns, verges, fields near the camera): the same shape as ROAD_PBR. */
export const GROUND_PBR = { albedo: { value: neutral([128, 128, 128, 128], true) }, nra: { value: neutral([128, 128, 230, 255], false) }, on: { value: 0 }, mean: { value: new THREE.Vector3(-1, -1, -1) } };
/** [pixel reads, 4 Dec] (user: "How can we reduce the pixel reads?") the hex tiling — three reads a texture, no visible
 *  repeat — on High and Ultra; on Balanced and lower one read, plainly tiled (the cover colour and the noise over it hide
 *  the 2.5–3.5 m repeat within the 45–60 m the sets show). The world sets it from its level (setPbrHex). */
/** [fidelity2] the rock set (steep faces near the camera, every map): the same shape as ROAD_PBR. */
export const ROCK_PBR = { albedo: { value: neutral([128, 128, 128, 128], true) }, nra: { value: neutral([128, 128, 230, 255], false) }, on: { value: 0 }, mean: { value: new THREE.Vector3(-1, -1, -1) } };
export const PBR_HEX = { value: 1 };
export const setPbrHex = (on) => { PBR_HEX.value = on ? 1 : 0; };
/** The ground's relief and roughness from a set, in a frame laid on the ground (GLSL: after normal_fragment_maps). */
export const PBR_NORMAL_GLSL = /* glsl */`
  if (bfPbrW > 0.) {
    vec3 nw = normalize(transpose(mat3(viewMatrix)) * normal), tw = normalize(vec3(1., 0., 0.) - nw * nw.x), bw = -cross(nw, tw);
    vec3 pw = normalize(tw * bfPbrN.x * .8 + bw * bfPbrN.y * .8 + nw * bfPbrN.z);
    normal = normalize(mix(normal, normalize(mat3(viewMatrix) * pw), bfPbrW));
  }`;
/** The road set a map's profile asks for: worn upstate asphalt, or clean city asphalt. */
export const roadSetFor = (profile) => (profile?.roads === 'worn' ? 'asphalt-worn' : 'asphalt-new');
let manifestP = null;
const perRenderer = new WeakMap();

export function manifest() {
  return (manifestP ||= fetch(new URL('textures/ktx2/manifest.json', BASE)).then((r) => (r.ok ? r.json() : {})).catch(() => ({})));
}

export function loaderFor(renderer) {
  let s = perRenderer.get(renderer);
  if (!s) {
    const loader = new KTX2Loader().setTranscoderPath(new URL('vendor/addons/libs/basis/', BASE).href).detectSupport(renderer);
    s = { loader, sets: new Map() };
    perRenderer.set(renderer, s);
  }
  return s;
}

export function prep(tex, srgb, renderer) {
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
  tex.anisotropy = Math.min(8, renderer.capabilities?.getMaxAnisotropy?.() || 1);
  tex.needsUpdate = true;
  return tex;
}

/** The named sets' textures for this renderer (each loaded once; a set missing from the manifest is skipped). */
export async function loadPbrSets(renderer, names) {
  const m = await manifest(), s = loaderFor(renderer), out = {};
  await Promise.all(names.filter((n) => m[n]).map(async (n) => {
    if (!s.sets.has(n)) {
      s.sets.set(n, Promise.all([
        s.loader.loadAsync(new URL(m[n].albedo.file, BASE).href).then((t) => prep(t, true, renderer)),
        s.loader.loadAsync(new URL(m[n].nra.file, BASE).href).then((t) => prep(t, false, renderer)),
      ]).then(([albedo, nra]) => ({ albedo, nra })));
    }
    out[n] = await s.sets.get(n);
  }));
  // ([pixel reads, High/Ultra 4 Dec] each albedo's mean colour read back once — the shaders take it as a uniform (mean),
  //  not a read of the texture's last mip on every pixel; -1 where the read-back failed: the shader reads it as before)
  for (const n of Object.keys(out)) if (!out[n].mean) { try { out[n].mean = await meanOf(renderer, out[n].albedo); } catch { out[n].mean = null; } }
  return out;
}

/** The texture's mean (its 1×1 mip, linear), read back from a one-texel render. */
async function meanOf(renderer, tex) {
  if (!renderer?.readRenderTargetPixels || globalThis.BF_NO_PBR_MEAN) return null;
  const float = renderer.extensions?.has?.('EXT_color_buffer_float');
  const rt = new THREE.WebGLRenderTarget(1, 1, { type: float ? THREE.FloatType : THREE.HalfFloatType, depthBuffer: false });
  const mat = new THREE.ShaderMaterial({ uniforms: { t: { value: tex } }, depthTest: false, depthWrite: false,
    vertexShader: 'void main() { gl_Position = vec4(position.xy, 0., 1.); }',
    fragmentShader: 'uniform sampler2D t; void main() { gl_FragColor = vec4(textureLod(t, vec2(.5), 12.).rgb, 1.); }' });
  const scene = new THREE.Scene(), cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), mat);
  quad.frustumCulled = false; scene.add(quad);
  const prev = renderer.getRenderTarget();
  // ([perf pass 3] a plain Camera made three throw half-way where the depth is reversed: the mean was lost, and every shadow shader then built twice)
  try { renderer.setRenderTarget(rt); renderer.render(scene, cam); } finally { renderer.setRenderTarget(prev); }
  const px = float ? new Float32Array(4) : new Uint16Array(4);
  if (renderer.readRenderTargetPixelsAsync) await renderer.readRenderTargetPixelsAsync(rt, 0, 0, 1, 1, px); else renderer.readRenderTargetPixels(rt, 0, 0, 1, 1, px);
  const v = float ? [px[0], px[1], px[2]] : [0, 1, 2].map((i) => THREE.DataUtils.fromHalfFloat(px[i]));
  rt.dispose(); mat.dispose(); quad.geometry.dispose();
  return v.every((x) => Number.isFinite(x) && x >= 0) ? new THREE.Vector3(...v) : null;
}

/**
 * GLSL. hexSample(tex, uv): the texture without visible repetition (Mikkelsen's practical hex tiling, the simple blend:
 * three samples at random offsets per hexagonal cell, weighted by the barycentrics, sharpened). pbrSurface(...) unpacks a
 * set at world uv: albedo (linear), height, normal (tangent space), roughness, ao.
 */
export const PBR_GLSL = /* glsl */`
${HASH_GLSL}
  uniform float bfPbrHex;
  float bfPbrHexForce = 0.;   // ([cdb polish, 11 Dec] a material may ask for the hex tiling on any level: graph-road's uRoadHex)
  vec4 hexSample(sampler2D tex, vec2 uv) {
    if (bfPbrHex < .5 && bfPbrHexForce < .5) return texture2D(tex, uv);   // ([pixel reads] Balanced and lower: one read)
    vec2 st = uv * mat2(1., 0., -.57735027, 1.15470054) * 3.4641016;   // skew onto the hex lattice (cells ≈ 1/2 tile)
    vec2 ip = floor(st), f = fract(st);
    vec3 w; vec2 v1, v2, v3;
    float s = f.x + f.y;
    if (s < 1.) { w = vec3(1. - s, f.x, f.y); v1 = ip; v2 = ip + vec2(1., 0.); v3 = ip + vec2(0., 1.); }
    else { w = vec3(s - 1., 1. - f.y, 1. - f.x); v1 = ip + 1.; v2 = ip + vec2(0., 1.); v3 = ip + vec2(1., 0.); }
    w = pow(w, vec3(6.)); w /= (w.x + w.y + w.z);
    vec2 dx = dFdx(uv), dy = dFdy(uv);
    // ([pixel reads, High/Ultra 4 Dec] the two heaviest of the three: the sharpened weights leave the third under ~2 %
    //  almost everywhere — two reads, not three, the same picture)
    if (w.x <= w.y && w.x <= w.z) return (textureGrad(tex, uv + hw22(v2), dx, dy) * w.y + textureGrad(tex, uv + hw22(v3), dx, dy) * w.z) / (w.y + w.z);
    if (w.y <= w.z) return (textureGrad(tex, uv + hw22(v1), dx, dy) * w.x + textureGrad(tex, uv + hw22(v3), dx, dy) * w.z) / (w.x + w.z);
    return (textureGrad(tex, uv + hw22(v1), dx, dy) * w.x + textureGrad(tex, uv + hw22(v2), dx, dy) * w.y) / (w.x + w.y);
  }
  struct PbrSample { vec3 albedo; float height; vec3 normal; float roughness; float ao; };
  PbrSample pbrSurface(sampler2D albedoTex, sampler2D nraTex, vec2 uv) {
    PbrSample o;
    vec4 a = hexSample(albedoTex, uv), n = hexSample(nraTex, uv);
    o.albedo = a.rgb; o.height = a.a;
    vec2 nxy = n.rg * 2. - 1.;
    o.normal = normalize(vec3(nxy, sqrt(max(0., 1. - dot(nxy, nxy)))));
    o.roughness = n.b; o.ao = n.a;
    return o;
  }`;

/** [4 Dec, Long Valley's trim sheet: lv-trim.js] the per-renderer KTX2 loader and the texture settings, for other texture sets. */
export const ktx2Tools = { loaderFor, prep };
