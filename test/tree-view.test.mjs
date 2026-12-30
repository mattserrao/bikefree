// Which trees round the rider are drawn, and which only throw a shadow (js/engine/trees.js inView, shadeInView). [performance, 29 Dec 2026]
import test from 'node:test'; import assert from 'node:assert/strict'; import { inView, shadeInView } from '../js/engine/trees.js';

test('a tree before the eye shows, one behind it or far to the side does not', () => {
  assert.ok(inView(30, 5, .9, 8)); assert.ok(inView(30, -30, .9, 8)); assert.ok(inView(-3, 2, .9, 8), 'close behind: its boughs reach in'); assert.ok(!inView(-20, 0, .9, 8)); assert.ok(!inView(10, 40, .9, 8)); assert.ok(!inView(10, -40, .9, 8));
});
test('a tree behind the eye throws its shadow into the picture when the sun is behind, and not when it is ahead', () => {
  assert.ok(shadeInView(-20, 0, 30, 0, .9, 8)); assert.ok(!shadeInView(-20, 0, -30, 0, .9, 8)); assert.ok(shadeInView(5, 40, 0, -40, .9, 8), 'from the side, across the road'); assert.ok(!shadeInView(5, 40, 0, 40, .9, 8));
  assert.ok(shadeInView(-100, 0, 600, 0, .9, 8), 'a long shadow under a low sun'); assert.ok(shadeInView(-20, -60, 60, 60, .9, 8), 'slanting in');
});
