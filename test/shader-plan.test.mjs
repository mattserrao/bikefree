// [shader plan P5, 9 Dec 2026] Guards for the shader plan: the bake's lights loop keeps only the sun's step (P1), and the
// lean (Lambert) copies keep their patches and compile without the PBR defines (P4).
import test from 'node:test';
import assert from 'node:assert/strict';
import * as THREE from '../vendor/three.js';
import { sunOnly } from '../js/world/toolbox/atmosphere/baked-light.js';
import { leanOf, applyLean, restoreLean, canLean } from '../js/world/toolbox/materials/lean-lit.js';
import { generated } from './shader-sources.mjs';

test('sunOnly wraps the directional loop body so the shadow-only lights compile out', () => {
  const out = sunOnly(THREE.ShaderChunk.lights_fragment_begin);
  assert.match(out, /#if UNROLLED_LOOP_INDEX == 0 \|\| NUM_DIR_LIGHT_SHADOWS < 2 \|\| UNROLLED_LOOP_INDEX >= NUM_DIR_LIGHT_SHADOWS/);
  assert.match(out, /reflectedLight \);\s*#endif\s*\}\s*#pragma unroll_loop_end/, 'the #endif closes after the light step, inside the loop');
  // the #if/#endif balance is unchanged apart from the one pair added
  const count = (s, re) => (s.match(re) || []).length;
  assert.equal(count(out, /#if/g) - count(THREE.ShaderChunk.lights_fragment_begin, /#if/g), 1);
  assert.equal(count(out, /#endif/g) - count(THREE.ShaderChunk.lights_fragment_begin, /#endif/g), 1);
});

test('leanOf: a Lambert copy without the PBR defines, its patches kept and keyed apart', () => {
  const m = new THREE.MeshStandardMaterial({ color: 0x336699, roughness: .7 });
  m.defines = { STANDARD: '', FOO: 1 };
  m.onBeforeCompile = (s) => { s.fragmentShader = s.fragmentShader.replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n// patched'); };
  m.customProgramCacheKey = () => 'bf-baked|x';
  const c = leanOf(m);
  assert.ok(c.isMeshLambertMaterial);
  assert.equal(leanOf(m), c, 'one copy per material');
  assert.equal(c.defines.STANDARD, undefined);
  assert.equal(c.defines.FOO, 1);
  assert.equal(c.userData.leanSource, m);
  assert.equal(c.userData.noBake, true, 'a copy of a baked material is not baked twice');
  assert.equal(c.customProgramCacheKey(), 'lean|bf-baked|x');
  const g = generated(c);
  assert.match(g.fragmentShader, /\/\/ patched/, 'the original patch applied to the Lambert shader');
  assert.equal(c.userData.leanFailed, undefined);
  assert.ok(!canLean(c), 'a lean copy is not leaned again');
});

test('a patch that cannot fit the Lambert shader leaves the copy plain, and applyLean restores PBR', () => {
  const m = new THREE.MeshStandardMaterial();
  m.onBeforeCompile = () => { throw new Error('anchor not found'); };
  const mesh = new THREE.Mesh(new THREE.BufferGeometry(), m); mesh.name = 'Buildings';
  const root = new THREE.Group(); root.add(mesh);
  assert.equal(applyLean(root, (n) => /Buildings/.test(n)), 1);
  const warn = console.warn; console.warn = () => {};
  try { generated(mesh.material); } finally { console.warn = warn; }
  assert.equal(mesh.material.userData.leanFailed, true);
  applyLean(root, () => true);
  assert.equal(mesh.material, m);
  assert.equal(m.userData.keepPbr, true);
});

test('applyLean only touches named meshes, and restoreLean puts them back', () => {
  const a = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshStandardMaterial()); a.name = 'Crowd near';
  const b = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshStandardMaterial()); b.name = 'Road';
  const root = new THREE.Group(); root.add(a, b);
  const ma = a.material, mb = b.material;
  assert.equal(applyLean(root, (n) => /crowd/i.test(n)), 1);
  assert.ok(a.material.isMeshLambertMaterial);
  assert.equal(b.material, mb);
  restoreLean(root);
  assert.equal(a.material, ma);
});
