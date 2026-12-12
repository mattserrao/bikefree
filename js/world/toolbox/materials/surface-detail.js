// The scenery's surface detail texture (user, 24 Nov — Zwift parity, item 4: "allow small textures"): one 512 px
// RGBA tile, textures/surface-detail.png (tools/make_surface_textures.py), each channel a grey detail map around 0.5 —
// R asphalt aggregate, G gravel and stone dust, B grass turf, A clapboard siding. The road, path and ground shaders
// multiply their own colour by it near the camera (the palettes stay) and light its slopes from the sun, so the
// surfaces catch the light. A blank (no effect) until the image has loaded; on Light it's never loaded.
import * as THREE from '../../../../vendor/three.js';
import { anchor } from '../core/shader-patch.js';   // [review 27 Nov] T8: a missing shader anchor throws

const blank = new THREE.DataTexture(new Uint8Array([128, 128, 128, 128]), 1, 1, THREE.RGBAFormat); blank.needsUpdate = true;
/** The detail texture (shared uniform) and the sun's direction for its relief (set by the world). */
export const SURFACE = { value: blank };
export const SURFACE_SUN = { value: new THREE.Vector3(.3, .8, .2) };
// [pixel reads, High/Ultra 4 Dec] the same tile as four layers (one a channel), each texel (height, its slope toward +x,
// its slope toward +z): the relief from one read, not three. Built from the image when it loads; until then SURFACE_A_ON
// is 0 and the shaders read the tile as before.
const blankA = new THREE.DataArrayTexture(new Uint8Array([128, 128, 128, 255, 128, 128, 128, 255, 128, 128, 128, 255, 128, 128, 128, 255]), 1, 1, 4); blankA.needsUpdate = true;
export const SURFACE_A = { value: blankA };
export const SURFACE_A_ON = { value: 0 };
/** The uniforms a shader that uses SURFACE_GLSL needs. */
export const surfaceUniforms = () => ({ uSurf: SURFACE, uSurfSun: SURFACE_SUN, uSurfA: SURFACE_A, uSurfAOn: SURFACE_A_ON });
function buildLayers(img, renderer) {
  if (globalThis.BF_NO_SURF_A || typeof document === 'undefined' && typeof OffscreenCanvas === 'undefined') return;
  const W = img.width, H = img.height;
  const cv = typeof OffscreenCanvas !== 'undefined' ? new OffscreenCanvas(W, H) : Object.assign(document.createElement('canvas'), { width: W, height: H });
  const cx = cv.getContext('2d', { willReadFrequently: true }); cx.drawImage(img, 0, 0);
  const src = cx.getImageData(0, 0, W, H).data, out = new Uint8Array(W * H * 4 * 4);
  const at = (x, y, c) => src[(((y + H) % H) * W + ((x + W) % W)) * 4 + c] / 255;
  // (the shader's old taps: 1.5 texels toward +x and toward +z, between texels — the mean of the two either side)
  for (let c = 0; c < 4; c++) for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const h = at(x, y, c), hx = (at(x + 1, y, c) + at(x + 2, y, c)) / 2, hz = (at(x, y + 1, c) + at(x, y + 2, c)) / 2;
    const o = ((c * H + y) * W + x) * 4;
    out[o] = Math.round(h * 255); out[o + 1] = Math.max(0, Math.min(255, Math.round(((h - hx) * 4 + .5) * 255))); out[o + 2] = Math.max(0, Math.min(255, Math.round(((h - hz) * 4 + .5) * 255))); out[o + 3] = 255;
  }
  const t = new THREE.DataArrayTexture(out, W, H, 4);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.NoColorSpace;
  t.anisotropy = Math.min(8, renderer?.capabilities?.getMaxAnisotropy?.() || 1);
  t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.needsUpdate = true;
  SURFACE_A.value = t; SURFACE_A_ON.value = 1;
}
let loading = false;
/** Load the tile (once), with mipmaps and some anisotropy so it doesn't swim at a glancing angle. */
export function loadSurfaceDetail(renderer) {
  if (loading) return; loading = true;
  new THREE.TextureLoader().load(new URL('../../../../textures/surface-detail.png', import.meta.url).href, (t) => {
    t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.NoColorSpace;
    t.anisotropy = Math.min(8, renderer?.capabilities?.getMaxAnisotropy?.() || 1);
    t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.needsUpdate = true;
    SURFACE.value = t;
    try { buildLayers(t.image, renderer); } catch { SURFACE_A_ON.value = 0; }
  });
}

/**
 * GLSL: surfaceDetail(world xz, channel 0–3, tile size m, sun xz, camera distance) → a colour factor around 1:
 * the channel × 2, its relief lit from the sun, faded out by 110 m (its mipmaps would only be mush there).
 */
export const SURFACE_GLSL = /* glsl */`
  uniform vec3 uSurfSun; uniform highp sampler2DArray uSurfA; uniform float uSurfAOn;
  float sdCh(vec4 t, int ch) { return ch == 0 ? t.r : ch == 1 ? t.g : ch == 2 ? t.b : t.a; }
  float surfaceDetail(vec2 xz, int ch, float tile, float dist, float k) {
    float f = (1. - smoothstep(40., 140., dist)) * k;
    if (f <= 0.) return 1.;
    // ([Mac fix, 8 Dec] the layered tile only — the flat tile's three-read path and its texture unit are gone: Apple GPUs
    //  give a shader 16 units, and the ground had reached 19. Until the layers are built the surfaces go without detail.)
    if (uSurfAOn < .5) return 1.;
    vec2 uv = xz / tile;
    vec3 t = texture(uSurfA, vec3(uv, float(ch))).rgb;
    float reliefA = clamp(1. + (((t.g - .5) * .25) * uSurfSun.x + ((t.b - .5) * .25) * uSurfSun.z) * 3.5, .75, 1.25);
    return mix(1., (.3 + t.r * 1.4) * reliefA, f);
  }`;

/**
 * Patch a vertex-coloured lit material with the surface texture (chaining any onBeforeCompile it has): turf where the
 * colour's green, grit and gravel where it isn't. For verges, ditches, shoulders and banks.
 */
export function withSurfaceDetail(m, key = 'sd') {
  const prev = m.onBeforeCompile, prevKey = m.customProgramCacheKey?.() || '';
  m.onBeforeCompile = (shader, r) => {
    prev?.call(m, shader, r);
    Object.assign(shader.uniforms, surfaceUniforms());
    // ([cdb polish 2, 12 Dec] review item 21, "smeared, stretched texture") the tile laid in the face's own plane — a wall's
    //  across and up, a top's x and z — not x and z shifted by the height, which on a wall ran the grit out into long streaks
    shader.vertexShader = shader.vertexShader.replace(anchor('#include <common>'), '#include <common>\nvarying vec3 vSW; varying vec3 vSN;')
      .replace(anchor('#include <begin_vertex>'), '#include <begin_vertex>\nvSW = (modelMatrix * vec4(transformed, 1.)).xyz; vSN = abs(mat3(modelMatrix) * objectNormal);');
    shader.fragmentShader = shader.fragmentShader.replace(anchor('#include <common>'), '#include <common>\nvarying vec3 vSW; varying vec3 vSN;\n' + SURFACE_GLSL)
      .replace(anchor('#include <color_fragment>'), `#include <color_fragment>
        { bool green = diffuseColor.g > diffuseColor.r * 1.12 && diffuseColor.g > diffuseColor.b * 1.3;
          vec2 sdP = vSN.y > .55 * length(vSN) ? vSW.xz : vSN.x > vSN.z ? vSW.zy : vSW.xy;
          // ([cdb polish 2] the grit far fainter on a pale surface — snow, sand: it read as a speckled dark band beside the road)
          float sdL = dot(diffuseColor.rgb, vec3(.2126, .7152, .0722));
          diffuseColor.rgb *= surfaceDetail(sdP, green ? 2 : 1, 3., length(vSW - cameraPosition), green ? .85 : .7 * (1. - .7 * smoothstep(.28, .6, sdL))); }`);
  };
  m.customProgramCacheKey = () => `${prevKey}|${key}-surf2`;
  return m;
}
