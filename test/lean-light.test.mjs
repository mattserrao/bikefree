// [lean light, 4 Dec 2026] (user: "Work through your suggestions 1-6 on this test branch" — Project doc
// claude/layering-review-2026-12-04.md): the layers a frame pays for, trimmed — CNY's profile.lean turns on the ones that
// change the picture; the ones that don't (the ground's and road's PBR reads past where they show, the forest animals'
// one program) are on everywhere.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import * as THREE from '../vendor/three.js';
import { BakedLighting } from '../js/world/toolbox/atmosphere/baked-light.js';
import { groundMaterial } from '../js/world/toolbox/materials/graph-ground.js';

const read = (p) => readFileSync(new URL(`../${p}`, import.meta.url), 'utf8');
const patched = (lean, props = {}) => {
  const m = new THREE.MeshStandardMaterial(props);
  BakedLighting.prototype.patchMaterial.call({ patched: new WeakSet(), uniforms: {}, opts: { lean } }, m);
  const sh = { uniforms: {}, vertexShader: THREE.ShaderLib.standard.vertexShader, fragmentShader: THREE.ShaderLib.standard.fragmentShader };
  m.onBeforeCompile(sh, null);
  return { m, fs: sh.fragmentShader };
};

test('lean light: rough scenery reads the environment once, and no lookup table; smooth or metal keeps the full model', () => {
  const rough = patched(true, { roughness: .9 }), full = patched(false, { roughness: .9 }), shiny = patched(true, { roughness: .3 }), metal = patched(true, { roughness: .9, metalness: .8 });
  assert.match(rough.fs, /vec3 iblRadiance = iblIrradiance \* RECIPROCAL_PI;/);
  assert.match(rough.fs, /vec2 fab = bfDFG\( roughness, dotNV \);/);
  assert.match(rough.fs, /material\.dfg = bfDFG\( material\.roughness, dotNVms \);/);
  assert.match(rough.m.customProgramCacheKey(), /bf-baked-6-lean-sh$/);
  // ([pixel reads, 4 Dec] its diffuse sky light from the nine SH numbers once they're projected)
  assert.match(rough.fs, /iblIrradiance \+= bfSHOn > \.5 \? shGetIrradianceAt\(/);
  for (const k of [full, shiny, metal]) {
    assert.doesNotMatch(k.fs, /iblIrradiance \* RECIPROCAL_PI/);
    // ([pixel reads, High/Ultra 4 Dec] the split-sum table as its fit on every lit material)
    assert.match(k.fs, /vec2 fab = bfDFG\( roughness, dotNV \);/);
    assert.match(k.m.customProgramCacheKey(), /bf-baked-6$/);
    assert.doesNotMatch(k.fs, /shGetIrradianceAt\( transformNormalByInverseViewMatrix/);
  }
});

test('the ground and road read their PBR sets only where they show (every map); CNY\'s ground stops the far cover blend', () => {
  for (const f of ['js/world/toolbox/materials/graph-ground.js', 'js/world/toolbox/materials/graph-road.js']) {
    const s = read(f);
    assert.match(s, /if \(w > 0\.\) \{\s+PbrSample ps = pbrSurface/, f);
  }
  assert.equal(groundMaterial(false, true, false, false, true).defines.LEANFAR, '');
  assert.equal(groundMaterial(false, true).defines.LEANFAR, undefined);
});

test('small and thin things take and cast no live shadow (a map that asks); the forest animals share one program', async () => {
  const { receiveOnAdd, THIN_THINGS } = await import('../js/world/graph-world.js');
  const root = new THREE.Group(), wires = new THREE.Group(), road = new THREE.Group();
  wires.name = 'Wires 0,0'; road.name = 'Road 0,0';
  const w = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshStandardMaterial()); w.castShadow = true; wires.add(w);
  road.add(new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshStandardMaterial()));
  receiveOnAdd(root, THIN_THINGS); root.add(wires, road);
  assert.equal(w.receiveShadow, false); assert.equal(w.castShadow, false);
  assert.equal(road.children[0].receiveShadow, true);
  assert.match(read('js/world/toolbox/life/forest-life.js'), /customProgramCacheKey = \(\) => 'forest-life-head-2'/);
});

test('CNY turns lean light on, and draws its water without the planar reflection; other maps unchanged', () => {
  const cny = JSON.parse(read('routes/cities/cny.json'));
  assert.deepEqual(cny.profile.lean, { light: true, smallThings: true, ground: true });
  assert.equal(cny.effects.water.reflect, false);
  for (const id of ['skan', 'nyc', 'pgh']) assert.ok(!JSON.parse(read(`routes/cities/${id}.json`)).profile?.lean, id);
});
