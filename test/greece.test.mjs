// [greece, 16 Dec] The Greece row: its plants, styles and models exist, its kit hangs on real achievements and its tour; Santorini climbs the
// caldera from the quay; Meteora is a lap, raced twice; Athens is a whole marathon and ends on the stadium's level floor.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { PACK_META } from '../js/world/toolbox/packs/meta.js';
import { STYLE_PRESETS } from '../js/world/toolbox/structures/buildings/presets.js';
import { KIT_ITEMS } from '../js/kit/catalog.js';
import { TOURS } from '../js/race/tours.js';
import { countryOf } from '../js/app/place-map.js';

const read = (p) => JSON.parse(readFileSync(new URL(`../${p}`, import.meta.url), 'utf8'));
const IDS = ['santorini', 'meteora', 'olympus', 'athens'];
const PARK = Object.fromEntries(read('routes/parks/index.json').map((p) => [p.id, p]));
const points = (id) => [...readFileSync(new URL(`../routes/parks/${id}.gpx`, import.meta.url), 'utf8').matchAll(/lat="([\d.-]+)" lon="([\d.-]+)"><ele>([\d.-]+)/g)].map((m) => m.slice(1, 4).map(Number));

test('every planted species, building style and placed model exists', () => {
  const known = new Set(Object.values(PACK_META).flatMap((m) => Object.keys(m.variants || {})));
  for (const id of IDS) {
    const s = read(`routes/scenes/${id}.json`), z = s.vegetation.zones, models = new Set(s.kits.flatMap((k) => Object.keys(read(k.file || k).assets)));
    for (const m of [...z.bands.flatMap((b) => [b.mix, b.sunny, b.shady, b.wet]), z.town, z.broadleaf, z.conifer].filter(Boolean)) for (const k of Object.keys(m)) assert.ok(known.has(k), `${id}: ${k}`);
    assert.ok(s.buildingKit || s.cityBlocks || s.roadKit, `${id}: no buildings`); for (const st of s.buildingKit?.styles || []) assert.ok(STYLE_PRESETS[st.preset], `${id}: ${st.preset}`);
    for (const p of s.place) if (p.asset.startsWith('gr_')) assert.ok(models.has(p.asset), `${id}: ${p.asset}`);
  }
});

test('the kit hangs on achievements and a tour that exist', () => {
  const ach = new Set([...IDS.flatMap((id) => read(`routes/cities/${id}-achievements.json`).achievements.map((a) => a.id)), ...read('routes/general-achievements.json').achievements.map((a) => a.id)]);
  const mine = KIT_ITEMS.flatMap((i) => i.unlock.map((u) => [i.id, u])).filter(([, u]) => u.type === 'achievement' && u.ids.some((a) => IDS.some((id) => a.startsWith(`${id}-`)) || a === 'general-region-gr'));
  assert.ok(mine.length >= 12, String(mine.length));
  for (const [id, u] of mine) for (const a of u.ids) assert.ok(ach.has(a), `${id}: ${a}`);
  assert.deepEqual(TOURS.find((t) => t.id === 'tour-of-the-gods').stages.map((s) => s.item), IDS.map((id) => `builtin-park-${id}`));
  for (const id of IDS) assert.equal(countryOf(PARK[id].park), 'Greece');
});

test('Santorini: from the quay up the caldera wall', () => {
  const e = points('santorini').map((p) => p[2]);
  assert.ok(e[0] < 4 && Math.max(...e.slice(380, 450)) > 280);
  for (let i = 10; i < e.length; i++) assert.ok(Math.abs(e[i] - e[i - 10]) < 12.5, `${i * 10} m`);
});

test('Meteora: a closed lap, two in a race and in the tour, a monastery on each of its six rocks', () => {
  assert.equal(PARK.meteora.lapLoop, true); assert.equal(PARK.meteora.raceLaps, 2);
  assert.equal(TOURS.find((t) => t.id === 'tour-of-the-gods').stages[1].laps, 2);
  const P = points('meteora'); assert.ok(Math.abs(P[0][2] - P.at(-1)[2]) < 1.5);
  const a = read('routes/scenes/meteora.json').place.map((p) => p.asset);
  assert.equal(a.filter((x) => /^mt_moni/.test(x)).length, 7);      // (the six, and one over the square: tools/meteora/towers.py)
  assert.ok(a.filter((x) => /^gr_vrachos[a-f]$/.test(x)).length >= 60);
});

test('Mount Olympus: up past 1,100 m, down to the monastery, up again to Prionia', () => {
  const e = points('olympus').map((p) => p[2]);
  assert.ok(Math.max(...e) > 1110 && e.at(-1) > 1050 && Math.min(...e.slice(1380, 1700)) < 1015);
});

test('Athens: the marathon, 42 km, its finish inside the stadium', () => {
  const P = points('athens'), km = (P.length - 1) / 100; assert.ok(km > 41.9 && km < 42.4, String(km));
  const s = read('routes/scenes/athens.json'), st = { lat: 37.96922, lon: 23.74035 }, end = P.at(-1), d = Math.hypot((end[0] - st.lat) * 110950, (end[1] - st.lon) * 87800);
  assert.ok(s.street.items.some((q) => q.asset === 'stadio')); assert.ok(d > 120 && d < 196, `the line ${d} m inside the mouth`);
  assert.ok(Math.abs(s.terrainBuild.levels[0][5] - end[2]) < 1.5, 'a level floor');
});
