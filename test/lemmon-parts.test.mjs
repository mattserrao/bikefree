// Mount Lemmon's parts [lemmon treatment, 26 Dec 2026]: drawn together to 27 km, five belts of trees, hoodoos on both sides of the road; what it added to shared parts is off unless asked for.
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync, readdirSync } from 'node:fs'; import { gunzipSync } from 'node:zlib';
import { ENGINE_ROUTES } from '../js/engine/routes.js'; import { kindOf } from '../js/engine/species.js'; import { byHeight } from '../js/engine/under.js';
const text = (p) => readFileSync(new URL(`../${p}`, import.meta.url), 'utf8'), read = (p) => JSON.parse(text(p)), S = read('routes/scenes/lemmon.json'), R = read('routes/parks/index.json').find((r) => r.id === 'lemmon');
test('about 27 km, to the edge behind Summerhaven', () => { assert.ok(R.distanceM > 26400 && R.distanceM < 27800, `${R.distanceM}`); });
test('its trees are known by name', () => { for (const n of Object.values(ENGINE_ROUTES.lemmon.trees)) assert.ok(kindOf(n), n); });
test('undergrowth by height: a kind without a table stays as it was', () => {
  const o = { name: 'fern', where: () => .8 }, w = o.where; assert.equal(byHeight(o, { sage: [[0, 1]] }).where, w);
  const f = byHeight({ name: 'stone1', where: () => 1 }, { stone: [[1000, 0], [1200, 1]] }).where; assert.equal(f({ h: 900 }), 0); assert.equal(f({ h: 1100 }), .5); assert.equal(f({ h: 1300 }), 1);
  assert.deepEqual(Object.entries(ENGINE_ROUTES).filter(([, r]) => r.under?.byM).map(([id]) => id), ['lemmon']);
});
test('hoodoos stand on both sides at Windy Point, each shape kept once', () => {
  const b = gunzipSync(readFileSync(new URL('../models/lemmon/rock.bin.gz', import.meta.url))), J = JSON.parse(b.subarray(4, 4 + b.readUInt32LE(0)).toString()); assert.ok(J.rocks.length > 60); assert.ok(new Set(J.rocks.filter((r) => !r.name.startsWith('wall')).map((r) => r.levels[0].v[0])).size < 30);
});
test('the retired Windy Point and the others made from Swartberg keep the scene they were made from', () => { assert.ok(read('tools/swartberg/template.json').trees); const W = read('routes/scenes/windypoint.json'); assert.ok(!W.sculptedRock && !W.roadKit && W.place.some((p) => p.asset === 'lm_hoodoos')); for (const f of readdirSync(new URL('../models/lemmon/', import.meta.url))) assert.ok(/^(rock\.bin\.gz|street\.json(\.gz)?)$/.test(f), f); });
