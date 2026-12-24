// [patios treatment, 23 Dec 2026] walls that hold a hillside back from a pavement (js/world/toolbox/roadside/bank-walls.js), and the Andean building styles
import test from 'node:test'; import assert from 'node:assert/strict';
import { wallFor, even } from '../js/world/toolbox/roadside/bank-walls.js';
import { ANDES, ANDES_SHOPS, wideBog, uprightBog } from '../js/world/toolbox/city/kinds-andes.js';

test('a wall is as high as the bank behind it asks', () => {
  assert.equal(wallFor([[1, 0], [3, .1], [5, -2]]), 0); assert.ok(Math.abs(wallFor([[1, 1], [5, 3]], .2) - 2) < 1e-9);
});
test('heights along a wall: holes closed, short runs left out, never across a street, low at both ends', () => {
  const H = [0, 0, 2, 2, 2, 2, 0, 0, 2, 2, 2, 2, 2, 0, 0], a = even(H); assert.ok(a.slice(2, 13).every((h) => h > 0)); assert.ok(a[2] < .5 && a[12] < .5 && a[7] > .5); assert.equal(a[0], 0); assert.equal(a[14], 0);
  const shut = H.map((_, i) => i === 7), b = even([0, 2, 2, 2, 2, 2, 2, 0, 2, 2, 0], shut); assert.equal(b[7], 0); assert.equal(b[8], 0); assert.ok(b[3] > 1);
});
test('the Andean styles: storeys that make sense, a board for every shop', () => {
  for (const [k, q] of Object.entries(ANDES)) { assert.ok(k.startsWith('co-')); assert.ok(q.minM < q.maxM && q.fh > 2.5); assert.ok(Math.abs(q.mix.reduce((n, m) => n + m[1], 0) - 1) < .011, k); if (q.back) assert.ok(ANDES[q.back[0]]); }
  for (const k of Object.keys(ANDES_SHOPS)) assert.ok(ANDES[k]); for (let i = 0; i < 104; i++) assert.match(wideBog(i), /^[A-ZÁÉÍÓÚÑ]+ [A-ZÁÉÍÓÚÑ ]+$/); for (let i = 0; i < 96; i++) assert.ok(uprightBog(i).length > 2);
});
