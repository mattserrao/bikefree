// [tree-look 30 Nov] The world-wide planting rules (js/world/toolbox/vegetation/tree-rules.js): half the trees kept,
// the kept ones 25 % bigger, the giants towering, the small plants untouched, and a list never ruled twice.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { ruleTrees, TREE_RULES, GIANT, keepTree } from '../js/world/toolbox/vegetation/tree-rules.js';

const H = { maple: 20, fir0: 16, fern: 1 };
const heightOf = (t) => H[t.sp] * (t.sy ?? t.s);
const stand = (sp, n = 4000) => Array.from({ length: n }, (_, i) => ({ x: (i % 63) * 7.3 + i * .011, z: Math.floor(i / 63) * 6.1, sp, s: 1, sy: 1 }));

test('about half the trees are kept, the same ones every time', () => {
  const a = ruleTrees(stand('maple'), heightOf), b = ruleTrees(stand('maple'), heightOf);
  assert.ok(Math.abs(a.length / 4000 - TREE_RULES.keep) < .04, `kept ${a.length} of 4000`);
  assert.deepEqual(a.map((t) => [t.x, t.z]), b.map((t) => [t.x, t.z]));
  for (const t of a) assert.ok(keepTree(t.x, t.z));
});

test('the kept trees are 25 % bigger; a giant taller and wider again', () => {
  const [m] = ruleTrees(stand('maple', 50), heightOf), [f] = ruleTrees(stand('fir0', 50), heightOf);
  assert.equal(m.s, 1.25); assert.equal(m.sy, 1.25);
  assert.ok(GIANT.test('fir0') && !GIANT.test('maple'));
  assert.ok(f.sy > 1.6 && f.s > 1.35, `giant ${f.s} × ${f.sy}`);
});

test('the understory is neither thinned nor grown, and a ruled list is left alone', () => {
  const ferns = ruleTrees(stand('fern', 500), heightOf);
  assert.equal(ferns.length, 500); assert.equal(ferns[0].s, 1);
  const once = ruleTrees(stand('maple', 400), heightOf), n = once.length, s = once[0].s;
  ruleTrees(once, heightOf);
  assert.equal(once.length, n); assert.equal(once[0].s, s);
  const r = [{ x: 1, z: 2, sp: 'maple', s: 1, sy: 1, ruled: true }];
  assert.equal(ruleTrees(r, heightOf)[0].s, 1);
});
