// lane_check.py and ride_check.mjs (tools/polish): without --full a road kit counts only on the routes whose own marker is named in them, so that an older route's numbers stay; with --full it counts on every route. [toolbox review, 1 Jan 2027]
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { rideCheck, loadFull } from '../tools/polish/ride_check.mjs';

const ROOT = fileURLToPath(new URL('../', import.meta.url)), ID = 'monza';      // (a road kit, and none of the markers)
const PY = spawnSync('python3', ['-c', 'import numpy']).status === 0;
const scene = JSON.parse(readFileSync(new URL(`../routes/scenes/${ID}.json`, import.meta.url), 'utf8'));
const lane = (...a) => spawnSync('python3', ['tools/polish/lane_check.py', ...a], { cwd: ROOT, encoding: 'utf8' });

test('the lane check reads a road kit without a marker only with --full', { skip: !PY && 'no python3 with numpy' }, () => {
  assert.ok(scene.roadKit?.items.length && !scene.street);
  const was = lane(ID); assert.equal(was.stdout, `${ID}: no street kit\n`); assert.equal(was.status, 0, was.stderr);
  for (const a of [[ID, '--full'], ['--full', ID]]) assert.match(lane(...a).stdout, new RegExp(`^${ID}: ${scene.roadKit.items.length} street things, \\d+ in the lane$`, 'm'));
});

test('the ride check counts what has no marker only with --full', async () => {
  const a = rideCheck('stelvio').numbers;
  assert.throws(() => rideCheck('stelvio', { full: true }), /loadFull/);
  await loadFull(); const b = rideCheck('stelvio', { full: true }).numbers;
  assert.ok(b.close > a.close, `${b.close} > ${a.close}`); assert.ok(b.chapterM < a.chapterM); assert.deepEqual(rideCheck('stelvio').numbers, a);
});

test('the markers still stand before the lines they guard', () => {
  const js = readFileSync(new URL('../tools/polish/ride_check.mjs', import.meta.url), 'utf8');
  for (const t of ['if (!full && (scene.zipLine', 'if (!full && !scene.zipLine', 'if (scene.mailCoach || full) for (const w of scene.terraceWalls', 'if ((mob || full) && scene.sculptedRock)', 'if (full) everything(']) assert.equal(js.split(t).length, 2, t);
});
