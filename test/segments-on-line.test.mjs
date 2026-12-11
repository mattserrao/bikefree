// [menu review, 11 Dec] segmentsOnLine: which segments a route rides, and where on it
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { segmentsOnLine } from '../js/segments.js';

const KY = 110540, lat0 = 44.3, lon0 = -3.4, KX = 111320 * Math.cos(lat0 * Math.PI / 180);
const ll = (x, y) => [lat0 + y / KY, lon0 + x / KX];
// a straight road east, 0–3000 m; a segment on it from 1000 to 1600 m
const def = { id: 's1', name: 'S', kind: 'climb', path: Array.from({ length: 61 }, (_, i) => ll(1000 + i * 10, 0)) };
const line = (xs) => xs.map((x, i) => { const [lat, lon] = ll(x, 0); return { lat, lon, m: i * 20 }; });

test('a route along the segment lists it where it rides it', () => {
  const pts = line(Array.from({ length: 151 }, (_, i) => i * 20));
  const on = segmentsOnLine([def], pts);
  assert.equal(on.length, 1);
  assert.ok(Math.abs(on[0].fromM - 1000) <= 40 && Math.abs(on[0].toM - 1600) <= 40, JSON.stringify(on));
});
test('the other way, or off to one side, it is not ridden', () => {
  assert.equal(segmentsOnLine([def], line(Array.from({ length: 151 }, (_, i) => 3000 - i * 20))).length, 0);
  const side = Array.from({ length: 151 }, (_, i) => { const [lat, lon] = ll(i * 20, 120); return { lat, lon, m: i * 20 }; });
  assert.equal(segmentsOnLine([def], side).length, 0);
});
test('two laps list it twice; part-way through it does not count', () => {
  const lap = Array.from({ length: 151 }, (_, i) => i * 20);
  const two = [...lap, ...lap].map((x, i) => { const [lat, lon] = ll(x, 0); return { lat, lon, m: i * 20 }; });
  assert.equal(segmentsOnLine([def], two).length, 2);
  assert.equal(segmentsOnLine([def], line(Array.from({ length: 80 }, (_, i) => 1300 + i * 20))).length, 0);
});
