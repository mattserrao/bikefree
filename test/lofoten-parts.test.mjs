// [lofoten treatment, 24 Dec 2026] The parts made for Lofoten's winter: the open gallery's roof and lamps, the plough's banks, an orca's breath, a track of headlamps. Pure sums, no pictures.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { roofAt, lampLight } from '../js/world/toolbox/structures/open-gallery.js';
import { crest, openAt } from '../js/world/toolbox/roadside/snow-banks.js';
import { surfacing, orcaGeometry } from '../js/world/toolbox/life/sea-pod.js';
import { along } from '../js/world/toolbox/effects/slope-lights.js';

test('the gallery\'s roof rises towards the hill, and its lamps light the wall most beside them', () => {
  for (let l = 5; l > -30; l--) assert.ok(roofAt(l - 1) >= roofAt(l), String(l)); assert.ok(roofAt(5) > 6);
  const at = (m) => lampLight(m, -4.6, 3, [0, 1, 0], 120, 12); assert.ok(at(18) > at(24) && at(24) > 0); assert.equal(Math.round(at(54) * 1e6), Math.round(at(66) * 1e6));
});
test('a snowbank is shut in a gap, full beside it, and never higher than its crest', () => {
  assert.equal(openAt(100, 1, [[90, 110, 0]]), 0); assert.equal(openAt(140, 1, [[90, 110, 0]]), 1); assert.equal(openAt(100, 1, [[90, 110, -1]]), 1);
  for (let s = 0; s < 3000; s += 7) for (const sd of [-1, 1]) assert.ok(crest(s, sd) > .25 && crest(s, sd) <= 1.01);
});
test('an orca goes under between two breaths, and is a small model', () => {
  assert.equal(surfacing(6).y, 0); assert.ok(surfacing(1.7).y > .99 && surfacing(1.7).blow > .8); assert.ok(orcaGeometry().index.count / 3 < 400);
});
test('a track is walked up and back down', () => {
  const T = [[0, 0, 0], [10, 0, 0], [10, 10, 0]]; assert.deepEqual(along(T, 5), [5, 0, 0]); assert.deepEqual(along(T, 15), [10, 5, 0]); assert.deepEqual(along(T, 25), [10, 5, 0]);
});
test('Lofoten in February: open galleries, no sheep, no summer gardens, snow on the roofs', () => {
  const s = JSON.parse(readFileSync(new URL('../routes/scenes/lofoten.json', import.meta.url), 'utf8')); assert.ok(s.mountainRoad.tunnels.every((t) => t.open)); assert.ok(s.noHerds && s.homes.snow && s.raceDay.winter && s.homes.without.includes('yd_seto')); assert.ok(!s.place.some((p) => p.asset === 'no_snowport'));
});

test('a snowed turf roof loses its tufts, not its plane', async () => {
  const { shorn } = await import('../js/world/toolbox/city/old-town.js');
  const p = new Float32Array([0, 5, 0, .2, 5, 0, 0, 5.05, .2, 0, 5, 0, 4, 5, 0, 0, 7, 4]), c = new Uint8Array(Array(6).fill([95, 106, 58, 255]).flat());
  assert.deepEqual([...shorn(new Uint16Array([0, 1, 2, 3, 4, 5]), c, p)], [3, 4, 5]);
});
