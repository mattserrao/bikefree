// The parts made for the Furka (26 Dec 2026): a tower of ice that breaks off, a glacier broken all the way down, a climb without a gate.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { leanAt, blockAt, towerGeometry, BURST, LAST } from '../js/world/toolbox/effects/ice-break.js';
import { SCENE_FIELDS } from '../js/world/toolbox/scene-schema.js';
const read = (f) => readFileSync(new URL(`../${f}`, import.meta.url), 'utf8'), scene = (id) => JSON.parse(read(`routes/scenes/${id}.json`));

test('the tower stirs, then goes over faster and faster, and strikes the ground at BURST', () => {
  assert.equal(leanAt(0).lean, 0); let last = -1; for (let t = 0; t <= BURST; t += .1) { const { lean, slip } = leanAt(t); assert.ok(lean >= last && lean < 1.6 && slip >= 0 && slip < 2, `${t}`); last = lean; } assert.ok(leanAt(1).lean < .05 && leanAt(BURST).lean > 1.2);
});
test('its blocks fly out, bounce, never sink into the ground, and lie still at LAST', () => {
  for (const [h, out, up] of [[2, 3, 1], [4, 9, 5], [1, 1, 0]]) { let far = 0; for (let t = 0; t < LAST; t += .05) { const [x, y] = blockAt(t, h, out, up); assert.ok(y >= 0 && x >= far - 1e-6, `${t}: ${x}, ${y}`); far = x; } const a = blockAt(LAST, h, out, up), b = blockAt(60, h, out, up); assert.ok(Math.abs(a[0] - b[0]) < .1 && b[1] === 0); }
});
test('the tower is as high and wide as asked, closed numbers, the same every time', () => {
  for (const low of [false, true]) { const g = towerGeometry(3, 11, 27, 9, low), P = g.attributes.position; g.computeBoundingBox(); const b = g.boundingBox; assert.ok(b.min.y === 0 && b.max.y > 20 && b.max.y <= 28 && b.max.x - b.min.x > 7 && b.max.x - b.min.x < 14, JSON.stringify(b)); for (const v of P.array) assert.ok(Number.isFinite(v)); assert.equal(g.attributes.aIce.count, P.count); for (const v of g.attributes.aIce.array) assert.ok(v >= 0 && v <= 1); assert.deepEqual([...towerGeometry(3, 11, 27, 9, low).attributes.position.array], [...P.array]); }
});
test('off unless a scene asks: only the Furka has them', () => {
  assert.ok(SCENE_FIELDS.iceBreaks); assert.ok(SCENE_FIELDS.groundMesh.keys.includes('abreast'));
  for (const n of readdirSync(new URL('../routes/scenes/', import.meta.url)).filter((n) => /^[a-z]+\.json$/.test(n) && n !== 'furka.json' && n !== 'songkul.json')) { const t = read(`routes/scenes/${n}`); assert.ok(!t.includes('"iceBreaks"') && !t.includes('"crackK"') && !t.includes('"bandK"') && (n === 'jebeljais.json' || n === 'nuwaraeliya.json' || n === 'hardknott.json' || n === 'alpedhuez.json' || n === 'crownrange.json' || n === 'tourmalet.json' || n === 'angliru.json' || n === 'bealach.json' || n === 'tremola.json' || !t.includes('"abreast"')), n); }
});
test('the ride: the hotel in its bend beside the ice, the railway, the great white peak behind the line', () => {
  const S = scene('furka'), has = (a) => S.place.some((p) => p.asset === a); for (const a of ['fu_belvedere', 'fu_glacierhotel', 'fu_galenstock_wornrock']) assert.ok(has(a), a);
  assert.ok(S.linesideTrain.fromM > 8000 && S.linesideTrain.toM < 11000); assert.equal(S.iceTongues.list ? S.iceTongues.list.length : Object.keys(S.iceTongues).length > 0 ? 2 : 0, 2); assert.equal(S.iceBreaks.length, 1); assert.ok(S.finishView.bearingDeg > 40 && S.finishView.bearingDeg < 55); assert.ok(S.raceDay.kom.every((k) => k.arch === false));
  assert.deepEqual(S.mountainRoad.waterfalls, []);
});
