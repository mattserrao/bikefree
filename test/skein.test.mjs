// [central park treatment, 24 Dec 2026] geese off a water: they sit, go up together, make a V and keep a rider's pace; the scene's sights stand where the ride can see them
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { place, wedge } from '../js/world/toolbox/life/skein.js';
const B = Array.from({ length: 21 }, (_, i) => ({ a: i % 5 * 4, l: i % 7 * 3, k: (i * .37) % 1, wait: i * .05, ...wedge(i) }));

test('on the water until they go, then up and never back down', () => {
  for (const b of B) { assert.equal(place(b, -1).y, 0); let y = 0; for (let t = 0; t < 25; t += .5) { const q = place(b, t); assert.ok(q.y >= y - .8, `${t}`); y = q.y; } assert.ok(y > 14 && y < 40, `${y}`); }
});
test('after a quarter of a minute they fly in a V, behind one leader, at about a rider’s pace', () => {
  const at = B.map((b) => place(b, 16)); for (let i = 1; i < at.length; i++) assert.ok(at[i].a < at[0].a); assert.ok(at[1].l > at[0].l && at[2].l < at[0].l);
  const v = (place(B[0], 20).a - place(B[0], 16).a) / 4; assert.ok(v > 5 && v < 11, `${v}`);
});
test('Central Park: rows stand back wherever the camera turns to a sight, and nobody stands alone along the drive', async () => {
  const S = JSON.parse(readFileSync(new URL('../routes/scenes/centralpark.json', import.meta.url), 'utf8')), names = S.glances.map((g) => g.name); for (const n of ['Bethesda Terrace', 'Belvedere Castle', 'Bow Bridge', 'The Reservoir', 'Harlem Meer']) assert.ok(names.includes(n), n);
  const row = (m, sd) => S.treeRows.some((q) => q.sides === sd && q.everyM < 40 && q.fromM < m && q.toM > m); for (const [m, sd] of [[1990, 'left'], [8480, 'left'], [9220, 'left'], [7640, 'left'], [5400, 'right']]) assert.ok(!row(m, sd), `${m}`);
  assert.ok(!S.raceDay.crowd.some((c) => c.toM - c.fromM > 1000));
});
