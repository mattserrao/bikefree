// Sa Calobra's treatment (26 Dec 2026): the road's heights, the knot's bridge, the goats of the rock gap.
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync } from 'node:fs';
import { goatAt } from '../js/world/toolbox/life/wall-goats.js';
import { SCENE_FIELDS } from '../js/world/toolbox/scene-schema.js';
const S = JSON.parse(readFileSync(new URL('../routes/scenes/sacalobra.json', import.meta.url))), ele = [...readFileSync(new URL('../routes/parks/sacalobra.gpx', import.meta.url), 'utf8').matchAll(/<ele>([-\d.]+)/g)].map((m) => +m[1]);

test('it starts just over the water of the cove and ends at the true height of the pass', () => { assert.ok(ele[0] > 4 && ele[0] < 8, `${ele[0]} m`); assert.ok(Math.abs(ele.at(-1) - 682) < 1, `${ele.at(-1)} m`); });

test('the goats wait on their ledges, land on the road ahead of the rider and never come near him', () => {
  const c = S.wallGoats[0], n = c.paths.length; assert.ok(n >= 50); for (const k of Object.keys(c)) assert.ok(SCENE_FIELDS.wallGoats.keys.includes(k), k);
  for (const path of c.paths) for (let i = 1; i < path.length; i++) assert.ok(path[i][2] < path[i - 1][2], 'each leap goes down');
  c.paths.forEach((path, j) => {
    const f = j / (n - 1), slot = c.leadM + c.longM * f, g = { path, at: c.fromM + c.overM * (1 - f), slot, side: 1, end: c.toM + slot * .45 + 12, out: c.out[0] };
    assert.deepEqual([goatAt(c, g, c.fromM - 50).m, goatAt(c, g, c.fromM - 50).run], [path[0][0], 0]); let was = null;
    for (let s = c.fromM - 20; s < c.toM + 60; s += .5) { const p = goatAt(c, g, s); assert.ok(p.m - s > 8 || Math.abs(p.lat) > 3.3, `goat ${j} ${(p.m - s).toFixed(1)} m ahead at ${s}`); if (was) assert.ok(Math.abs(p.m - was.m) < 4 && Math.abs(p.lat - was.lat) < 3, `goat ${j} jumps at ${s}`); was = p; }
  });
});
