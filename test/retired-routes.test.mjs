// [retired routes, 26 Dec 2026] Eight routes are off the menu (routes/catalog.json "retired"); their files stay, riders keep what they earned, and nothing in the game asks for them any more.
import test from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { TOURS, TOUR_BY_ID, RETIRED, stagesNow } from '../js/race/tours.js';
import { KIT_ITEMS, kitFacts, unlockedKit } from '../js/kit/catalog.js';
import { generalStatus } from '../js/general-achievements.js';

const text = (p) => readFileSync(new URL(`../${p}`, import.meta.url), 'utf8'), read = (p) => JSON.parse(text(p));
const GONE = ['windypoint', 'franschhoek', 'queenstown', 'buttertubs', 'ushuaia', 'jaizkibel', 'cipressapoggio', 'kanab'], parks = read('routes/parks/index.json'), G = read('routes/general-achievements.json');
const live = new Set(parks.filter((r) => !r.retired).map((r) => r.id)), item = (id) => `builtin-park-${id}`;

test('off the menu, files kept: one flag in the catalog brings a route back', () => {
  const effort = read('routes/effort.json').routes, sw = text('sw-assets.js');
  for (const id of GONE) {
    assert.ok(parks.find((r) => r.id === id).retired && !live.has(id), id); assert.ok(!(id in effort), id); assert.ok(!sw.includes(`routes/scenes/${id}`) && !sw.includes(`routes/places/${id}.webp`), `${id}: nothing of it is fetched ahead`);
    for (const f of [`routes/parks/${id}.gpx`, `routes/scenes/${id}.json`, `routes/places/${id}.webp`, `routes/cities/${id}-segments.json`]) assert.ok(existsSync(new URL(`../${f}`, import.meta.url)), f);
  }
});
test('no tour rides one; the neighbours that stand in are on the menu', () => {
  assert.deepEqual(Object.keys(RETIRED).sort(), GONE.map(item).sort()); for (const to of Object.values(RETIRED)) assert.ok(live.has(to.slice(13)), to);
  for (const t of TOURS) for (const s of t.stages) if (s.item.startsWith('builtin-park-')) assert.ok(live.has(s.item.slice(13)), `${t.id}: ${s.item}`);
  for (const id of ['tour-long-white-cloud', 'tour-cape', 'tour-fin-del-mundo', 'vuelta-cuatro-vientos']) assert.equal(TOUR_BY_ID[id].stages.length, 3, id);
  assert.deepEqual(TOUR_BY_ID['corsa-quattro-terre'].stages.map((s) => s.item), ['amalfi', 'siena', 'ghisallo', 'trecime'].map(item)); assert.deepEqual(TOUR_BY_ID['canyon-country'].stages.map((s) => s.item), ['buttevalley', 'lemmon'].map(item));
  assert.deepEqual(TOUR_BY_ID['tour-isles'].stages.map((s) => s.item), ['snaefell', 'hardknott', 'bealach', 'london'].map(item));
});
const old = (id, items, stage) => ({ active: { id, stage, stages: items.map((x) => ({ item: item(x), name: x })) } }), ids = (d) => d.active.stages.map((s) => s.item.slice(13));
test('a tour under way: a coming stage goes, a ridden one stays, and a last one left gets a neighbour so the tour can be finished', () => {
  const nz = ['aoraki', 'crownrange', 'milford', 'queenstown'], za = ['capepoint', 'franschhoek', 'swartberg', 'chapmans'], gb = ['buttertubs', 'hardknott', 'bealach', 'london'];
  assert.deepEqual(ids(stagesNow(old('tour-long-white-cloud', nz, 1))), nz.slice(0, 3)); assert.deepEqual(ids(stagesNow(old('tour-long-white-cloud', nz, 3))), ['aoraki', 'crownrange', 'milford', 'crownrange']);
  assert.deepEqual(ids(stagesNow(old('tour-cape', za, 1))), ['capepoint', 'swartberg', 'chapmans']); assert.deepEqual(ids(stagesNow(old('tour-cape', za, 2))), za);
  const isles = stagesNow(old('tour-isles', gb, 0)); assert.deepEqual(ids(isles), ['snaefell', 'hardknott', 'bealach', 'london']); assert.equal(isles.active.stages[0].name, 'Snaefell Mountain'); assert.deepEqual(ids(stagesNow(old('tour-isles', gb, 1))), gb);
  const cc = ['kanab', 'kanab', 'buttevalley', 'lemmon'], it = ['cipressapoggio', 'siena', 'ghisallo', 'trecime'];
  assert.deepEqual(ids(stagesNow(old('canyon-country', cc, 0))), ['buttevalley', 'lemmon']); assert.deepEqual(ids(stagesNow(old('canyon-country', cc, 1))), ['kanab', 'buttevalley', 'lemmon']);
  assert.deepEqual(ids(stagesNow(old('corsa-quattro-terre', it, 0))), ['amalfi', ...it.slice(1)]); assert.deepEqual(ids(stagesNow(old('corsa-quattro-terre', it, 2))), it);
  const twice = stagesNow(old('tour-cape', za, 1)); assert.deepEqual(ids(stagesNow(twice)), ['capepoint', 'swartberg', 'chapmans'], 'the same again changes nothing');
});
test('a tour of your own keeps its number of stages, the neighbour ridden whole', () => {
  const d = stagesNow({ mine: [{ stages: [{ item: item('ushuaia'), startM: 100, lengthM: 900, laps: 1 }, { item: item('paris'), startM: 50 }] }] }); assert.deepEqual(d.mine[0].stages, [{ item: item('chalten'), laps: 1 }, { item: item('paris'), startM: 50 }]);
});
test('every kit item can still be earned on the menu, and an old finish still holds it', () => {
  const all = new Set([...live].flatMap((id) => { const f = `routes/cities/${id}-achievements.json`; return existsSync(new URL(`../${f}`, import.meta.url)) ? read(f).achievements.map((a) => a.id) : []; })), mine = (a) => GONE.some((g) => a.startsWith(`${g}-`)); let n = 0;
  for (const it of KIT_ITEMS) for (const u of it.unlock) if (u.type === 'achievement' && u.ids.some(mine)) { n++; assert.ok(u.ids.some((a) => all.has(a)), `${it.id}: nothing left to earn it by`);
    for (const a of u.ids) assert.ok(unlockedKit(kitFacts({ achievements: [{ achievementId: a, unlockedAt: 1 }] })).has(it.id), `${it.id}: ${a}`); }
  assert.equal(n, 19);
});
test('what they gave is shown to who earned it, and offered to nobody', () => {
  const maps = read('routes/cities/segment-maps.json').maps;
  for (const id of GONE) { const d = read(`routes/cities/${id}-achievements.json`); assert.equal(d.achievements.length, 0); assert.ok(d.retired.length >= 7 && d.retired.some((a) => a.id === `${id}-stage`) && d.retired.every((a) => a.id && a.name && a.description && !a.criteria), id); const m = maps.find((x) => x.id === id); assert.ok(m.retired && m.achievements === 0, id); }
  assert.ok(maps.every((m) => !m.retired || GONE.includes(m.id)));
});
test('a region is complete without them; old rides still count for their country; no goal leads to one', () => {
  for (const id of GONE) { assert.ok(!Object.values(G.regions).flat().includes(id), id); assert.ok(G.countries[id], id); }
  const done = (places, a) => generalStatus(G, { rides: places.map((place, i) => ({ place, startedAt: i, distanceM: 1, ascentM: 0 })), races: [], tours: [], kit: 0 }).find((x) => x.a.id === a).done;
  assert.ok(done(['aoraki', 'crownrange', 'milford'], 'general-region-nz')); assert.ok(done(['hardknott', 'bealach', 'london'], 'general-region-gb')); assert.ok(done(['siena', 'ghisallo', 'trecime'], 'general-region-it')); assert.ok(done(['sacalobra', 'angliru', 'madrid'], 'general-region-es')); assert.ok(done(['paris', 'buttertubs'], 'general-countries-2'));
  const firsts = Object.values(G.countries).filter((c, i, l) => l.indexOf(c) === i);
  for (const c of firsts) { const first = Object.keys(G.countries).find((p) => G.countries[p] === c); assert.ok(!GONE.includes(first), `${c}: a goal would open ${first}`); }
});
