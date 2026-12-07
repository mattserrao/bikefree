// Long Valley (Project doc claude/long-valley-plan.md): the fictional map's own checks on its committed files
// (tools/longvalley/qc_longvalley.mjs — grade, drops with their parapets, decks, tunnels, the lake, ways in the water,
// the ride's sun) and the shared sun curve the graph worlds and Endless read.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { runChecks } from '../tools/longvalley/qc_longvalley.mjs';
import { dayAt, DAY, RIDE_DAY, rideFraction } from '../js/world/toolbox/atmosphere/sun-curve.js';

test('Long Valley: no failing map checks', () => {
  const { findings } = runChecks();
  const fails = findings.filter((f) => f.severity === 'fail');
  assert.deepEqual(fails.map((f) => `${f.check}: ${f.note}`), []);
});

test('Long Valley: the named rides are there, the loop about 45 km', () => {
  const presets = JSON.parse(readFileSync(new URL('../routes/cities/longvalley-presets.json', import.meta.url), 'utf8'));
  const list = presets.presets || presets;
  const ids = list.map((p) => p.id);
  for (const id of ['lv-loop', 'lv-valley', 'lv-coast-canal', 'lv-wall-sky', 'lv-headland']) assert.ok(ids.includes(id), id);
  const loop = list.find((p) => p.id === 'lv-loop');
  assert.ok(loop.lengthM > 43000 && loop.lengthM < 48000, `loop ${loop.lengthM} m`);
});

test('sun curve: the ride runs dawn → golden hour → night', () => {
  assert.ok(dayAt(0, RIDE_DAY).elev < 6);
  assert.ok(dayAt(0.36, RIDE_DAY).elev > 50);
  assert.ok(dayAt(0.72, RIDE_DAY).golden);
  assert.ok(dayAt(1, RIDE_DAY).night > 0.99 && dayAt(1, RIDE_DAY).elev < -10);
  assert.equal(rideFraction(22500, 45000, 0), 0.5);
  assert.ok(Math.abs(rideFraction(0, 0, 45 * 60) - 0.5) < 1e-9);   // (a free ride: 90 minutes a day)
});

test('sun curve: Endless keeps its own day (unchanged keys)', () => {
  assert.equal(DAY.length, 8);
  assert.equal(dayAt(0.4).elev, 55);
  assert.equal(dayAt(0.86).sun, '#ffcf92');
});

test('Long Valley: the Blender kits pass the asset lint (foot, scale, LODs, budget, normals, names)', async () => {
  const { lintKits } = await import('../tools/longvalley/asset_lint.mjs');
  assert.deepEqual(lintKits().findings.map((f) => `${f.check} ${f.kit} ${f.asset}: ${f.note}`), []);
});

// ([2 Dec] a syntax slip in a model module only showed in the browser — the landmarks failed and a map QC sweep read
//  a bare map as clean: each Long Valley module parses)
test('Long Valley: the model modules parse', async () => {
  const { readdirSync } = await import('node:fs');
  const { execFileSync } = await import('node:child_process');
  const dir = new URL('../js/world/toolbox/landmarks/longvalley/', import.meta.url);
  for (const f of readdirSync(dir).filter((n) => n.endsWith('.js'))) execFileSync(process.execPath, ['--check', new URL(f, dir).pathname]);
});
