// [south africa, 17 Dec] The South Africa row: its plants, styles and models exist, its kit hangs on real achievements and its tour; the Swartberg Pass is
// gravel from the end of the tar to 1,560 m; the Chapman's Peak road rides under its half-tunnel and offers a start at Hout Bay.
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
const IDS = ['capepoint', 'franschhoek', 'swartberg', 'chapmans'];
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
  const g = PACKS.kaap.make({}); for (const k of Object.values(PACK_META.kaap.models).flat()) assert.ok(g[k], k);
  const want = new Set(Object.values(read('routes/scenes/capepoint.json').suite.trees).filter((k) => ['bloekom', 'soetdoring', 'silwerboom', 'melkhout'].includes(k))); assert.equal(want.size, 4);
  const sp = makeUpstateTrees({ kaap: true, only: want }).species; for (const k of want) assert.ok(sp[k], k);
  const others = makeUpstateTrees({ desert: true, andes: true, italia: true, japan: true, aotearoa: true, norge: true, only: want }).species; assert.deepEqual(Object.keys(others), [], 'no other kit answers to their names');
});

test('the kit hangs on achievements and a tour that exist', () => {
  const ach = new Set([...IDS.flatMap((id) => [...read(`routes/cities/${id}-achievements.json`).achievements, ...(read(`routes/cities/${id}-achievements.json`).retired || [])].map((a) => a.id)), ...read('routes/general-achievements.json').achievements.map((a) => a.id)]);
  const mine = KIT_ITEMS.flatMap((i) => i.unlock.map((u) => [i.id, u])).filter(([, u]) => u.type === 'achievement' && u.ids.some((a) => IDS.some((id) => a.startsWith(`${id}-`)) || a === 'general-region-za'));
  assert.ok(mine.length >= 12, String(mine.length));
  for (const [id, u] of mine) for (const a of u.ids) assert.ok(ach.has(a), `${id}: ${a}`);
  assert.deepEqual(TOURS.find((t) => t.id === 'tour-cape').stages.map((s) => s.item), IDS.filter((id) => id !== 'franschhoek').map((id) => `builtin-park-${id}`));
  for (const id of IDS) assert.equal(countryOf(PARK[id].park), 'South Africa');
});

test('the Swartberg: gravel from the end of the tar to the top, walls on the drop side', () => {
  const s = read('routes/scenes/swartberg.json'), g = s.road.zones.filter((z) => z.surface === 'tierra'), e = points('swartberg').map((p) => p[2]);
  assert.ok(g[0].fromM < 7300 && g.at(-1).toM >= e.length * 10 - 20); assert.ok(e.at(-1) > 1550 && e[0] < 640); assert.ok(['left', 'right'].every((side) => s.terraceWalls.some((q) => q.dry && q.side === side && q.fromM < 10700 && q.toM > 20300)));      // ([swartberg treatment] one dry-laid wall on the road's own line, in place of 1,173 loose pieces)
});

test('Chapman’s Peak: the half-tunnel is where the map has it, and Hout Bay is a second start', () => {
  const s = read('routes/scenes/chapmans.json'), t = s.place.filter((p) => p.asset === 'za_galery').map((p) => p.atM); assert.ok(Math.min(...t) > 2850 && Math.max(...t) < 3170);
  assert.ok(PARK.chapmans.stops.some((q) => q.name === 'Hout Bay' && q.atM > 10000 && q.atM < 10800)); assert.ok(points('chapmans').at(-1)[2] < 12);
});
