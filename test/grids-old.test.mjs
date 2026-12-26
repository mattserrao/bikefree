// The free-ride maps CNY, SKAN and Out West are gone (24 Dec 2026); Erie Canal, Skaneateles Lake, Kanab Canyon and Butte Valley took their place, and riders keep what they had. [grid replacements]
import test from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { TOURS, itemNow, stagesNow } from '../js/race/tours.js';
import { KIT_BY_ID } from '../js/kit/catalog.js';

const read = (p) => JSON.parse(readFileSync(new URL(`../${p}`, import.meta.url), 'utf8'));

test('their files are gone; Côte des Brumes stays', () => {
  assert.deepEqual(read('routes/cities/graph-cities.json').map((c) => c.id), ['longvalley']);
  assert.deepEqual(readdirSync(new URL('../routes/cities/', import.meta.url)).filter((f) => /^(cny|skan|outwest)[-.]/.test(f)), []);
});
test('an earned achievement is still shown, under the route that took the map’s place', () => {
  const has = (map, id) => assert.ok(read(`routes/cities/${map}-achievements.json`).retired.some((a) => a.id === id && a.name && a.description), id);
  has('eriecanal', 'cny-aqueduct'); has('eriecanal', 'cny-towpath'); has('skaneateles', 'skan-two-lakes-ride'); has('skaneateles', 'skan-churches'); for (const i of ['all-sights', 'hoodoo-rim', 'total-500']) has('buttevalley', `outwest-${i}`);
});
test('a tour under way goes on over the routes that took over; other stages are left alone', () => {
  assert.equal(itemNow('builtin-graph-cny'), 'builtin-park-eriecanal'); assert.equal(itemNow('builtin-graph-skan-bishop-hill'), 'builtin-park-skaneateles'); assert.equal(itemNow('builtin-graph-outwest'), 'builtin-park-buttevalley'); assert.equal(itemNow('builtin-graph-ow-tunnel-hoodoos'), 'builtin-park-buttevalley'); assert.equal(itemNow('builtin-graph-ow-butte-valley'), 'builtin-park-buttevalley'); assert.equal(itemNow('builtin-graph-lv-pic'), 'builtin-graph-lv-pic');
  const d = stagesNow({ active: { stages: [{ item: 'builtin-graph-cny-canal-tt', name: 'Canal Time Trial', startM: 200, lengthM: 900, laps: 1 }, { item: 'builtin-park-paris', startM: 50 }] }, mine: [{ stages: [{ item: 'builtin-graph-skan-lake-loop', km: 60 }] }] });
  assert.deepEqual(d.active.stages, [{ item: 'builtin-park-eriecanal', laps: 1 }, { item: 'builtin-park-paris', startM: 50 }]); assert.deepEqual(d.mine[0].stages, [{ item: 'builtin-park-skaneateles' }]); assert.deepEqual(stagesNow({}), {});
  for (const t of TOURS) for (const s of t.stages) assert.equal(itemNow(s.item), s.item, `${t.id}: ${s.item}`);
});
test('old rides and an old scenery choice point at the new routes', () => {
  const ui = readFileSync(new URL('../js/app/general-ui.js', import.meta.url), 'utf8'), st = readFileSync(new URL('../js/settings.js', import.meta.url), 'utf8');
  assert.match(ui, /'CNY'\) return 'eriecanal'/); assert.match(ui, /'SKAN'\) return 'skaneateles'/); assert.match(st, /builtin-graph-cny/); assert.match(st, /builtin-graph-skan/); assert.match(ui, /'Out West'\) return 'buttevalley'/); assert.match(st, /builtin-graph-\(outwest\|ow\)/);
});
test('the Kanab Canyon jersey stays with who won it, and can still be won', () => {
  const j = KIT_BY_ID['jersey-canyon']; assert.deepEqual(j.unlock[0].ids, ['buttevalley-monuments', 'kanab-redrock', 'outwest-all-sights']);
  assert.ok(read('routes/cities/buttevalley-achievements.json').achievements.some((a) => a.id === 'buttevalley-monuments'));
});
test('the two routes can still be rebuilt: the old map’s ground, houses and rocks are kept for their scripts', () => {
  for (const f of ['outwest-ground.grid.bin.gz', 'outwest-far.json', 'outwest-city.json', 'outwest-city', 'outwest.json', 'outwest-heroes.json']) assert.ok(existsSync(new URL(`../tools/sources/outwest/${f}`, import.meta.url)), f);
});
