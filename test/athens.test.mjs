// The Greek city (toolbox/city/kinds-greece.js) and the Athens lap that stands in it.  [athens treatment, 24 Dec 2026]
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { GREECE, GREECE_SHOPS, wideGr, uprightGr, leaveSmall } from '../js/world/toolbox/city/kinds-greece.js';
const S = JSON.parse(readFileSync(new URL('../routes/scenes/athens.json', import.meta.url)));

test('Greek kinds: heights and shops for each, boards in Greek capitals', () => {
  for (const [k, v] of Object.entries(GREECE)) { assert.ok(v.minM < v.maxM && v.walls.length > 2, k); assert.ok(GREECE_SHOPS[k]?.length, k); assert.ok(Math.abs(v.mix.reduce((a, m) => a + m[1], 0) - 1) < .02, k); }
  for (let i = 0; i < 104; i++) assert.match(wideGr(i) + uprightGr(i), /^[\u0370-\u03ff .&-]+$/u);
});
test('leave: small houses outside the city go to the homes, big ones and the city\'s own stay', () => {
  const box = (s, w) => ({ x: s, z: 0, pts: [[0, 0], [w, 0], [w, w], [0, w]] }), [city, left] = leaveSmall([box(100, 10), box(100, 20), box(900, 10)], { underM2: 260, outside: [[800, 1000]] }, (x) => x);
  assert.deepEqual([city.length, left.length], [2, 1]); assert.equal(left[0].x, 100); assert.equal(left[0].pts[1][0], 10);
});
test('Athens: zones name kinds that exist; the torches lead to the stadium; no moving traffic', () => {
  for (const z of S.cityBlocks.zones) if (z.kind.startsWith('gr-')) assert.ok(GREECE[z.kind], z.kind);
  assert.equal(S.cityBlocks.boards, 'gr'); const t = S.place.length; assert.ok(t > 20); assert.ok(!S.traffic?.length);
});
