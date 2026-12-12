// [legacy restore, 12 Dec] tools/qc_legacy.mjs's checks: a map that loses most of its buildings, a shader that didn't
// link, a console error, and a route scene washed white (the 9–12 Dec sky dome) all fail; a clean site passes.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { judge, LIMITS } from '../tools/qc_legacy.mjs';

const base = { kitK: 300, cityK: 200, frame: { luma: .596, sat: .254 } };
const checks = (r, opts) => judge(r, base, opts).map((f) => f.check);

test('a clean site passes', () => {
  assert.deepEqual(checks({ count: { kitK: 290, cityK: 210, badPrograms: [] }, errors: [], frame: { luma: .6, sat: .25 } }, { frame: true }), []);
});

test('most of the buildings gone fails; a few fewer does not', () => {
  assert.deepEqual(checks({ count: { kitK: 0, cityK: 200, badPrograms: [] }, errors: [] }), ['buildingsLost']);
  assert.deepEqual(checks({ count: { kitK: 260, cityK: 180, badPrograms: [] }, errors: [] }), []);
});

test('a program that failed to link, and console errors, fail (driver chatter does not)', () => {
  assert.deepEqual(checks({ count: { kitK: 300, cityK: 200, badPrograms: ['MeshStandardMaterial'] }, errors: [] }), ['shaderErrors']);
  assert.deepEqual(checks({ count: { kitK: 300, cityK: 200, badPrograms: [] }, errors: ['TypeError: x is undefined'] }), ['consoleErrors']);
  assert.deepEqual(checks({ count: { kitK: 300, cityK: 200, badPrograms: [] }, errors: ['[.WebGL-0x1]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels'] }), []);
});

test("Going-to-the-Sun's white-out (measured 12 Dec: brightness 0.724, saturation 0.074) fails three ways", () => {
  const f = checks({ count: { kitK: 300, cityK: 200, badPrograms: [] }, errors: [], frame: { luma: .724, sat: .074 } }, { frame: true });
  assert.deepEqual(f.sort(), ['brighter', 'colourLost', 'whiteOut']);
  // (with no baseline the absolute white-out rule still catches it)
  assert.deepEqual(judge({ count: { kitK: 0, cityK: 0, badPrograms: [] }, errors: [], frame: { luma: .724, sat: .074 } }, null, { frame: true }).map((x) => x.check), ['whiteOut']);
  // Hetch Hetchy's grey road and pale granite (0.558, 0.099) is not a white-out
  assert.deepEqual(judge({ count: { kitK: 0, cityK: 0, badPrograms: [] }, errors: [], frame: { luma: .558, sat: .099 } }, null, { frame: true }), []);
  assert.ok(LIMITS.buildingsMin <= .5);
});

test('every legacy map has sites, and the baseline covers them', () => {
  const sites = JSON.parse(readFileSync(new URL('../tools/qc/legacy-sites.json', import.meta.url), 'utf8'));
  const baseline = JSON.parse(readFileSync(new URL('../tools/qc/legacy-baseline.json', import.meta.url), 'utf8'));
  for (const m of ['pgh', 'cny', 'skan', 'nyc', 'outwest', 'osnabrueck', 'goingtothesun', 'bigsur', 'alpedhuez', 'hetchhetchy', 'endless']) {
    assert.ok(sites[m] && Object.keys(sites[m]).length, `${m}: sites`);
    for (const n of Object.keys(sites[m])) assert.ok(baseline[`${m}:${n}`], `${m}:${n}: in the baseline`);
  }
  // the towns' baselines have their buildings (a baseline written while they were missing would hide the next loss)
  for (const k of ['skan:village', 'skan:homes', 'cny:camillus', 'osnabrueck:markt']) assert.ok(baseline[k].kitK + baseline[k].cityK > 20, `${k}: buildings in the baseline`);
});
