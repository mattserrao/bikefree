// Skaneateles Lake, the first of the routes that take the grid maps' place. [grid replacements, 24 Dec 2026]
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { TOUR_BY_ID } from '../js/race/tours.js';

const J = (p) => JSON.parse(readFileSync(new URL(`../${p}`, import.meta.url))), S = J('routes/scenes/skaneateles.json');
const head = (p) => { const b = gunzipSync(readFileSync(new URL(`../${p}`, import.meta.url))); return JSON.parse(b.subarray(8, 8 + b.readUInt32LE(4))); };

test('the lake lies at its own height, not at the lowest Finger Lake’s', () => {
  const L = head('routes/scenes/skaneateles-terrain.grid.bin.gz').lakes.list, near = L.filter((l) => l.areaHa > 2000 && l.lon > -76.45);
  assert.ok(near.length, 'the lake is there'); for (const l of near) assert.ok(Math.abs(l.level - 263.3) < .5, `${l.level} m`);
});
test('the pier, the docks and the boats lie on the water; the inn, the gazebo and the shops stand in the village', () => {
  const T = S.roadKit.items, at = (n) => T.filter((q) => q.asset === n); assert.equal(at('pier').length, 1); for (const n of ['pier', 'dock', 'dockb', 'boathouse', 'boathouseb', 'mooring', 'raft']) assert.ok(at(n).length && at(n).every((q) => Math.abs(q.y - 263.3) < .2), n);
  for (const n of ['inn', 'gazebo', 'icecream']) assert.ok(at(n).length === 1 && at(n)[0].atM < 300, n); assert.ok(T.filter((q) => /^shop/.test(q.asset) && q.atM < 460).length > 20, 'a closed row of shops'); assert.ok(S.boards.every((b) => b.front), 'the boards face the rider');
  assert.ok(T.every((q) => q.y != null || q.lat >= 4.3), 'nothing stands in the lane'); assert.equal(S.lakeFleet.waterM, 263.3); assert.ok(S.place.length, 'without a placed model the game draws no animals, roadside people or boats'); assert.ok(S.terrainBuild.mapLakesSkip.includes('Finger Lakes'));
});
test('segments, achievements and a tour', () => {
  assert.deepEqual(J('routes/cities/skaneateles-segments.json').segments.filter((s) => s.kind === 'climb').map((s) => s.name), ['Nunnery Road', 'The ridge']);
  assert.ok(TOUR_BY_ID['upstate-ny'].stages.some((s) => s.item === 'builtin-park-skaneateles'));
});
