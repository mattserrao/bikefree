// Osnabrück · hero relief decals (pass 2, item 6; scene field "heroReliefs"). The Dom's west front and SW tower faces, its rose
// window's tracery and the Rathaus' market front carry masonry that was built as real relief in Blender and baked
// (tools/blender/osnabrueck/relief_bake.py → textures/ktx2/os-hero-*.ktx2 and relief-plans.js): ashlar courses with their joints,
// quoins and buttress strips, string courses, blind arcades, the rose's tracery, the quatrefoil frieze and hood-moulds.
//   Light     none (the kit's own colours)
//   Balanced  one albedo read, the ambient occlusion baked into it
//   Ultra     + the normal (1 read of the nra, fading out past ~140 m)
// Each panel is a quad on its kit wall, 4 cm off it (the rose, 11 cm: over the kit's glass disc and under its spokes); alpha-tested
// (a gable's triangle, the rose's circle). All panels of one hero are one mesh. Shown within RELIEF_M of the rider.
import * as THREE from '../../../../../vendor/three.js';
import { anchor } from '../../core/shader-patch.js';
import { loaderFor, manifest, prep } from '../../materials/pbr-sets.js';
import { trimRenderer } from '../../materials/trim-sheet.js';
import { RELIEF_PANELS } from './relief-plans.js';

const BASE = new URL('../../../../../', import.meta.url);
export const RELIEF_M = 420;

const HERO = { albedo: { value: null }, nra: { value: null }, ultra: { value: 0 } };
let loadP = null, want = 'balanced';
const mats = new Set();

function load() {
  const r = trimRenderer();
  if (!r) return null;
  return (loadP ||= manifest().then(async (m) => {
    if (!m['os-hero']) return;
    const { loader } = loaderFor(r);
    const a = await loader.loadAsync(new URL(m['os-hero'].albedo.file, BASE).href);
    prep(a, true, r); a.wrapS = a.wrapT = THREE.ClampToEdgeWrapping; r.initTexture?.(a); HERO.albedo.value = a;
    for (const mt of mats) { mt.map = a; mt.needsUpdate = true; }
    if (want === 'ultra') await loadNra(m, loader, r);
  }).catch((e) => { console.warn(`hero relief: ${e.message}`); }));
}
let nraP = null;
function loadNra(m, loader, r) {
  return (nraP ||= loader.loadAsync(new URL(m['os-hero'].nra.file, BASE).href).then((t) => {
    prep(t, false, r); t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; r.initTexture?.(t); HERO.nra.value = t; HERO.ultra.value = want === 'ultra' ? 1 : 0;
  }).catch((e) => { console.warn(`hero relief (Ultra): ${e.message}`); nraP = null; }));
}
/** [osn-v5] Behind the loader: fetch, transcode and upload the hero atlas now (it used to start when the first Dom or Rathaus panel
 *  appeared, mid-ride: a transcode, an upload and a shader recompile (the material's map arriving) in the middle of the Altstadt). */
export function preloadRelief(q) { want = q; if (q !== 'low') load(); }
/** The quality tier changed: Ultra loads and turns on the normal; Light hides the decals. */
export function setReliefQuality(q) {
  want = q; HERO.ultra.value = q === 'ultra' && HERO.nra.value ? 1 : 0;
  for (const g of liveGroups) g.visible = q !== 'low';
  if (q !== 'low' && liveGroups.size) load();
  if (q === 'ultra' && HERO.albedo.value && !nraP) manifest().then((m) => { const r = trimRenderer(); if (r && m['os-hero']) loadNra(m, loaderFor(r).loader, r); });
}
const liveGroups = new Set();

function material() {
  const m = new THREE.MeshStandardMaterial({ roughness: .9, metalness: 0, color: 0xffffff, alphaTest: .5, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
  m.map = HERO.albedo.value;
  m.customProgramCacheKey = () => 'hero-relief-1';
  m.onBeforeCompile = (sh) => {
    sh.uniforms.uHeroNra = HERO.nra; sh.uniforms.uHeroUltra = HERO.ultra;
    sh.fragmentShader = sh.fragmentShader
      .replace(anchor('#include <common>'), '#include <common>\nuniform sampler2D uHeroNra; uniform float uHeroUltra;')
      .replace(anchor('#include <normal_fragment_maps>'), `#include <normal_fragment_maps>
      if (uHeroUltra > .5) {
        // the baked tangent normal (red, green: x right, y up; the atlas' v runs down), fading out with distance
        float k = 1. - smoothstep(60., 140., length(vViewPosition));
        vec4 nr = texture2D(uHeroNra, vMapUv);
        vec2 nxy = vec2(nr.r * 2. - 1., -(nr.g * 2. - 1.)) * k;
        vec3 mN = vec3(nxy, sqrt(max(0., 1. - dot(nxy, nxy))));
        vec3 q0 = dFdx(-vViewPosition), q1 = dFdy(-vViewPosition); vec2 st0 = dFdx(vMapUv), st1 = dFdy(vMapUv);
        vec3 q1p = cross(q1, normal), q0p = cross(normal, q0);
        vec3 Tt = q1p * st0.x + q0p * st1.x, Bt = q1p * st0.y + q0p * st1.y;
        float det = max(dot(Tt, Tt), dot(Bt, Bt)); float sc = det == 0. ? 0. : inversesqrt(det);
        normal = normalize(Tt * (mN.x * sc) + Bt * (mN.y * sc) + normal * mN.z);
      }`);
  };
  mats.add(m);
  return m;
}

/**
 * The relief decals for one hero kit: `asset` standing at world p (x, z) on ground y. Returns the THREE.LOD added to city.group
 * (or null when the quality is Light or no panel is planned for it).
 */
export function reliefFor(city, asset, p, y, quality) {
  const panels = RELIEF_PANELS.filter((q) => q.asset === asset);
  if (!panels.length) return null;
  want = quality;
  const pos = [], uvs = [], idx = [];
  let cx = 0, cz = 0;
  const quads = [];
  for (const q of panels) {
    const s0 = q.at ? q.at[0] : 0, z0 = q.at ? q.at[1] : 0, d = q.lift;
    const P = (s, z) => [p.x + q.o[0] + q.t[0] * s + q.n[0] * d, y + z, p.z - (q.o[1] + q.t[1] * s + q.n[1] * d)];
    const c = [P(s0, z0), P(s0 + q.W, z0), P(s0 + q.W, z0 + q.H), P(s0, z0 + q.H)];   // bottom-left, bottom-right, top-right, top-left (seen from outside)
    quads.push([c, q.uv]); cx += (c[0][0] + c[2][0]) / 2; cz += (c[0][2] + c[2][2]) / 2;
  }
  cx /= quads.length; cz /= quads.length;
  for (const [c, uv] of quads) {
    const i = pos.length / 3;
    for (const v of c) pos.push(v[0] - cx, v[1] - y, v[2] - cz);
    uvs.push(uv[0], uv[3], uv[2], uv[3], uv[2], uv[1], uv[0], uv[1]);   // (v down: the bottom edge is the rectangle's bottom row)
    idx.push(i, i + 1, i + 2, i, i + 2, i + 3);
  }
  const g = city.own(new THREE.BufferGeometry());
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uvs, 2)); g.setIndex(idx);
  g.computeVertexNormals(); g.computeBoundingSphere();
  // (the quads face out of the wall: if the wind came out the other way, the normals say so: flip the index order)
  const n = g.attributes.normal, mid = [(pos[0] + pos[6]) / 2, 0, (pos[2] + pos[8]) / 2];
  const q0 = panels[0], want0 = new THREE.Vector3(q0.n[0], 0, -q0.n[1]);
  if (new THREE.Vector3(n.getX(0), n.getY(0), n.getZ(0)).dot(want0) < 0) { for (let i = 0; i < idx.length; i += 3) { const t = idx[i + 1]; idx[i + 1] = idx[i + 2]; idx[i + 2] = t; } g.setIndex(idx); g.computeVertexNormals(); }
  void mid;
  const mesh = new THREE.Mesh(g, material());
  mesh.name = `${asset} relief`; mesh.receiveShadow = true; mesh.castShadow = false;
  const lod = new THREE.LOD(); lod.name = `${asset} relief (LOD)`; lod.position.set(cx, y, cz);
  lod.addLevel(mesh, 0);
  const none = new THREE.Object3D(); none.name = 'relief (beyond)'; lod.addLevel(none, RELIEF_M);
  lod.updateMatrixWorld(true);
  lod.visible = quality !== 'low';
  liveGroups.add(lod);
  city.group.add(lod);
  if (quality !== 'low') load();   // [pass 3] Light (and a phone) never fetches the atlas
  return lod;
}
