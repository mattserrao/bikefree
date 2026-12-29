// The next regions' groundwork (22 Dec 2026): trees the engine knows, animals that build, herds and road paint by country, and roads kept out of the app until a route is built.
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync } from 'node:fs';
import { kindOf, SPECIES } from '../js/engine/species.js'; import { KINDS, FORMS, CROWNS_MORE } from '../js/engine/more-trees.js';
import { ANIMALS, animalGeometry } from '../js/world/toolbox/life/figures/animals.js'; import { herdsFor } from '../js/world/toolbox/life/regional-herds.js'; import { countryKey, REGIONS } from '../js/world/toolbox/region.js';

test('the new trees are known by name, and Big Sur has redwoods', () => {
  const own = new Set(['birch', 'round', 'birch', 'low', 'palm', 'spire', 'pine', 'column', 'gum', 'acacia', 'mzflame']);
  for (const [n, row] of Object.entries(KINDS)) { assert.equal(kindOf(n)[0], n); assert.ok(FORMS[row[0]] || CROWNS_MORE[row[0]] || own.has(row[0]), `${n}: no form ${row[0]}`); assert.ok(row[1] > row[2] * .9 && row[3].length === 3); }
  assert.equal(kindOf('redwoodS0')[0], 'redwood'); assert.equal(kindOf('fir0')[0], 'hemlock'); assert.equal(kindOf('cardon')[0], 'cardon'); assert.ok(SPECIES.sugarmaple);
});
test('every animal of a new country builds, within a budget', () => {
  for (const c of ['kenya', 'rwanda', 'vietnam', 'iceland', 'brazil', 'britain']) { const g = herdsFor(c); assert.ok(g.length > 1, c); for (const k of g.flatMap((q) => q.k)) assert.ok(ANIMALS[k], `${c}: ${k}`); }
  for (const k of ['giraffe', 'warthog', 'buffalo', 'gazelle', 'ankole', 'waterbuffalo', 'highland', 'icehorse', 'puffin', 'seal']) { const g = animalGeometry(k), n = (g.index?.count || g.attributes.position.count) / 3; assert.ok(n > 100 && n < 1300, `${k}: ${n} triangles`); assert.ok(g.attributes.position.array.every(Number.isFinite), k); }
});
test('the prepared roads: a country each, and none in the app yet', () => {
  const next = JSON.parse(readFileSync(new URL('../tools/sources/new-regions/catalog.json', import.meta.url))), now = new Set(JSON.parse(readFileSync(new URL('../routes/catalog.json', import.meta.url))).map((r) => r.id));
  assert.equal(new Set(next.map((r) => r.id)).size, next.length);
  for (const r of next) { if (now.has(r.id)) continue; const key = countryKey({ region: r.park }); assert.ok(key && REGIONS[key], `${r.id}: no road paint for "${r.park}"`); assert.ok(r.routing.legs[0].waypoints.length > 50 && [1, 2, 3].includes(r.batch)); if (r.lapLoop) assert.deepEqual(r.routing.legs[0].waypoints[0], r.routing.legs[0].waypoints.at(-1)); }
});

test('all three batches have their house sets and landmarks: every piece whole, none too heavy, in game units', () => {
  const sets = JSON.parse(readFileSync(new URL('../models/homes/sets.json', import.meta.url))), ids = new Set(Object.values(sets).flatMap((s) => s.native || []));
  for (const id of ['patios', 'teide', 'masca', 'timanfaya', 'lemmon', 'ninhbinh', 'haivan', 'mapileng', 'hanoi', 'vik', 'dynjandi', 'jokulsarlon', 'hellsgate', 'iten', 'kigali', 'giants', 'rio', 'rastro', 'buttertubs', 'hardknott', 'bealach', 'london']) assert.ok(ids.has(id), `${id}: a house set`);
  for (const [kit, pre] of [['canarias', 'gk_'], ['vietnam', 'vk_'], ['lemmon', 'lm_'], ['patios', 'pk_'], ['island', 'il_'], ['afrika', 'af_'], ['redwoods', 'rw_'], ['brasil', 'bz_'], ['britain', 'gb_'], ['london', 'ld_'], ['emirates', 'ae_'], ['denali', 'dn_']]) {
    const { assets } = JSON.parse(readFileSync(new URL(`../models/nextregions/${kit}.json`, import.meta.url)));
    for (const [n, a] of Object.entries(assets)) { assert.ok(n.startsWith(pre), n); assert.ok(a.triangles > 10 && a.triangles < 8400, `${n}: ${a.triangles}`); if (!n.endsWith('-lod1')) assert.ok(assets[`${n}-lod1`].triangles <= a.triangles, n); }
  }
});

test('waterfalls and steam build, and a route that asks for none gets nothing', async () => {
  const { makeFalls, FALLS } = await import('../js/engine/falls.js'), rnd = () => .5; assert.equal(makeFalls(undefined, undefined, rnd, {}, '').children.length, 0);
  const g = makeFalls(Object.keys(FALLS).map((kind) => ({ kind, x: 0, y: 0, z: 0, turn: 0 })), [{ x: 0, y: 0, z: 0, h: 12 }], rnd, {}, ''); let n = 0; g.traverse((o) => { if (o.isMesh) { n++; for (const v of o.geometry.attributes.position.array) assert.ok(Number.isFinite(v), o.name); } }); assert.equal(n, Object.keys(FALLS).length * 3 + 1);   // (rock, water and spray a fall, and the steam)
  for (const O of Object.values(FALLS)) for (let i = 1; i < O.length; i++) assert.ok(O[i][0] > O[i - 1][0] && O[i][1] < O[i - 1][1]);
});
