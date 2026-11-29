import test from 'node:test';
import assert from 'node:assert/strict';
import { PEDESTRIANS, CYCLIST_SHARE, OLD_STYLE_CYCLISTS, cyclists, pedestrians } from '../js/world/toolbox/life/population.js';

test('nobody on foot', () => {
  assert.equal(PEDESTRIANS, false);
  for (const n of [0, 1, 8, 35, 130]) assert.equal(pedestrians(n), 0);
});

test('a quarter of the cyclists (ride test 29 Nov: half of the earlier half), and no old-style crowd cyclists', () => {
  assert.equal(CYCLIST_SHARE, 0.25);
  assert.equal(OLD_STYLE_CYCLISTS, false);
  assert.deepEqual([0, 1, 4, 6, 8, 12, 18, 26].map(cyclists), [0, 1, 1, 2, 2, 3, 5, 7]);
});
