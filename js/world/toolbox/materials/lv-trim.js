// Toolbox: Long Valley's trim sheet (Project doc claude/long-valley-plan.md §4, built 4 Dec 2026; user: "full PBR texture sets
// on the Ultra tier only", the other tiers cheap — about one trim-sheet read a surface, the pixel-reads work of v0.17.14 kept).
//
// One 1024 px atlas of sixteen 256 px cells (tools/longvalley/make_trims.py: granite, lichen, sandstone strata, lime-wash,
// slate, soot brick, ashlar, timber, cobble, sett, gravel, deck, iron, windows, boat clinker, cliff), baked procedurally and
// encoded to KTX2 (tools/longvalley/build_lv_textures.mjs, textures/ktx2/manifest-longvalley.json):
//   Balanced, High   lv-trimlite   ONE read: normal x,y · detail luminance (the cell's mean = 0.5) · roughness
//   Ultra            lv-trim-albedo + lv-trim-nra: the colour as a ratio to the cell's mean (the palette stays), the
//                    normal, roughness and AO — two reads; loaded lazily after the base (the base is on screen first)
//   Light (low)      nothing is loaded or read: the vertex colours as before
// The surfaces carry no UV of their own: the kits write theirs (kitlib.py: the box projection in metres) and the procedural
// parts' are projected by projectTrimUVs; each vertex's `aTrim` is (cell + 1, the waterline's height or −1000): a quay, a
// lock chamber or the aqueduct's trough has its algae band and wet stone at the water's own level (a pound's), by height.
//
//   trimMaterial(base, night)        a copy of the lit vertex-colour material, with the trim sheet in its shader
//   projectTrimUVs(builder)          the box projection of the procedural vertices' UV (a MeshBuilder with aTrim: 2)
//   loadTrimSheet(renderer, { ultra })   load the textures (once per renderer); sets TRIM.level (0 none, 1 base, 2 Ultra)
//   TRIM_GLSL                        bfTrimRead(cell, uvM, dFdx(uvM), dFdy(uvM)): the sheet's sample for other materials (the
//                                    road's setts, the pillars' rock)
import * as THREE from '../../../../vendor/three.js';
import { anchor } from '../core/shader-patch.js';
import { ktx2Tools } from './pbr-sets.js';

export const TRIM_CELLS = ['granite', 'lichen', 'sandstone', 'limewash', 'slate', 'sootbrick', 'ashlar', 'timber', 'cobble', 'sett', 'gravel', 'deck', 'iron', 'windows', 'boat', 'cliff'];
/** The cell + 1 of a trim name (0: none). */
export const trimId = (name) => (name === 'glass' ? GLASS : TRIM_CELLS.indexOf(name) + 1);
/** The id of lit glazing (no cell: dark glass by day, a warm pane at night — a kit's window boxes, a lantern's lens). */
export const GLASS = 17;
export const TILE_M = [2.0, 2.0, 4.0, 2.5, 1.2, 1.5, 2.0, 1.0, 1.5, 1.2, 1.5, 2.0, 1.0, 4.0, 1.0, 6.0];
const BASE = new URL('../../../../', import.meta.url);
const NONE = -1000;

const neutral = (rgba, srgb) => { const t = new THREE.DataTexture(new Uint8Array(rgba), 1, 1, THREE.RGBAFormat); t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.needsUpdate = true; return t; };
/** The shared state (every Long Valley material reads these; set as the textures arrive). level: 0 plain, 1 base, 2 Ultra. */
export const TRIM = {
  level: { value: 0 },
  lite: { value: neutral([128, 128, 128, 200], false) },
  albedo: { value: neutral([128, 128, 128, 255], true) },
  nra: { value: neutral([128, 128, 255, 255], false) },
  mean: { value: Array.from({ length: 16 }, () => new THREE.Vector3(.2, .2, .2)) },
  tile: { value: Float32Array.from(TILE_M) },
  cloud: { value: neutral([128, 128, 128, 128], false) },   // the distance: the cloud sea's octaves and the horizon ring's ranges (level 1+)
  ridge: { value: neutral([0, 0, 0, 255], false) },
  dist: { value: 0 },
  fade: { value: new THREE.Vector2(45, 210) },   // (metres: full strength to none; Ultra's reach is set longer on load)
};
export const trimUniforms = () => ({ uTrimLevel: TRIM.level, uTrimLite: TRIM.lite, uTrimAlb: TRIM.albedo, uTrimNra: TRIM.nra, uTrimMean: TRIM.mean, uTrimTile: TRIM.tile, uTrimFade: TRIM.fade });

let manifestP = null, litePromise = null, ultraPromise = null;
const manifest = () => (manifestP ||= fetch(new URL('textures/ktx2/manifest-longvalley.json', BASE)).then((r) => (r.ok ? r.json() : null)).catch(() => null));

/**
 * Load the sheet for a renderer. The base (lite) first — TRIM.level 1; with ultra, the albedo and normal sets after it, a
 * moment later (`delayMs`: the first frames aren't made to wait) — TRIM.level 2. Not called on Light (phones): the sheet
 * stays at level 0 and the shaders read nothing.
 */
export function loadTrimSheet(renderer, { ultra = false, delayMs = 2500 } = {}) {
  const prep = (t, srgb) => ktx2Tools.prep(t, srgb, renderer);
  litePromise ||= manifest().then(async (m) => {
    if (!m) return false;
    TRIM.mean.value.forEach((v, i) => { const c = m.mean?.[i]; if (c) v.set(Math.max(c[0], .01), Math.max(c[1], .01), Math.max(c[2], .01)); });
    const { loader } = ktx2Tools.loaderFor(renderer);
    const t = await loader.loadAsync(new URL(m.files['lv-trimlite'].file, BASE).href);
    prep(t, false); t.generateMipmaps = false;
    TRIM.lite.value = t; TRIM.level.value = Math.max(TRIM.level.value, 1);
    if (m.files['lv-cloud'] && m.files['lv-ridge']) {
      const [c, r] = await Promise.all([loader.loadAsync(new URL(m.files['lv-cloud'].file, BASE).href), loader.loadAsync(new URL(m.files['lv-ridge'].file, BASE).href)]);
      for (const x of [c, r]) { prep(x, false); x.wrapS = THREE.RepeatWrapping; x.wrapT = x === c ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping; }
      TRIM.cloud.value = c; TRIM.ridge.value = r; TRIM.dist.value = 1;
    }
    return true;
  }).catch(() => false);
  if (ultra) ultraPromise ||= litePromise.then((ok) => (ok ? new Promise((res) => setTimeout(res, delayMs)) : false)).then(async (ok) => {
    if (ok === false) return false;
    const m = await manifest(), { loader } = ktx2Tools.loaderFor(renderer);
    const [a, n] = await Promise.all([loader.loadAsync(new URL(m.files['lv-trim-albedo'].file, BASE).href), loader.loadAsync(new URL(m.files['lv-trim-nra'].file, BASE).href)]);
    TRIM.albedo.value = prep(a, true); TRIM.nra.value = prep(n, false);
    TRIM.fade.value.set(70, 300); TRIM.level.value = 2;
    return true;
  }).catch(() => false);
  return litePromise;
}
/** Back to plain (a world's disposal, or a switch to Light). */
export function resetTrim() { TRIM.level.value = 0; TRIM.dist.value = 0; }

/**
 * GLSL: the sheet's sample at a cell for a UV in metres (and its screen derivatives, taken by the caller outside any branch).
 * Inside the cell the tile repeats by fract() with the gradients passed, so no seam at the wrap; the level of detail is capped at
 * the cell's 8-texel mip so a bilinear read never reaches the neighbour. One read on the base levels, two on Ultra.
 */
export const TRIM_GLSL = /* glsl */`
  uniform float uTrimLevel; uniform sampler2D uTrimLite, uTrimAlb, uTrimNra; uniform vec3 uTrimMean[16]; uniform float uTrimTile[16]; uniform vec2 uTrimFade;
  struct BfTrim { vec3 mul; vec2 nxy; float rough; float ao; float pane; };
  BfTrim bfTrimReadCap(int cell, vec2 uvM, vec2 dux, vec2 duy, float capTexels) {
    BfTrim o;
    float tile = uTrimTile[cell];
    vec2 org = vec2(float(cell - (cell / 4) * 4), float(cell / 4)) * .25;
    vec2 auv = org + (4. + fract(uvM / tile) * 248.) / 1024.;
    vec2 gx = dux / tile * (248. / 1024.), gy = duy / tile * (248. / 1024.);
    float gl = max(length(gx), length(gy)), cap = capTexels / 1024.;
    if (gl > cap) { gx *= cap / gl; gy *= cap / gl; }
    if (uTrimLevel > 1.5) {
      vec4 a = textureGrad(uTrimAlb, auv, gx, gy), r = textureGrad(uTrimNra, auv, gx, gy);
      o.mul = clamp(a.rgb / uTrimMean[cell], vec3(.25), vec3(2.6)); o.nxy = r.rg * 2. - 1.; o.rough = r.b; o.ao = r.a; o.pane = 1. - smoothstep(.1, .22, a.a);
    } else {
      vec4 t = textureGrad(uTrimLite, auv, gx, gy);
      o.mul = vec3(t.b * 2.); o.nxy = t.rg * 2. - 1.; o.rough = t.a; o.ao = 1.; o.pane = 1. - smoothstep(.05, .13, t.b);
    }
    return o;
  }
  BfTrim bfTrimRead(int cell, vec2 uvM, vec2 dux, vec2 duy) { return bfTrimReadCap(cell, uvM, dux, duy, 6.); }
  vec3 bfTrimNormal(vec3 normal, vec3 dpx, vec3 dpy, vec2 dux, vec2 duy, vec2 nxy, float k) {
    vec3 dp2perp = cross(dpy, normal), dp1perp = cross(normal, dpx);
    vec3 T = dp2perp * dux.x + dp1perp * duy.x, B = dp2perp * dux.y + dp1perp * duy.y;
    float inv = inversesqrt(max(max(dot(T, T), dot(B, B)), 1e-12));
    vec2 xy = nxy * k;
    vec3 tn = normalize(vec3(xy, sqrt(max(1. - dot(xy, xy), .05))));
    return normalize(mat3(T * inv, B * inv, normal) * tn);
  }`;

/**
 * A copy of the lit vertex-colour material (a city's solidMaterial) with the trim sheet: the vertex colour (the palette) times
 * the sheet's detail, its relief lit by the moving sun (the normal perturbed in the shader — no baked light in it), its roughness,
 * and where the geometry has a waterline the wet stone and the algae band; the windows' panes glow at night (`night` is
 * {value 0–1}: the world's night).
 */
export function trimMaterial(base, night) {
  const m = base.clone();
  m.name = 'Long Valley landmarks';
  m.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, trimUniforms(), { uTrimNight: night || { value: 0 } });
    shader.vertexShader = shader.vertexShader
      .replace(anchor('#include <common>'), '#include <common>\nattribute vec2 aTrim; varying vec3 vTrimI; varying vec2 vTUV;')
      .replace(anchor('#include <begin_vertex>'), `#include <begin_vertex>
        vTUV = uv; vTrimI = vec3(aTrim.x, aTrim.y > -900. ? (modelMatrix * vec4(transformed, 1.)).y - aTrim.y : 99., 0.);`);
    shader.fragmentShader = shader.fragmentShader
      .replace(anchor('#include <common>'), `#include <common>\nvarying vec3 vTrimI; varying vec2 vTUV; uniform float uTrimNight;\n${TRIM_GLSL}`)
      .replace(anchor('#include <normal_fragment_maps>'), `#include <normal_fragment_maps>
      {
        // (one place for all of it: the roughness, the colour and the emissive are read later than here, the derivatives are
        //  taken before any branch)
        int cell = int(vTrimI.x + .5) - 1;
        vec3 dpx = dFdx(-vViewPosition), dpy = dFdy(-vViewPosition); vec2 dux = dFdx(vTUV), duy = dFdy(vTUV);
        float k = (cell >= 0 && cell < 16 && uTrimLevel > .5) ? 1. - smoothstep(uTrimFade.x, uTrimFade.y, length(vViewPosition)) : 0.;
        if (cell > 15 && uTrimLevel > .5) {
          // lit glazing: dark glass by day; at night about two panes in three glow (a hash of the pane's place)
          vec2 gp = floor(vTUV * .7); vec3 gq = fract(vec3(gp.xyx) * .1031); gq += dot(gq, gq.yzx + 33.33); float gh = fract((gq.x + gq.y) * gq.z);
          diffuseColor.rgb *= .35; roughnessFactor = .12; totalEmissiveRadiance += vec3(1., .74, .4) * step(.34, gh) * (.7 + .5 * gh) * uTrimNight * 1.5;
        }
        if (k > 0.) {
          BfTrim t = bfTrimRead(cell, vTUV, dux, duy);
          diffuseColor.rgb *= mix(vec3(1.), t.mul * mix(1., t.ao, .7), k);
          roughnessFactor = clamp(roughnessFactor * mix(1., t.rough / .85, k), .1, 1.);
          normal = bfTrimNormal(normal, dpx, dpy, dux, duy, t.nxy, k);
          float wh = vTrimI.y;
          if (wh < 50.) {
            // a waterline: the weed and algae band at and below it, ragged by the stone's own detail, the stone damp above
            float edge = wh + (dot(t.mul, vec3(.333)) - 1.) * .45;
            float band = 1. - smoothstep(-.15, .4, edge), damp = 1. - smoothstep(0., 1.1, edge);
            diffuseColor.rgb *= mix(1., .62, damp * k);
            diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * vec3(.32, .55, .2) + vec3(.004, .012, 0.), band * .8 * k);
            roughnessFactor = mix(roughnessFactor, .28, damp * .7 * k);
          }
          if (cell == 13) { totalEmissiveRadiance += vec3(1., .74, .4) * t.pane * uTrimNight * 1.6 * k; roughnessFactor = mix(roughnessFactor, .15, t.pane * k); }   // (the windows' panes: the dark parts of the cell)
        }
      }`);
  };
  m.customProgramCacheKey = () => 'lv-trim-1';
  return m;
}

/**
 * The box projection of the UV of a MeshBuilder's procedural vertices with a trim cell (its aTrim extra: size 2): the dominant
 * axis of the normal — Y: (x, z), X: (z, y), Z: (x, y), metres — as the kits' own (kitlib.py); the vertices a kit wrote UVs for
 * (builder.authoredUV ranges: kit-loader's appendKit) are left alone.
 */
export function projectTrimUVs(B) {
  const T = B.extra?.aTrim?.data; if (!T) return 0;
  const done = B.authoredUV || []; let di = 0, n = 0;
  for (let i = 0; i < B.count; i++) {
    while (di < done.length && done[di][1] <= i) di++;
    if (di < done.length && i >= done[di][0]) continue;
    if (T[i * 2] <= 0 || B.uvLock?.has(i)) continue;
    const x = B.p[i * 3], y = B.p[i * 3 + 1], z = B.p[i * 3 + 2], nx = Math.abs(B.n[i * 3]), ny = Math.abs(B.n[i * 3 + 1]), nz = Math.abs(B.n[i * 3 + 2]);
    if (ny >= nx && ny >= nz) { B.uv[i * 2] = x; B.uv[i * 2 + 1] = z; } else if (nx >= nz) { B.uv[i * 2] = z; B.uv[i * 2 + 1] = y; } else { B.uv[i * 2] = x; B.uv[i * 2 + 1] = y; }
    n++;
  }
  return n;
}

/**
 * A deck's planks run along its way: the UV of the up- and down-facing vertices from `from` on (what a beam or a strip just
 * emitted) turned to the direction (dx, dz) — u along it, v across — and locked against projectTrimUVs's world axes.
 */
export function deckUV(B, from, dx, dz) {
  const l = Math.hypot(dx, dz) || 1; dx /= l; dz /= l;
  const lock = (B.uvLock ||= new Set());
  for (let i = from; i < B.count; i++) {
    if (Math.abs(B.n[i * 3 + 1]) < .7 || !(B.extra.aTrim.data[i * 2] > 0)) continue;
    const x = B.p[i * 3], z = B.p[i * 3 + 2];
    B.uv[i * 2] = x * dx + z * dz; B.uv[i * 2 + 1] = -x * dz + z * dx; lock.add(i);
  }
}

/** Set a builder's current trim (before its primitives): name (or null for plain), and an absolute waterline height if the face meets water. */
export function setTrim(B, name, waterY = NONE) { B.cur.aTrim = [name ? trimId(name) : 0, waterY]; return B; }

// ------------------------------------------------------------------------------------------- the ways
const chain = (m, key, frag) => {
  const prev = m.onBeforeCompile, pk = m.customProgramCacheKey();
  m.onBeforeCompile = (shader, r) => {
    prev?.call(m, shader, r);
    Object.assign(shader.uniforms, trimUniforms());
    shader.fragmentShader = shader.fragmentShader.replace(anchor('#include <common>'), `#include <common>\n${TRIM_GLSL}`)
      .replace(anchor('#include <normal_fragment_maps>'), `#include <normal_fragment_maps>\n${frag}`);
  };
  m.customProgramCacheKey = () => `${pk}|${key}`;
  return m;
};

/**
 * The road surface of a map with the trim sheet (graph-world.js: profile.trims): where the road is setts or paving — the village's
 * cobbles (cell 8: rounded stones in earth), the quay's and the lighthouse ring's stone paving (cell 9: setts) — the cell's colour
 * (in place of the procedural pattern's), its relief and roughness within ~55 m; one read (two on Ultra) on those pixels only, the
 * asphalt's shader as it was. (Cobbles at 600 m of 7 %: the sun rakes across them, and the normal map is what shows it.)
 */
export function trimRoadMaterial(m) {
  return chain(m, 'lv-trim-road-1', `
      {
        float pcT = floor((vRd.x + .25) / 64.); int sfT = int(vRd.x + .25 - pcT * 64.);
        vec3 dpx = dFdx(-vViewPosition), dpy = dFdy(-vViewPosition); vec2 uvT = vGW.xz, dux = dFdx(uvT), duy = dFdy(uvT);
        float kT = ((sfT == 2 || sfT == 4) && uTrimLevel > .5) ? 1. - smoothstep(16., 58., length(vViewPosition)) : 0.;
        if (kT > 0.) {
          BfTrim t = bfTrimRead(sfT == 2 ? 8 : 9, uvT, dux, duy);
          vec3 base = sfT == 2 ? vec3(.16, .145, .125) : vec3(.2, .19, .18);
          diffuseColor.rgb = mix(diffuseColor.rgb, base * t.mul * mix(1., t.ao, .8), kT * .92);
          roughnessFactor = mix(roughnessFactor, t.rough, kT * .8);
          normal = bfTrimNormal(normal, dpx, dpy, dux, duy, t.nxy, kT);
        }
      }`);
}

/** The ways' sides (shoulders, verges' bare edges: sideMaterial) with the gravel cell where the colour isn't green, within ~38 m. */
export function trimSideMaterial(m) {
  return chain(m, 'lv-trim-side-1', `
      {
        vec3 dpx = dFdx(-vViewPosition), dpy = dFdy(-vViewPosition); vec2 uvS = vSW.xz + vSW.y * .7, dux = dFdx(uvS), duy = dFdy(uvS);
        bool grn = diffuseColor.g > diffuseColor.r * 1.12 && diffuseColor.g > diffuseColor.b * 1.3;
        float kS = (!grn && uTrimLevel > .5) ? 1. - smoothstep(10., 40., length(vViewPosition)) : 0.;
        if (kS > 0.) {
          BfTrim t = bfTrimRead(10, uvS, dux, duy);
          diffuseColor.rgb *= mix(vec3(1.), t.mul * mix(1., t.ao, .7), kS * .85);
          roughnessFactor = mix(roughnessFactor, t.rough, kS * .6);
          normal = bfTrimNormal(normal, dpx, dpy, dux, duy, t.nxy, kS);
        }
      }`);
}
