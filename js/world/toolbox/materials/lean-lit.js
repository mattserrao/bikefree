// [shader plan P4, 9 Dec 2026] A lighter lighting model for the small and the far: a Lambert copy of a PBR material —
// diffuse light only, no specular or environment reflection (user, 9 Dec: "yes, broadly"). A plain three.js
// MeshStandardMaterial compiles to ~2,100 fragment lines in our scene, a Lambert one to ~1,350; and on the M4 a
// shader's cost follows its size more than the branches a pixel takes.
//
// The copy keeps the original's patches (its onBeforeCompile and cache key): the figures' animation, the bake's light
// and shade. A copy of a material the bake has already patched carries that patch and is marked noBake, so the bake
// doesn't patch it twice; a copy of one it hasn't is left for the bake to patch like any other.
//
//   leanOf(material)           → its Lambert copy (one per material), or the material itself where it can't have one
//   applyLean(root, test)      → every mesh under root whose name passes test gets its materials' copies (idempotent)
import * as THREE from '../../../../vendor/three.js';
import { patchShader } from '../core/shader-patch.js';

const COPIES = new WeakMap();
const SHARED = ['name', 'side', 'transparent', 'opacity', 'alphaTest', 'alphaToCoverage', 'depthTest', 'depthWrite', 'fog', 'vertexColors',
  'flatShading', 'wireframe', 'visible', 'polygonOffset', 'polygonOffsetFactor', 'polygonOffsetUnits', 'blending', 'toneMapped', 'dithering'];

/** Whether a material can have a lean copy: a lit PBR one, not already lean, not a custom ShaderMaterial. */
export const canLean = (m) => !!m && (m.isMeshStandardMaterial || m.isMeshPhysicalMaterial) && !m.userData?.leanSource && !m.userData?.keepPbr;

export function leanOf(m) {
  if (!canLean(m)) return m;
  let c = COPIES.get(m);
  if (c) return c;
  c = new THREE.MeshLambertMaterial();
  for (const k of SHARED) if (m[k] !== undefined) c[k] = m[k];
  c.color.copy(m.color); c.emissive.copy(m.emissive); c.emissiveIntensity = m.emissiveIntensity;
  for (const k of ['map', 'emissiveMap', 'aoMap', 'alphaMap', 'envMap']) if (m[k]) c[k] = m[k];
  c.aoMapIntensity = m.aoMapIntensity;
  c.defines = m.defines ? { ...m.defines } : {};
  delete c.defines.STANDARD; delete c.defines.PHYSICAL;   // (the PBR material's own: they'd switch PBR code on in the Lambert shader)
  c.userData = { ...m.userData, leanSource: m };
  const key = m.customProgramCacheKey();
  if (m.onBeforeCompile !== THREE.Material.prototype.onBeforeCompile) {
    const orig = m.onBeforeCompile;
    c.onBeforeCompile = (shader, renderer) => {
      // the PBR shader's hooks a patch may anchor on (its roughness and metalness steps), as constants: what a patch
      // computes there is unused by the diffuse model and compiled away
      shader.fragmentShader = patchShader(shader.fragmentShader, '#include <normal_fragment_begin>',
        'float roughness = 1.; float metalness = 0.;\n#include <roughnessmap_fragment>\n#include <metalnessmap_fragment>', 'before');
      const vs = shader.vertexShader, fs = shader.fragmentShader;
      try { orig.call(m, shader, renderer); } catch (err) {
        // (a patch that needs more of the PBR shader: this copy is plain, and applyLean puts the PBR material back)
        shader.vertexShader = vs; shader.fragmentShader = fs; c.userData.leanFailed = true;
        console.warn(`lean-lit: ${m.name || m.type} keeps PBR (${err.message})`);
      }
    };
    c.customProgramCacheKey = () => `lean|${key}`;
  }
  if (/bf-baked/.test(key)) c.userData.noBake = true;   // (the bake's patch came with the copy)
  COPIES.set(m, c);
  m.addEventListener('dispose', () => { c.dispose(); COPIES.delete(m); });
  return c;
}

/** Give the meshes under root whose names pass test their materials' lean copies. Returns how many were changed. */
export function applyLean(root, test) {
  let n = 0;
  root.traverse((o) => {
    if (o.isMesh && [].concat(o.material).some((x) => x?.userData?.leanFailed)) {   // (a copy whose patches didn't fit: PBR again)
      o.material = Array.isArray(o.material) ? o.material.map((x) => x.userData?.leanFailed ? x.userData.leanSource : x) : o.material.userData.leanSource;
      for (const x of [].concat(o.material)) x.userData.keepPbr = true;
      return;
    }
    if (!o.isMesh || o.userData.leanDone || !test(o.name || '')) return;
    o.userData.leanDone = true;
    if (Array.isArray(o.material)) { const ms = o.material.map(leanOf); if (ms.some((x, i) => x !== o.material[i])) { o.material = ms; n++; } }
    else { const x = leanOf(o.material); if (x !== o.material) { o.material = x; n++; } }
  });
  return n;
}

/** Put the PBR materials back (for an A/B or if a copy fails to compile). */
export function restoreLean(root) {
  root.traverse((o) => {
    if (!o.isMesh) return;
    o.userData.leanDone = false;
    if (Array.isArray(o.material)) o.material = o.material.map((m) => m.userData?.leanSource || m);
    else if (o.material?.userData?.leanSource) o.material = o.material.userData.leanSource;
  });
}
