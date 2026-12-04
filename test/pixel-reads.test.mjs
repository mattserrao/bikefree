// [pixel reads, 4 Dec 2026] (user: "How can we reduce the pixel reads? What is the industry standard vs current
// project" → "Proceed on a test branch"): fewer texture reads per pixel, the picture on High kept.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import * as THREE from '../vendor/three.js';
import { BakedLighting } from '../js/world/toolbox/atmosphere/baked-light.js';
import { shadowRadiusFor } from '../js/world/render-core.js';
import { SKY_SH } from '../js/world/toolbox/atmosphere/environment.js';

const read = (p) => readFileSync(new URL(`../${p}`, import.meta.url), 'utf8');
const patched = (lean, opts = {}) => {
  const m = new THREE.MeshStandardMaterial(opts);
  BakedLighting.prototype.patchMaterial.call({ patched: new WeakSet(), uniforms: {}, opts: { lean } }, m);
  const sh = { uniforms: {}, vertexShader: THREE.ShaderLib.standard.vertexShader, fragmentShader: THREE.ShaderLib.standard.fragmentShader };
  m.onBeforeCompile(sh, null);
  return { m, sh };
};

test('the bake: sun and AO in one map (one read); the sky gap read per vertex; the canopy read only within 116 m', () => {
  const { sh } = patched(false);
  assert.equal((sh.fragmentShader.match(/texture2D\(bfBakeSun/g) || []).length, 1);
  assert.doesNotMatch(sh.fragmentShader, /texture2D\(bfBakeAO/);
  assert.match(sh.vertexShader, /vBfSky = bfSkyGap\(/);
  assert.match(sh.fragmentShader, /#define BF_SKY_VARY/);
  const cs = read('js/world/toolbox/atmosphere/canopy-shade.js');
  assert.ok(cs.indexOf('if (fade <= 0.) return vec2(1., 0.);') < cs.indexOf('vec4 c = texture2D(bfCanopyTex, uv);'));
  assert.match(read('js/world/toolbox/atmosphere/baked-light.js'), /const res = \{ sun: sunRT, ao: sunRT,/);
});

test('lean light by default on every map; its sky light from nine SH numbers', () => {
  assert.match(read('js/world/toolbox/atmosphere/baked-light.js'), /\n  lean: true,/);
  assert.match(read('js/world/graph-world.js'), /lean: this\.profile\.lean\?\.light !== false/);
  assert.equal(SKY_SH.bfSH.value.length, 9);
  const { sh } = patched(true, { roughness: .9 });
  assert.match(sh.fragmentShader, /shGetIrradianceAt\( transformNormalByInverseViewMatrix\( geometryNormal, viewMatrix \), bfSH \)/);
});

test('shadows: one hardware-filtered read on Balanced and lower, the soft disk on High and Ultra', () => {
  assert.match(THREE.ShaderChunk.shadowmap_pars_fragment, /if \( frustumTest && shadowRadius <= 0\.0 \) \{\s+shadow = texture\( shadowMap, shadowCoord\.xyz \);/);
  assert.equal(shadowRadiusFor('balanced', 2.2), 0);
  assert.equal(shadowRadiusFor('high', 2.2), 2.2);
});

test('ground: the cover read once under the point, four blend taps, the far blend off everywhere; plain tiling below High', () => {
  const g = read('js/world/toolbox/materials/graph-ground.js');
  assert.doesNotMatch(g, /float kh = /);
  assert.match(g, /for \(int q = 0; q < 4; q\+\+\)/);
  assert.match(read('js/world/graph-world.js'), /this\.profile\.lean\?\.ground !== false/);
  assert.match(read('js/world/toolbox/materials/pbr-sets.js'), /if \(bfPbrHex < \.5\) return texture2D\(tex, uv\);/);
});
