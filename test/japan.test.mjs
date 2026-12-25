// [japan, 16 Dec] The Japan row: its plants exist, its kit hangs on real achievements and its tour; Kurushima's deck is up where the
// ships pass; Fuji climbs to the Fifth Station; Tokyo is a lap, raced four times; blossom keeps its light only where a scene asks.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { PACK_META } from '../js/world/toolbox/packs/meta.js';
import { STYLE_PRESETS } from '../js/world/toolbox/structures/buildings/presets.js';
import { KIT_ITEMS } from '../js/kit/catalog.js';
import { TOURS } from '../js/race/tours.js';
import { countryOf } from '../js/app/place-map.js';

const read = (p) => JSON.parse(readFileSync(new URL(`../${p}`, import.meta.url), 'utf8'));
const IDS = ['shimanami', 'kyoto', 'fuji', 'tokyo'];
const PARK = Object.fromEntries(read('routes/parks/index.json').map((p) => [p.id, p]));
const points = (id) => [...readFileSync(new URL(`../routes/parks/${id}.gpx`, import.meta.url), 'utf8').matchAll(/lat="([\d.-]+)" lon="([\d.-]+)"><ele>([\d.-]+)/g)].map((m) => m.slice(1, 4).map(Number));

test('every planted species, building style and placed model exists', () => {
  const known = new Set(Object.values(PACK_META).flatMap((m) => Object.keys(m.variants || {})));
  for (const id of IDS) {
    const s = read(`routes/scenes/${id}.json`), z = s.vegetation.zones, models = new Set(s.kits.flatMap((k) => Object.keys(read(k.file || k).assets)));
    for (const m of [...z.bands.flatMap((b) => [b.mix, b.sunny, b.shady, b.wet]), z.town, z.broadleaf, z.conifer].filter(Boolean)) for (const k of Object.keys(m)) assert.ok(known.has(k), `${id}: ${k}`);
    for (const st of (s.buildingKit?.styles || [])) assert.ok(STYLE_PRESETS[st.preset], `${id}: ${st.preset}`);
    for (const p of s.place) if (p.asset.startsWith('jp_')) assert.ok(models.has(p.asset), `${id}: ${p.asset}`);
    assert.ok(s.vegetation.petalGlow > 0, `${id}: the blossom's light`);
  }
});

test('the kit hangs on achievements and a tour that exist', () => {
  const ach = new Set([...IDS.flatMap((id) => read(`routes/cities/${id}-achievements.json`).achievements.map((a) => a.id)), ...read('routes/general-achievements.json').achievements.map((a) => a.id)]);
  const mine = KIT_ITEMS.flatMap((i) => i.unlock.map((u) => [i.id, u])).filter(([, u]) => u.type === 'achievement' && u.ids.some((a) => IDS.some((id) => a.startsWith(`${id}-`)) || a === 'general-region-jp'));
  assert.ok(mine.length >= 12, String(mine.length));
  for (const [id, u] of mine) for (const a of u.ids) assert.ok(ach.has(a), `${id}: ${a}`);
  assert.deepEqual(TOURS.find((t) => t.id === 'kaze-tour').stages.map((s) => s.item), IDS.map((id) => `builtin-park-${id}`));
  for (const id of IDS) assert.equal(countryOf(PARK[id].park), 'Japan');
});

test('the strait bridges: Kurushima\'s deck 60 m and more over the sea, the ways up to it rideable', () => {
  const e = points('shimanami').map((p) => p[2]), br = read('routes/scenes/shimanami.json').bridges.filter((b) => b.style === 'strait');
  assert.ok(br.length >= 2);
  const k = br.reduce((a, b) => (b.toM - b.fromM > a.toM - a.fromM ? b : a));
  assert.ok(Math.max(...e.slice(k.fromM / 10, k.toM / 10)) > 60);
  for (let i = 10; i < e.length; i++) assert.ok(Math.abs(e[i] - e[i - 10]) < 9, `${i * 10} m: ${e[i] - e[i - 10]} %`);
});

test('Mount Fuji: 27 km up from the town to 2,300 m, with a start half way', () => {
  const e = points('fuji').map((p) => p[2]);
  assert.ok(e[0] < 950 && e.at(-1) > 2290 && e.at(-1) < 2320); assert.ok(e.length > 2600);
  const f = read('routes/scenes/fuji.json'); assert.ok(f.snowLineM > 2400 && f.vista.snow.blanket, 'a white cone');
  assert.equal(f.vegetation.zones.broadleafMaxM, 1620);
});

test('Tokyo: a closed lap, ridden as laps, four in a race and in the tour', () => {
  assert.equal(PARK.tokyo.lapLoop, true); assert.equal(PARK.tokyo.raceLaps, 4);
  assert.equal(TOURS.find((t) => t.id === 'kaze-tour').stages[3].laps, 4);
  const P = points('tokyo'), km = P.length / 100; assert.ok(km > 7.2 && km < 7.8, String(km));
  assert.ok(Math.abs(P[0][2] - P.at(-1)[2]) < 1);
});

// (Paris asks for sight lines since its treatment, 23 Dec 2026: the views from the Butte)
test('the petals\' light and the sight lines are off unless a scene asks', () => {
  const src = readFileSync(new URL('../js/world/toolbox/vegetation/tree-engine.js', import.meta.url), 'utf8');
  assert.match(src, /PETAL_GLOW = \{ value: 0 \}/);
  { const s = read('routes/scenes/madrid.json'); assert.ok(!s.vegetation?.petalGlow); }      // (its sights are kept in view since its own treatment)
  for (const id of ['siena', 'km18']) { const s = read(`routes/scenes/${id}.json`); assert.ok(!s.vegetation?.petalGlow && !s.viewLanes, id); }
});
