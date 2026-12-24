// [colombia 2, 17 Dec] Colombia's second set (the Vuelta de los Cóndores): its plants, styles and models exist, its kit hangs on real achievements and its tour;
// Letras climbs into the cloud and out of it; Cartagena's walls stand clear of the road and its road is above the sea; Chicamocha and Letras offer later starts;
// the ground-floor window rule (tidyWindows) is these styles' own.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { PACK_META } from '../js/world/toolbox/packs/meta.js';
import { PACKS } from '../js/world/toolbox/packs/index.js';
import { makeUpstateTrees } from '../js/world/toolbox/vegetation/upstate-trees.js';
import { STYLE_PRESETS } from '../js/world/toolbox/structures/buildings/presets.js';
import { KIT_ITEMS } from '../js/kit/catalog.js';
import { TOURS } from '../js/race/tours.js';
import { countryOf } from '../js/app/place-map.js';

const read = (p) => JSON.parse(readFileSync(new URL(`../${p}`, import.meta.url), 'utf8'));
const IDS = ['cocora', 'chicamocha', 'letras', 'cartagena'], OWN = ['palmacera', 'frailejon', 'cardon', 'trupillo', 'cocotero', 'almendro'];
const PARK = Object.fromEntries(read('routes/parks/index.json').map((p) => [p.id, p]));
const points = (id) => [...readFileSync(new URL(`../routes/parks/${id}.gpx`, import.meta.url), 'utf8').matchAll(/lat="([\d.-]+)" lon="([\d.-]+)"><ele>([\d.-]+)/g)].map((m) => m.slice(1, 4).map(Number));

test('every planted species, building style and placed model exists', () => {
  const known = new Set(Object.values(PACK_META).flatMap((m) => Object.keys(m.variants || {})));
  for (const id of IDS) {
    const s = read(`routes/scenes/${id}.json`), z = s.vegetation.zones, models = new Set(s.kits.flatMap((k) => Object.keys(read(k.file || k).assets)));
    for (const m of [...z.bands.flatMap((b) => [b.mix, b.sunny, b.shady, b.wet]), z.town, z.broadleaf, z.conifer].filter(Boolean)) for (const k of Object.keys(m)) assert.ok(known.has(k), `${id}: ${k}`);
    for (const st of s.buildingKit?.styles || []) assert.ok(STYLE_PRESETS[st.preset], `${id}: ${st.preset}`);
    for (const p of s.place) assert.ok(models.has(p.asset), `${id}: ${p.asset}`);
    for (const r of s.treeRows || []) for (const k of r.species) assert.ok(s.suite.trees[k], `${id}: ${k}`);
  }
});

test('the pack builds every model it lists, and its trees are its own', () => {
  const g = PACKS.cordillera.make({}); for (const k of Object.values(PACK_META.cordillera.models).flat()) assert.ok(g[k], k);
  const sp = makeUpstateTrees({ cordillera: true, only: new Set(OWN) }).species; for (const k of OWN) assert.ok(sp[k], k);
  const others = makeUpstateTrees({ desert: true, andes: true, italia: true, japan: true, aotearoa: true, norge: true, kaap: true, southern: true, maghreb: true, only: new Set(OWN) }).species; assert.deepEqual(Object.keys(others), [], 'no other kit answers to their names');
});

test('the kit hangs on achievements and a tour that exist', () => {
  const ach = new Set([...IDS.flatMap((id) => read(`routes/cities/${id}-achievements.json`).achievements.map((a) => a.id)), ...read('routes/general-achievements.json').achievements.map((a) => a.id)]);
  const mine = KIT_ITEMS.flatMap((i) => i.unlock.map((u) => [i.id, u])).filter(([, u]) => u.type === 'achievement' && u.ids.some((a) => IDS.some((id) => a.startsWith(`${id}-`)) || a === 'general-region-condores'));
  assert.ok(mine.length >= 11, String(mine.length));
  for (const [id, u] of mine) for (const a of u.ids) assert.ok(ach.has(a), `${id}: ${a}`);
  assert.deepEqual(TOURS.find((t) => t.id === 'vuelta-condores').stages.map((s) => s.item), IDS.map((id) => `builtin-park-${id}`));
  assert.equal(TOURS.find((t) => t.id === 'vuelta-al-valle').name, 'Cali Classic');
  for (const id of IDS) assert.equal(countryOf(PARK[id].park), 'Colombia');
});

test('Letras: in the cloud in the middle, the sun again at the pass; the later starts', () => {
  const m = read('routes/scenes/letras.json').weather.mist, end = PARK.letras.km * 1000; assert.ok(m.fromM > 15000 && m.toM < end - 5000 && m.fadeM > 1000);
  assert.ok(points('letras').at(-1)[2] > 3650); assert.ok(PARK.letras.stops.some((q) => q.name === 'Delgaditas' && q.atM > 19000)); assert.ok(PARK.chicamocha.stops.some((q) => q.name === 'Halfway up the canyon' && q.atM > 6000 && q.atM < 7200));
});

test('Cartagena: the walls clear of the road, the road above the sea', () => {
  const s = read('routes/scenes/cartagena.json'), L = points('cartagena'), k = 111320 * Math.cos(10.42 * Math.PI / 180), W = s.place.filter((p) => p.asset === 'co_muralla'); assert.ok(W.length > 150, String(W.length));
  for (const w of W) assert.ok(L.every(([a, b]) => Math.hypot((a - w.lat) * 110950, (b - w.lon) * k) > 9), `${w.lat}, ${w.lon}`);
  assert.ok(L.every((p) => p[2] >= 2.5));
});

test('the tidy windows are asked for by these styles only', () => {
  assert.deepEqual(Object.keys(STYLE_PRESETS).filter((k) => STYLE_PRESETS[k].tidyWindows).sort(), ['bocagrande', 'cafetero', 'heroica', 'manga', 'salento', 'santander']);
});

test('every finish line stands on the ridden road, some 30 to 80 m before its end', () => {
  for (const id of IDS) { const end = PARK[id].stats.turnS, m = read(`routes/scenes/${id}.json`).raceDay.finishM; assert.ok(end - m > 30 && end - m < 80, `${id}: ${m} of ${end}`); }
});
