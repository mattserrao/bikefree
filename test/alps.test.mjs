// [alps, 17 Dec] The Switzerland and Austria row: its plants, styles and models exist, its kit hangs on real achievements and its tour; the Tremola's
// setts and bends; the Grossglockner's height, second start and snow walls; Lavaux beside the lake.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { PACK_META } from '../js/world/toolbox/packs/meta.js';
import { STYLE_PRESETS } from '../js/world/toolbox/structures/buildings/presets.js';
import { KINDS } from '../js/world/toolbox/city/city-blocks.js';
import { KIT_ITEMS } from '../js/kit/catalog.js';
import { TOURS } from '../js/race/tours.js';
import { countryOf } from '../js/app/place-map.js';

const read = (p) => JSON.parse(readFileSync(new URL(`../${p}`, import.meta.url), 'utf8'));
const IDS = ['tremola', 'furka', 'glockner', 'lavaux'];
const PARK = Object.fromEntries(read('routes/parks/index.json').map((p) => [p.id, p]));
const points = (id) => [...readFileSync(new URL(`../routes/parks/${id}.gpx`, import.meta.url), 'utf8').matchAll(/lat="([\d.-]+)" lon="([\d.-]+)"><ele>([\d.-]+)/g)].map((m) => m.slice(1, 4).map(Number));

test('every planted species, building style and placed model exists', () => {
  const known = new Set(Object.values(PACK_META).flatMap((m) => Object.keys(m.variants || {})));
  for (const id of IDS) {
    const s = read(`routes/scenes/${id}.json`), z = s.vegetation.zones, models = new Set(s.kits.flatMap((k) => Object.keys(read(k.file || k).assets)));
    for (const m of [...z.bands.flatMap((b) => [b.mix, b.sunny, b.shady, b.wet]), z.town, z.broadleaf, z.conifer].filter(Boolean)) for (const k of Object.keys(m)) assert.ok(known.has(k), `${id}: ${k}`);
    for (const st of s.buildingKit?.styles || []) assert.ok(STYLE_PRESETS[st.preset], `${id}: ${st.preset}`);
    for (const z of s.cityBlocks?.zones || []) assert.ok(KINDS[z.kind], `${id}: ${z.kind}`); assert.ok(s.buildingKit || s.cityBlocks, `${id}: its houses`);
    for (const p of s.place) assert.ok(models.has(p.asset), `${id}: ${p.asset}`);
  }
});

test('the kit hangs on achievements and a tour that exist', () => {
  const ach = new Set([...IDS.flatMap((id) => read(`routes/cities/${id}-achievements.json`).achievements.map((a) => a.id)), ...read('routes/general-achievements.json').achievements.map((a) => a.id)]);
  const mine = KIT_ITEMS.flatMap((i) => i.unlock.map((u) => [i.id, u])).filter(([, u]) => u.type === 'achievement' && u.ids.some((a) => IDS.some((id) => a.startsWith(`${id}-`)) || a === 'general-region-al'));
  assert.ok(mine.length >= 12, String(mine.length));
  for (const [id, u] of mine) for (const a of u.ids) assert.ok(ach.has(a), `${id}: ${a}`);
  assert.deepEqual(TOURS.find((t) => t.id === 'tour-high-passes').stages.map((s) => s.item), IDS.map((id) => `builtin-park-${id}`));
  for (const id of IDS) assert.equal(countryOf(PARK[id].park), id === 'glockner' ? 'Austria' : 'Switzerland');
});

test('Tremola: granite setts from the Val Tremola to the pass, bends that turn back on themselves', () => {
  const s = read('routes/scenes/tremola.json'), z = s.road.zones.filter((q) => q.surface === 'cobble' && q.fromM > 5000), P = points('tremola'); assert.equal(z.length, 1); assert.ok(z[0].toM - z[0].fromM > 5000);
  const brg = (i, j) => Math.atan2((P[j][1] - P[i][1]) * Math.cos(P[i][0] * Math.PI / 180), P[j][0] - P[i][0]) * 180 / Math.PI; let n = 0, last = -99;
  for (let i = 710; i < P.length - 12; i++) { const d = Math.abs(((brg(i - 7, i - 3) - brg(i + 3, i + 7) + 540) % 360) - 180); if (d > 105 && i - last > 8) { n++; last = i; } } assert.ok(n >= 16, `${n} hairpins`); assert.ok(P.at(-1)[2] > 2075);
});

test('the Furka tops out above 2,420 m; the Grossglockner climbs 1,700 m, with a start at Ferleiten and snow walls up high', () => {
  assert.ok(points('furka').at(-1)[2] > 2420); const P = points('glockner'), e = P.map((p) => p[2]); assert.ok(e.at(-1) - e[0] > 1690);
  assert.ok(read('routes/catalog.json').find((r) => r.id === 'glockner').routing.pois.Ferleiten);
  const g = read('routes/scenes/glockner.json'), w = g.mountainRoad.snowWalls, high = Math.max(...w.left, ...w.right) / 10; assert.ok(high > 6 && high < 8, `${high}`);      // [glockner treatment] one wall that grows, not pieces: none of it below 1,900 m, over a rider's head for a kilometre and a half and more
  for (let i = 0; i < w.left.length; i++) if (w.left[i] || w.right[i]) assert.ok(e[Math.round((w.fromM + i * w.stepM) / 10)] > 1900); assert.ok(w.left.filter((h, i) => Math.max(h, w.right[i]) > 25).length * w.stepM > 1500);
  assert.equal(g.place.filter((p) => /^gk_kehre\d\d$/.test(p.asset)).length, 14);
});

test('Lavaux stays above the lake and ends beside it', () => { const e = points('lavaux').map((p) => p[2]); assert.ok(Math.min(...e) > 372); assert.ok(e.at(-1) < 377); });
