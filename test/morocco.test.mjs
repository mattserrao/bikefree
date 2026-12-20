// [morocco, 17 Dec] The Morocco row: its plants, styles and models exist, its kit hangs on real achievements and its tour; Marrakech is a lap ridden twice
// inside its mapped walls; the dunes stand east of the road; Merzouga and the Tichka offer later starts.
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
const IDS = ['merzouga', 'dades', 'tichka', 'marrakech'];
const PARK = Object.fromEntries(read('routes/parks/index.json').map((p) => [p.id, p]));
const points = (id) => [...readFileSync(new URL(`../routes/parks/${id}.gpx`, import.meta.url), 'utf8').matchAll(/lat="([\d.-]+)" lon="([\d.-]+)"><ele>([\d.-]+)/g)].map((m) => m.slice(1, 4).map(Number));

test('every planted species, building style and placed model exists', () => {
  const known = new Set(Object.values(PACK_META).flatMap((m) => Object.keys(m.variants || {})));
  for (const id of IDS) {
    const s = read(`routes/scenes/${id}.json`), z = s.vegetation.zones, models = new Set(s.kits.flatMap((k) => Object.keys(read(k.file || k).assets)));
    for (const m of [...z.bands.flatMap((b) => [b.mix, b.sunny, b.shady, b.wet]), z.town, z.broadleaf, z.conifer].filter(Boolean)) for (const k of Object.keys(m)) assert.ok(known.has(k), `${id}: ${k}`);
    for (const st of (s.buildingKit?.styles || [])) assert.ok(STYLE_PRESETS[st.preset], `${id}: ${st.preset}`);
    for (const p of s.place) assert.ok(models.has(p.asset), `${id}: ${p.asset}`);
  }
});

test('the pack builds every model it lists, and its trees are its own', () => {
  const g = PACKS.maghreb.make({}); for (const k of Object.values(PACK_META.maghreb.models).flat()) assert.ok(g[k], k);
  const want = new Set(Object.values(read('routes/scenes/marrakech.json').suite.trees).filter((k) => ['dattier', 'oranger', 'amandier', 'noyer', 'tamaris', 'genevrier'].includes(k))); assert.equal(want.size, 6);
  const sp = makeUpstateTrees({ maghreb: true, only: want }).species; for (const k of want) assert.ok(sp[k], k);
  const others = makeUpstateTrees({ desert: true, andes: true, italia: true, japan: true, aotearoa: true, norge: true, kaap: true, southern: true, only: want }).species; assert.deepEqual(Object.keys(others), [], 'no other kit answers to their names');
});

test('the kit hangs on achievements and a tour that exist', () => {
  const ach = new Set([...IDS.flatMap((id) => read(`routes/cities/${id}-achievements.json`).achievements.map((a) => a.id)), ...read('routes/general-achievements.json').achievements.map((a) => a.id)]);
  const mine = KIT_ITEMS.flatMap((i) => i.unlock.map((u) => [i.id, u])).filter(([, u]) => u.type === 'achievement' && u.ids.some((a) => IDS.some((id) => a.startsWith(`${id}-`)) || a === 'general-region-ma'));
  assert.ok(mine.length >= 12, String(mine.length));
  for (const [id, u] of mine) for (const a of u.ids) assert.ok(ach.has(a), `${id}: ${a}`);
  assert.deepEqual(TOURS.find((t) => t.id === 'tour-atlas').stages.map((s) => s.item), IDS.map((id) => `builtin-park-${id}`));
  for (const id of IDS) assert.equal(countryOf(PARK[id].park), 'Morocco');
});

test('Marrakech: a closed lap raced twice, the walls clear of the road', () => {
  assert.equal(PARK.marrakech.lapLoop, true); assert.equal(PARK.marrakech.raceLaps, 2); const s = read('routes/scenes/marrakech.json'), L = points('marrakech'), k = 111320 * Math.cos(31.62 * Math.PI / 180);
  const W = s.place.filter((p) => p.asset === 'ma_rampart'); assert.ok(W.length > 400, String(W.length));
  for (const w of W) assert.ok(L.every(([a, b]) => Math.hypot((a - w.lat) * 110950, (b - w.lon) * k) > 9), `${w.lat}, ${w.lon}`);
});

test('the dunes stand east of the road, the Tichka tops out at 2,200 m, and both offer a later start', () => {
  // ([route polish, 18 Dec] the great dunes are ma_dunestar, ma_duneridge now and come to the road's side; the small crescents, ma_dunebarkhan, stand on both sides)
  const s = read('routes/scenes/merzouga.json'), d = s.place.filter((p) => /^ma_dune(star|ridge)/.test(p.asset)), L = points('merzouga'), k = 95300; assert.ok(d.length > 80);
  for (const p of d) { const r = L.map(([a, b]) => [Math.hypot((a - p.lat) * 110950, (b - p.lon) * k), b]).sort((x, y) => x[0] - y[0])[0]; assert.ok(r[0] > 100 && p.lon > r[1], `${p.lat}, ${p.lon}: ${r}`); }
  assert.ok(points('tichka').at(-1)[2] > 2190); assert.ok(PARK.tichka.stops.some((q) => q.name === 'Imouzzer')); assert.ok(PARK.merzouga.stops.some((q) => q.name === 'The edge of the desert' && q.atM > 21000 && q.atM < 22000));
});
