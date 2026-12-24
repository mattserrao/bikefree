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
test('the pier and the boats stand on the water, the inn by the start', () => {
  const pier = S.place.find((p) => p.asset === 'sk_pier'); assert.ok(pier.yAbs > 264 && pier.yAbs < 265.5); assert.ok(S.place.some((p) => p.asset === 'sk_inn'));
  assert.ok(S.place.filter((p) => /^mv_/.test(p.asset)).every((p) => Math.abs(p.yAbs - 263.3) < .1)); assert.ok(S.boards.every((b) => b.front), 'the boards face the rider');
});
test('segments, achievements and a tour', () => {
  assert.deepEqual(J('routes/cities/skaneateles-segments.json').segments.filter((s) => s.kind === 'climb').map((s) => s.name), ['Nunnery Road', 'The ridge']);
  assert.ok(TOUR_BY_ID['upstate-ny'].stages.some((s) => s.item === 'builtin-park-skaneateles'));
});
