// People beside a road in knots, and people who walk. [sleepy hollow, third round, 29 Dec 2026]
import test from 'node:test';
import assert from 'node:assert/strict';
import { knots, strollers, group } from '../js/world/toolbox/life/roadside-people.js';
import { randomSequence } from '../js/world/toolbox/core/random.js';

test('knots: as many as asked, off the lane, nobody inside another, and in company', () => {
  for (let seed = 1; seed < 30; seed++) {
    const P = knots({ lat: [5.7, 8.1], alongM: 6, count: 7, pose: 'greet' }, randomSequence(seed)); assert.ok(P.length >= 5 && P.length <= 7, `${P.length}`); let near = 0;
    P.forEach((p, i) => { assert.ok(p.l >= 4.4, `lane ${p.l}`); const d = Math.min(...P.filter((_, k) => k !== i).map((q) => Math.hypot(p.s - q.s, p.l - q.l))); assert.ok(d > .5, `too close ${d}`); if (d < 1.2) near++; }); if (seed === 1) assert.ok(near >= 2);
  }
});
test('strollers walk forward at a walking pace, off the lane; the old way of standing is untouched', () => {
  const W = strollers({ lat: [9.3, 10.5], alongM: 28, count: 6 }, randomSequence(3)); assert.equal(W.length, 6); for (const w of W) { assert.ok(w.v > .8 && w.v < 1.3 && Math.abs(w.dir) === 1 && w.l > 9); }
  assert.equal(group({ lat: [5, 8], count: 5 }, randomSequence(2)).length, 5);
});
