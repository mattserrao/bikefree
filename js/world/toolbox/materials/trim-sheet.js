// Toolbox: the trim sheet (Osnabrück detail pass, 4 Dec 2026). One KTX2 atlas of 4 × 4 cells (textures/ktx2/os-trim-*.ktx2, baked
// by tools/make_osnabrueck_trims.py): brick, sandstone, plaster, half-timber, clay pantile, slate, verdigris copper, the works'
// panel wall and its base with the roller door, setts, slab paving, leaf litter, granite kerb, banner cloth, river wall.
//
//   Balanced, High (and the Light tier: none)  ONE read of the albedo atlas per surface: a colour factor (about 1) the surface's
//                    own vertex colour is multiplied by, so the palettes stay and the courses, joints, seams and patina ride
//                    on top. The factor's alpha is a weathering pattern: scaled by the baked stain a corner carries
//                    (tools/blender/osnabrueck/kitlib.py: ray-cast occlusion, run-off under ledges, soot low down).
//   Ultra            plus ONE read of the nra atlas (normal x,y · roughness · AO), loaded lazily (~2.7 MB) once the tier is Ultra.
// The texture is addressed from the surface itself (the tile's metres along the face and up it), so a wall's brick courses run on
// from one face to the next whatever kit or building drew it; a cell is sampled with its own gutter and a clamped gradient, and
// fades to its mean (the factor 1) when a pixel covers a couple of texels — far off the surface is its plain colour, no read.
//
//   installTrimSheet(renderer, quality)       load (and, from 'ultra', the nra) — shared, once per renderer
//   setTrimQuality(quality)                    the tier changed
//   withTrimSheet(material, { kit: true })     a MeshStandardMaterial with vertex colours + the aTS attribute (a kit's trim cell,
//                                              stain; height above its foot), merged by city.kitBuilder()
//   TRIM_GLSL                                  tsFactor(...) for any shader (the building kit's facades use it)
import * as THREE from '../../../../vendor/three.js';
import { anchor } from '../core/shader-patch.js';
import { loaderFor, manifest, prep } from './pbr-sets.js';

const BASE = new URL('../../../../', import.meta.url);
/** Metres a cell's tile covers (tools/make_osnabrueck_trims.py TILE_M: keep the two in step). */
export const TRIM_TILE_M = [1, 1, 1.6, 1, 2.4, .96, 1, 1.2, 6, 6, 1.6, 2, 2, 1.6, 1, 1.6];
/** The metres a pixel covers at which each cell is gone (its finest structure under about a pixel and a half): it fades to its mean, 1. */
export const TRIM_FADE_M = [1, .055, .18, .5, .12, .09, .08, .25, .6, .35, .06, .2, .08, .2, .1, .2];
export const TRIM_CELL = { none: 0, brick: 1, sandstone: 2, plaster: 3, timber: 4, pantile: 5, slate: 6, copper: 7, works: 8, worksBase: 9, setts: 10, slabs: 11, leaves: 12, kerb: 13, banner: 14, riverWall: 15 };

const neutral = (rgba, srgb) => { const t = new THREE.DataTexture(new Uint8Array(rgba), 1, 1, THREE.RGBAFormat); t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.needsUpdate = true; return t; };
/** Shared uniforms: every trim-sheet material reads these (on: the albedo atlas has arrived; ultra: the nra has). */
export const TRIM = { albedo: { value: neutral([128, 128, 128, 0], true) }, nra: { value: neutral([128, 128, 255, 255], false) }, on: { value: 0 }, ultra: { value: 0 } };
export const trimUniforms = () => ({ uTsA: TRIM.albedo, uTsN: TRIM.nra, uTsOn: TRIM.on, uTsUltra: TRIM.ultra });

let want = 'balanced', started = null, rendererRef = null, ultraP = null;
const isUltra = (q) => q === 'ultra';
/** Load the atlas for this renderer (not on Light); the nra only on Ultra. */
export function installTrimSheet(renderer, quality) {
  want = quality; rendererRef = renderer;
  if (quality === 'low' || globalThis.BF_NO_TRIM) return Promise.resolve(false);
  started ||= manifest().then((m) => {
    if (!m['os-trim']) return false;
    return loaderFor(renderer).loader.loadAsync(new URL(m['os-trim'].albedo.file, BASE).href).then((t) => {
      prep(t, true, renderer); t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; TRIM.albedo.value = t; TRIM.on.value = 1; return true;
    });
  }).catch((e) => { console.warn(`trim sheet: ${e.message}`); return false; });
  // (Ultra: resolved once its nra is in too; globalThis.__bfTrimReady is what tools/snap_scene.mjs waits for)
  return started.then((ok) => { setTrimQuality(quality); return ultraP ? ultraP.then(() => ok) : ok; }).then((ok) => { globalThis.__bfTrimReady = true; return ok; });
}
/** The tier changed (or the albedo arrived): Ultra loads and turns on the nra. */
export function setTrimQuality(quality) {
  want = quality;
  TRIM.ultra.value = isUltra(quality) && TRIM.nra.value.image && TRIM.nra.value.isCompressedTexture ? 1 : 0;
  if (isUltra(quality) && !ultraP && rendererRef && !globalThis.BF_NO_TRIM_ULTRA) {
    ultraP = manifest().then((m) => (m['os-trim'] ? loaderFor(rendererRef).loader.loadAsync(new URL(m['os-trim'].nra.file, BASE).href) : null)).then((t) => {
      if (!t) return;
      prep(t, false, rendererRef); t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; TRIM.nra.value = t; TRIM.ultra.value = isUltra(want) ? 1 : 0;
    }).catch((e) => { console.warn(`trim sheet (Ultra): ${e.message}`); ultraP = null; });
  }
}

/** GLSL: the cell's metres, the atlas read and the factor. Needs the uniforms of trimUniforms(). */
export const TRIM_GLSL = /* glsl */`
  uniform sampler2D uTsA; uniform sampler2D uTsN; uniform float uTsOn; uniform float uTsUltra;
  const float TS_M[16] = float[16](${TRIM_TILE_M.map((v) => v.toFixed(2)).join(', ')});
  const float TS_F[16] = float[16](${TRIM_FADE_M.map((v) => v.toFixed(3)).join(', ')});
  // the atlas address of a point in cell id at tile coordinates q (1 = one tile): a 448 px tile inside its 32 px gutter
  vec2 tsUv(int id, vec2 q) { vec2 f = fract(q); return (vec2(float(id & 3), float(id >> 2)) + (32. + vec2(f.x, 1. - f.y) * 448.) / 512.) * .25; }
  vec4 tsTex(sampler2D t, int id, vec2 q, vec2 dqx, vec2 dqy) {
    const float K = 448. / 512. * .25;
    vec2 gx = vec2(dqx.x, -dqx.y) * K, gy = vec2(dqy.x, -dqy.y) * K;
    const float lim = 64. / 2048.;   // (never past the sixth mip: the 32 px gutter holds)
    float lx = length(gx), ly = length(gy);
    if (lx > lim) gx *= lim / lx; if (ly > lim) gy *= lim / ly;
    return textureGrad(t, tsUv(id, q), gx, gy);
  }
  // how much of the cell shows: all of it while a pixel covers under a third of the cell's fade metres, none at them (the mean, 1, is what's left)
  float tsFade(int id, vec2 dqx, vec2 dqy) { return 1. - smoothstep(TS_F[id] * .33, TS_F[id], max(length(dqx), length(dqy)) * TS_M[id]); }
`;

/** The kit material's shader: aTS (x: cell + stain/256, y: height above the kit's foot) → the factor, on the diffuse colour. */
const KIT_COMMON = /* glsl */`
  attribute vec2 aTS; flat varying float vTsId; varying float vTsStain; varying float vTsH; varying vec3 vTsP; varying vec3 vTsN;
`;
const KIT_FRAG_COMMON = /* glsl */`
  flat varying float vTsId; varying float vTsStain; varying float vTsH; varying vec3 vTsP; varying vec3 vTsN;
  float gTsW = 0.; float gTsRough = .8; vec3 gTsNv = vec3(0., 0., 1.);
`;
const KIT_COLOR = /* glsl */`
  gTsW = 0.;
  if (uTsOn > .5 && vTsId > .5) {
    int id = int(vTsId + .5);
    // (aTS.y < -500: a surface that has no kit foot — a river wall or a quay from the city's own builders: the height is the world's, less the level carried in it, (−1000 − level))
    bool kitH = vTsH > -500.;
    float hh = kitH ? vTsH : vTsP.y + vTsH + 1000.;
    bool river = id == 15; if (river) id = 2;
    vec3 wn = normalize(vTsN);
    bool wall = abs(wn.y) < .45;
    vec3 tt = abs(wn.y) > .99 ? vec3(1., 0., 0.) : normalize(cross(vec3(0., 1., 0.), wn));
    vec3 bb = cross(wn, tt);
    vec2 m = vec2(dot(vTsP, tt), wall ? hh : dot(vTsP, bb));   // (a wall's courses start at its foot)
    if (id == 8 && kitH && vTsH < 4.3 && wall) id = 9;           // the works' base: the roller doors
    vec2 q = m / TS_M[id], dqx = dFdx(q), dqy = dFdy(q);
    float k = tsFade(id, dqx, dqy);
    if (k > .003) {
      vec4 a = tsTex(uTsA, id, q, dqx, dqy);
      vec3 f = mix(vec3(1.), a.rgb * 2., k);
      // leaf litter at the foot of a plain wall (a second read in that band only)
      if (wall && kitH && vTsH < .5 && (id == 1 || id == 2 || id == 3)) {
        vec2 ql = m / TS_M[12];
        vec3 lf = tsTex(uTsA, 12, ql, dFdx(ql), dFdy(ql)).rgb * 2.;
        f = mix(f, f * lf, (1. - smoothstep(.12, .5, vTsH)) * k);
      }
      // a river or quay wall: dark and wet at the water, a band of moss (in the stain's streaks) above it
      if (river) {
        float wet = 1. - smoothstep(-.15, .4, hh);
        float moss = (1. - smoothstep(.3, 1.3, hh)) * smoothstep(.15, .6, a.a + .25);
        f *= mix(vec3(1.), vec3(.66, .8, .5), moss * .8) * (1. - wet * .42);
      }
      diffuseColor.rgb *= f * (1. - clamp(vTsStain * a.a * .6, 0., .6) * k);
      if (uTsUltra > .5) {
        vec4 n = tsTex(uTsN, id, q, dqx, dqy);
        vec2 nxy = n.rg * 2. - 1.;
        vec3 pw = normalize(tt * nxy.x + bb * nxy.y + wn * sqrt(max(0., 1. - dot(nxy, nxy))));
        gTsNv = normalize((viewMatrix * vec4(pw, 0.)).xyz); gTsRough = river ? mix(n.b, .35, 1. - smoothstep(-.15, .5, hh)) : n.b; gTsW = k;
        diffuseColor.rgb *= mix(1., n.a, .45 * k);
      }
    }
  }
`;

export function withTrimSheet(m, key = 'ts') {
  const prev = m.onBeforeCompile, prevKey = m.customProgramCacheKey?.() || '';
  m.onBeforeCompile = (shader, r) => {
    prev?.call(m, shader, r);
    Object.assign(shader.uniforms, trimUniforms());
    shader.vertexShader = shader.vertexShader
      .replace(anchor('#include <common>'), `#include <common>\n${KIT_COMMON}`)
      .replace(anchor('#include <worldpos_vertex>'), `#include <worldpos_vertex>
        vTsId = floor(aTS.x + 1e-3); vTsStain = (aTS.x - vTsId) * 256. / 255.; vTsH = aTS.y;
        vTsP = (modelMatrix * vec4(transformed, 1.)).xyz; vTsN = normalize(mat3(modelMatrix) * objectNormal);`);
    shader.fragmentShader = shader.fragmentShader
      .replace(anchor('#include <common>'), `#include <common>\n${TRIM_GLSL}\n${KIT_FRAG_COMMON}`)
      .replace(anchor('#include <color_fragment>'), `#include <color_fragment>\n${KIT_COLOR}`)
      .replace(anchor('#include <roughnessmap_fragment>'), `#include <roughnessmap_fragment>\n if (gTsW > 0.) roughnessFactor = mix(roughnessFactor, gTsRough, gTsW);`)
      .replace(anchor('#include <normal_fragment_maps>'), `#include <normal_fragment_maps>\n if (gTsW > 0.) normal = normalize(mix(normal, gTsNv, gTsW * .85));`);
  };
  m.customProgramCacheKey = () => `${prevKey}|${key}-kit1`;
  return m;
}

// ---------------------------------------------------------------------------------------------- the ground
/**
 * A ground surface (streets, paving, sidewalks, paths) from the atlas by world position: cell `cell` (10 setts, 11 slabs) —
 * one read, Ultra's normal and roughness a second. opts.base: a colour (hex) that stands for the material's own map (the
 * map isn't read where the atlas is on: still one read, not two). opts.kerb: the material has the attributes aW (the walk's
 * full width, m; 0 where it's no street's) and uv.x across it: a granite kerb at the road edge (2.5 m in from the outer edge:
 * city.js ribbons walks 5 m wider than their street) and the autumn's leaves swept against it, in the 0.55 m beside it.
 */
export function withTrimGround(m, { cell, base = null, kerb = false, key = 'tg' } = {}) {
  const prev = m.onBeforeCompile, prevKey = m.customProgramCacheKey?.() || '';
  const lin = base ? new THREE.Color(base) : null;
  m.onBeforeCompile = (shader, r) => {
    prev?.call(m, shader, r);
    Object.assign(shader.uniforms, trimUniforms());
    shader.vertexShader = shader.vertexShader
      .replace(anchor('#include <common>'), `#include <common>\nvarying vec3 vTgP;${kerb ? '\nattribute float aW; varying float vTgD;' : ''}`)
      .replace(anchor('#include <worldpos_vertex>'), `#include <worldpos_vertex>\n vTgP = (modelMatrix * vec4(transformed, 1.)).xyz;${kerb ? '\n vTgD = aW > .5 ? min(uv.x, 1. - uv.x) * aW : -1.;' : ''}`);
    let fs = shader.fragmentShader.replace(anchor('#include <common>'), `#include <common>\n${TRIM_GLSL}\nvarying vec3 vTgP;${kerb ? '\nvarying float vTgD;' : ''}\nfloat gTgW = 0.; float gTgRough = .9; vec3 gTgNv = vec3(0., 0., 1.);`);
    if (lin) fs = fs.replace(anchor('#include <map_fragment>'), `if (uTsOn > .5) { diffuseColor.rgb *= vec3(${lin.r.toFixed(4)}, ${lin.g.toFixed(4)}, ${lin.b.toFixed(4)}); } else {\n#include <map_fragment>\n}`);
    fs = fs.replace(anchor('#include <color_fragment>'), `#include <color_fragment>
      gTgW = 0.;
      if (uTsOn > .5) {
        int id = ${cell};
        vec2 m = vec2(vTgP.x, -vTgP.z), q = m / TS_M[id], dqx = dFdx(q), dqy = dFdy(q);
        float k = tsFade(id, dqx, dqy);
        float tgD = ${kerb ? 'vTgD' : '-1.'};
        float kmask = (tgD > 2.34 && tgD < 2.52) ? 1. : 0.;
        float leafy = (tgD > 1.9 && tgD <= 2.34) ? 1. : 0.;
        if (kmask > .5) { id = 13; q = vec2(vTgP.x + vTgP.z, tgD * 3.) / TS_M[13]; dqx = dFdx(q); dqy = dFdy(q); k = tsFade(id, dqx, dqy); }
        if (k > .003) {
          vec4 a = tsTex(uTsA, id, q, dqx, dqy);
          vec3 f = mix(vec3(1.), a.rgb * 2., k);
          if (kmask > .5) diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.34, .34, .35), .8) * f;
          else {
            if (leafy > .5) { vec2 ql = m / TS_M[12]; vec3 lf = tsTex(uTsA, 12, ql, dFdx(ql), dFdy(ql)).rgb * 2.; f *= mix(vec3(1.), lf, smoothstep(1.9, 2.1, tgD)); }
            diffuseColor.rgb *= f;
          }
          if (uTsUltra > .5) {
            vec4 n = tsTex(uTsN, id, q, dqx, dqy);
            vec2 nxy = n.rg * 2. - 1.;
            vec3 pw = normalize(vec3(nxy.x, sqrt(max(0., 1. - dot(nxy, nxy))), -nxy.y));
            gTgNv = normalize((viewMatrix * vec4(pw, 0.)).xyz); gTgRough = n.b; gTgW = k;
            diffuseColor.rgb *= mix(1., n.a, .4 * k);
          }
        }
      }`);
    fs = fs.replace(anchor('#include <roughnessmap_fragment>'), '#include <roughnessmap_fragment>\n if (gTgW > 0.) roughnessFactor = mix(roughnessFactor, gTgRough, gTgW);')
      .replace(anchor('#include <normal_fragment_maps>'), '#include <normal_fragment_maps>\n if (gTgW > 0.) normal = normalize(mix(normal, gTgNv, gTgW * .8));');
    shader.fragmentShader = fs;
  };
  m.customProgramCacheKey = () => `${prevKey}|${key}-${cell}-${kerb ? 'k' : 'p'}-${base || 'nomap'}`;
  return m;
}
