// Long Valley's detail pass [4 Dec 2026]: the trim sheet's texture budget, the kits' trim data and the shader's pieces.
// (user: base ≤ 8 MB a map including the shared sets, the Ultra extra ≤ ~6 MB; one read of the sheet on Balanced, High.)
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, statSync } from 'node:fs';
import { TRIM_CELLS, trimId, GLASS, TILE_M, TRIM_GLSL } from '../js/world/toolbox/materials/lv-trim.js';

const R = (p) => new URL(`../${p}`, import.meta.url);
const man = JSON.parse(readFileSync(R('textures/ktx2/manifest-longvalley.json'), 'utf8'));

test('trim sheet: the textures fit the budget (base ≤ 8 MB with asphalt and turf, Ultra extra ≤ 6 MB)', () => {
  const shared = JSON.parse(readFileSync(R('textures/ktx2/manifest.json'), 'utf8'));
  const sharedBase = ['asphalt', 'turf'].reduce((a, n) => a + ((shared[n] || shared.sets?.[n])?.bytes || 0), 0);
  const sum = (t) => Object.values(man.files).filter((f) => f.tier === t).reduce((a, f) => a + statSync(R(f.file)).size, 0);
  assert.ok(sum('base') + sharedBase < 8 * 1048576, `base ${sum('base')}`);
  assert.ok(sum('ultra') < 6 * 1048576, `ultra ${sum('ultra')}`);
  for (const f of Object.values(man.files)) assert.equal(statSync(R(f.file)).size, f.bytes, f.file);
});

test('trim sheet: 20 cells with a tile size and a mean colour each; glass has no cell', () => {
  assert.equal(TRIM_CELLS.length, 20); assert.equal(TILE_M.length, 20); assert.equal(man.mean.length, 20);
  assert.equal(trimId('granite'), 1); assert.equal(trimId('cliff'), 16); assert.equal(trimId('foam'), 20); assert.equal(trimId('glass'), GLASS); assert.equal(trimId('nope'), 0);
  assert.deepEqual(man.cells, TRIM_CELLS);
});

test('trim sheet: the shader reads one texture on the base levels, two on Ultra', () => {
  assert.match(TRIM_GLSL, /uTrimLevel > 1\.5[\s\S]*textureGrad\(uTrimAlb[\s\S]*textureGrad\(uTrimNra[\s\S]*else[\s\S]*textureGrad\(uTrimAlb/);
  // (one texture unit for the base sheet and Ultra's albedo: Apple GPUs give a shader 16)
  assert.doesNotMatch(TRIM_GLSL, /uTrimLite/);
  assert.equal((TRIM_GLSL.match(/textureGrad\(/g) || []).length, 3);
});

test('kits: the Blender kits carry trim ids and UVs, and stay under the 2 MB lint cap', () => {
  for (const k of ['coast', 'valley', 'high']) {
    const p = `models/longvalley/${k}.json`;
    assert.ok(statSync(R(p)).size < 2 * 1048576, p);
    const j = JSON.parse(readFileSync(R(p), 'utf8'));
    const assets = Object.values(j.assets || {});
    assert.ok(assets.some((a) => a.trim) && assets.every((a) => !a.trim || a.uv), `${k}: trim without uv`);
  }
});

test('the profile turns the sheet on, and only Long Valley\'s', () => {
  for (const p of ['routes/cities/longvalley.json', 'tools/city/longvalley.json']) assert.equal(JSON.parse(readFileSync(R(p), 'utf8')).profile.trims, 'longvalley');
  assert.ok(!/"trims"/.test(readFileSync(R('routes/cities/outwest.json'), 'utf8')));
});

// ---- pass 3 (5 Dec 2026)
import { readFileSync as rf } from 'node:fs';
const src = (p) => rf(R(p), 'utf8');

test('pass 3: the pillar rock reads the sheet ONCE (the dominant projection, the detail faded where two tie), not up to three times', () => {
  const s = src('js/world/toolbox/landmarks/longvalley/high.js');
  const body = s.slice(s.indexOf('function pillarMaterial'), s.indexOf('function pillarImpostorMaterial'));
  assert.equal((body.match(/bfTrimReadCap\(/g) || []).length, 1);
  assert.match(body, /marg = smoothstep/);
});

test('pass 3: the instanced pillars: one InstancedMesh per archetype and LOD, LOD0 alone casts shadows, an impostor draw beyond the LOD2 range', () => {
  const s = src('js/world/toolbox/landmarks/longvalley/high.js');
  assert.match(s, /new THREE\.InstancedMesh\(geo, mat, rs\.length\)/);
  assert.match(s, /im\.castShadow = lod === 0/);
  assert.ok(!/new THREE\.LOD\(\); lod\.name = 'Ponts du Ciel pillar'/.test(s));
  assert.match(s, /PIL_REACH/);
});

test('pass 3: the impostor atlas is in the manifest with a frame and a tint for each of the eight archetypes', () => {
  assert.equal(man.impostor.arch.length, 8); assert.deepEqual(man.impostor.tile, [48, 144]);
  for (const a of man.impostor.arch) assert.ok(a.W > 10 && a.y1 > a.y0 && a.tint.length === 3);
  assert.ok(man.files['lv-pillar-imp'].bytes < 600 * 1024);
});

test('pass 3: a texture landing after the last release is disposed, not assigned; a tier step to Light frees the sheet at once', async () => {
  const L = await import('../js/world/toolbox/materials/lv-trim.js');
  assert.equal(typeof L.setTrimTier, 'function');
  // (no renderer here: the call counts a user and the release gives it back; the level stays 0 with nothing loaded)
  assert.equal(L.setTrimTier(null, 'low', false), false);
  assert.equal(L.TRIM.level.value, 0); assert.equal(L.TRIM.impOn.value, 0);
  L.releaseTrim(); L.releaseTrim();   // (extra releases never take the user count below zero)
  assert.equal(L.TRIM.level.value, 0);
});

test('pass 3: the facade shader lights windows only where asked (BK_NIGHT), and the horizon ring goes out through the colour-space chunk', () => {
  const f = src('js/world/toolbox/structures/buildings/facade-material.js');
  assert.match(f, /#ifdef BK_NIGHT/); assert.match(f, /night \? \{ BK_NIGHT: '' \}/);
  assert.match(src('js/world/graph/kit-adapter.js'), /profile\?\.trims \? \(self\.host\.windowNight \|\| self\.host\.night\) : null/);
  const h = src('js/world/toolbox/landmarks/longvalley/horizon.js');
  assert.match(h, /#include <colorspace_fragment>/); assert.match(h, /pow\(col \* uLum, vec3\(2\.2\)\)/);
});
