// Valle Sagrado's own parts (26 Dec 2026): the festival on the terraces, the crops on the painted fields, the calmer adobe, the river that never climbs, and what the route promises.
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync, readdirSync } from 'node:fs'; import { gzipSync } from 'node:zlib';
import { stepAt } from '../js/world/toolbox/life/terrace-dance.js';
import { sacredOf, MORE_SACRED } from '../js/engine/sacred-crops.js';
import { ENGINE_ROUTES } from '../js/engine/routes.js';
const url = (p) => new URL(`../${p}`, import.meta.url), read = (p) => JSON.parse(readFileSync(url(p), 'utf8')), S = read('routes/scenes/vallesagrado.json');

test('the dance: arms go up and down, the turn is made whole and together, the skirt lies again after it', () => {
  assert.equal(stepAt(0).flare, 0); assert.ok(stepAt(6.85).flare > .95 && stepAt(6.85).arms > .8); assert.ok(Math.abs(stepAt(7.9).turn - Math.PI * 2) < 1e-6 && stepAt(3).turn === 0); let lo = 1, hi = 0; for (let b = 0; b < 6; b += .1) { const a = stepAt(b).arms; lo = Math.min(lo, a); hi = Math.max(hi, a); } assert.ok(lo < .2 && hi > .95); });
test('everyone at the festival stands on a step, in a ring or beside the way, none on the road', () => {
  const D = read(S.terraceDance.file); assert.ok(D.d.length > 1200 && D.d.length < 2200, String(D.d.length)); for (const [x, y, z, , row] of D.d) { assert.ok(Math.hypot(x, z) < 190 && y >= 0 && y < 80); if (row < 100) assert.ok(Math.abs(y - row * 4.2 - .02) < .02, `row ${row}: ${y}`); } });
test('the painted fields name every crop, and only those', () => {
  assert.deepEqual([163, 181, 197, 212, 232].map((v) => sacredOf(v / 255)), ['red', 'gold', 'orange', 'maize', 'barley']); assert.equal(sacredOf(.3), null); assert.equal(sacredOf(1), null); assert.ok(MORE_SACRED.sacredcrops && ENGINE_ROUTES.vallesagrado.under.more.includes('sacredcrops') && S.landPaint.plots); });
test('every thing beside the road is in the kit, none in the lane; the line under the terraces stays where it was', () => {
  const kit = read(S.roadKit.kit).assets; for (const q of S.roadKit.items) { assert.ok(kit[q.asset], q.asset); if (!q.ll) assert.ok(q.lat >= 6, `${q.asset} at ${q.atM}`); } assert.equal(S.raceDay.finishM, 19220); assert.equal(read('routes/cities/vallesagrado-segments.json').segments.length, 3); assert.ok(!/camper|motorhome/i.test(JSON.stringify(S))); });
test('what the route brings weighs little over two megabytes', () => { let kb = 0; for (const f of readdirSync(url('models/vallesagrado/'))) kb += gzipSync(readFileSync(url(`models/vallesagrado/${f}`))).length / 1024; assert.ok(kb < 2250, `${Math.round(kb)} kB`); });
test('no other route has them', () => { for (const f of readdirSync(url('routes/scenes/')).filter((f) => /^[a-z0-9]+\.json$/.test(f) && f !== 'vallesagrado.json' && f !== 'snaefell.json')) { const s = read(`routes/scenes/${f}`); assert.ok(!s.terraceDance && (f === 'capepoint.json' || f === 'crownrange.json' || (f === 'nuwaraeliya.json' && !s.homes.earth) || !s.homes?.earth && !s.homes?.dropM) && !s.homes?.leave && !s.oldTown?.earth, f); } });
