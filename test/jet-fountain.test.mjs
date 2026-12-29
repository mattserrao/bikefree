// [central park, second round, 24 Dec 2026] Jets in a lake, sun flecks: both only where a route asks.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { amberAt, amber } from '../js/engine/sky.js';
import { inTheWay } from '../js/world/toolbox/life/race-riders.js';
import { dropAt, jetsOf } from '../js/world/toolbox/effects/jet-fountain.js';

test('a drop climbs as high as its jet and falls back', () => { let top = 0; for (let t = 0; t < 4; t += .01) top = Math.max(top, dropAt(18, t)); assert.ok(Math.abs(top - 18) < .05); assert.equal(dropAt(18, 5), 0); assert.equal(jetsOf({ ring: 0 }).length, 1); assert.equal(jetsOf({ highM: 18 }).length, 7); });
test('sun flecks are off unless a route asks', () => { const src = (f) => readFileSync(new URL('../js/engine/' + f, import.meta.url), 'utf8'); assert.match(src('lit.js'), /flecks = \{ k: 0 \}/); assert.equal((src('routes.js').match(/flecks: \./g) || []).length, 2 /* centralpark, monza */); assert.match(src('world.js'), /flecks\.k = this\.own\.flecks \|\| 0/); });
test('jets are one scene\'s', () => { for (const n of readdirSync(new URL('../routes/scenes/', import.meta.url)).filter((q) => q.endsWith('.json') && q !== 'centralpark.json')) assert.ok(!readFileSync(new URL(`../routes/scenes/${n}`, import.meta.url), 'utf8').includes('"jets":'), n); });
test('the amber sky is off unless a look asks, warmest low towards the sun, near nothing overhead', () => { assert.equal(amber.k, 0); const sun = amberAt(0, 1), away = amberAt(0, 0), top = amberAt(1, 1); assert.ok(sun.c[0] / sun.c[2] > away.c[0] / away.c[2] && away.c[0] / away.c[2] > 1.4); assert.ok(top.wash < .05 && Math.abs(top.c[0] - 1) < .05); });
test('a rider level with one\'s own or beside him stays whole, one right behind him dissolves', () => { assert.equal(inTheWay(0, 0), false); assert.equal(inTheWay(.6, 1.6), false); assert.equal(inTheWay(.6, .2), true); assert.equal(inTheWay(2, 2.4), true); assert.equal(inTheWay(.9, 2, true), true); assert.equal(inTheWay(.9, 2), false); });
test('a stretch of barriers whose length divides by 6 m is written down like any other', async () => { const t = (await import('node:fs')).readFileSync(new URL('../js/engine/route-race.js', import.meta.url), 'utf8'); assert.match(t, /s < b \+ 6\.001; s \+= 6/); });
