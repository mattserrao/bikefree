// [australia, 17 Dec] The Australia row: its plants, styles and models exist, its kit hangs on real achievements and its tour; the Harbour Bridge is ridden
// twice with the harbour under it; Falls Creek offers a start at Bogong; a crowd may keep to one side of a doubled road.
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
const IDS = ['apostles', 'silverton', 'falls', 'sydney'];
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
  const g = PACKS.southern.make({}); for (const k of Object.values(PACK_META.southern.models).flat()) assert.ok(g[k], k);
  const want = new Set(Object.values(read('routes/scenes/sydney.json').suite.trees).filter((k) => ['alpineash', 'redgum', 'snowgum', 'mulga', 'norfolk', 'fig'].includes(k))); assert.equal(want.size, 6);
  const sp = makeUpstateTrees({ southern: true, only: want }).species; for (const k of want) assert.ok(sp[k], k);
  const others = makeUpstateTrees({ desert: true, andes: true, italia: true, japan: true, aotearoa: true, norge: true, kaap: true, only: want }).species; assert.deepEqual(Object.keys(others), [], 'no other kit answers to their names');
});

test('the kit hangs on achievements and a tour that exist', () => {
  const ach = new Set([...IDS.flatMap((id) => read(`routes/cities/${id}-achievements.json`).achievements.map((a) => a.id)), ...read('routes/general-achievements.json').achievements.map((a) => a.id)]);
  const mine = KIT_ITEMS.flatMap((i) => i.unlock.map((u) => [i.id, u])).filter(([, u]) => u.type === 'achievement' && u.ids.some((a) => IDS.some((id) => a.startsWith(`${id}-`)) || a === 'general-region-au'));
  assert.ok(mine.length >= 12, String(mine.length));
  for (const [id, u] of mine) for (const a of u.ids) assert.ok(ach.has(a), `${id}: ${a}`);
  assert.deepEqual(TOURS.find((t) => t.id === 'tour-southern-cross').stages.map((s) => s.item), IDS.map((id) => `builtin-park-${id}`));
  for (const id of IDS) assert.equal(countryOf(PARK[id].park), 'Australia');
});

test('Sydney: the bridge is crossed both ways, 50 m over the harbour, and the two roads that share Macquarie Street keep their crowds outside', () => {
  const s = read('routes/scenes/sydney.json'), e = points('sydney').map((p) => p[2]), [a, b] = s.bridges.filter((q) => q.name === 'Sydney Harbour Bridge');
  for (const q of [a, b]) for (let m = q.fromM + 100; m < q.toM; m += 100) assert.ok(e[Math.round(m / 10)] > 50, `${m}: ${e[Math.round(m / 10)]}`);
  assert.ok(s.place.some((p) => p.asset === 'au_opera') && s.place.some((p) => p.asset === 'au_bridge')); assert.equal(PARK.sydney.oneWay, true);
  for (const c of s.raceDay.crowd.filter((q) => q.fromM < 400 || q.name === 'Finish')) assert.equal(c.sides, 'right', c.name);
});

test('Falls Creek climbs to 1,530 m and offers a start at Bogong; Silverton ends at the Mundi Mundi lookout', () => {
  const e = points('falls').map((p) => p[2]); assert.ok(e.at(-1) > 1520 && e[0] < 360); assert.ok(PARK.falls.stops.some((q) => q.name === 'Bogong' && q.atM > 14000 && q.atM < 15200));
  assert.ok(PARK.silverton.stops.some((q) => q.name === 'Silverton')); assert.ok(read('routes/scenes/apostles.json').swellBursts.length >= 36 && read('routes/scenes/apostles.json').stackFall.length === 1);
});
