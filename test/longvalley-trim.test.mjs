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
  assert.match(TRIM_GLSL, /uTrimLevel > 1\.5[\s\S]*textureGrad\(uTrimAlb[\s\S]*textureGrad\(uTrimNra[\s\S]*else[\s\S]*textureGrad\(uTrimLite/);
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
  assert.ok(!/"trims"/.test(readFileSync(R('routes/cities/pgh.json'), 'utf8')));
});
