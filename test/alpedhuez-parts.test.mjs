// Alpe d'Huez's own parts: the 21 numbers in order, the fans who run and always leave the rider room, no real rider on a sign. [alpedhuez treatment, 26 Dec 2026]
import { test } from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync, readdirSync } from 'node:fs';
import { fanAt } from '../js/world/toolbox/life/fan-run.js';
const read = (f) => readFileSync(new URL(`../${f}`, import.meta.url), 'utf8'), S = JSON.parse(read('routes/scenes/alpedhuez.json'));

test('a running fan never comes nearer the road\'s middle than 1.9 m, never jumps, and is out of the way before the wheel', () => {
  for (const lead of [2.5, 5, 7.7]) for (const lat of [1, 2.7]) {
    const p = { m0: 100, lead, far: 50, wide: .4 }; let was = fanAt(p, 0, lat);
    for (let s = 0; s < 260; s += .5) { const q = fanAt(p, s, lat); assert.ok(q.lat >= 1.9, `${s}`); assert.ok(Math.abs(q.m - was.m) < 1.4 && Math.abs(q.lat - was.lat) < .35, `${s}`); if (Math.abs(q.m - s) < 1) assert.ok(q.lat > 2, `${s} ${q.lat}`); was = q; }
    assert.equal(fanAt(p, 0, lat).run, 0); assert.equal(fanAt(p, 259, lat).run, 0);
  }
});
test('every bend has its number once, each in its place up the mountain', () => {
  const N = S.roadKit.items.filter((q) => /^ah_nr/.test(q.asset)).sort((a, b) => a.atM - b.atM).map((q) => +q.asset.slice(5)); assert.deepEqual(N, Array.from({ length: 21 }, (_, i) => 21 - i));
  const B = S.boards.filter((b) => b.kind === 'bend'); assert.equal(B.length, 21); assert.ok(B.every((b) => !b.lines));
});
test('every model of its kit exists, and only this route runs fans', () => {
  const A = JSON.parse(read('models/alpedhuez/street.json')).assets; for (const q of S.roadKit.items) assert.ok(A[q.asset], q.asset);
  for (const f of readdirSync(new URL('../routes/scenes/', import.meta.url))) if (/^[a-z0-9]+\.json$/.test(f) && f !== 'angliru.json' && f !== 'alpedhuez.json') assert.ok(!read(`routes/scenes/${f}`).includes('"fanRun"'), f);
});
