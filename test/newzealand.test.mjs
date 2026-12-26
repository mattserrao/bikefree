// [new zealand, 16 Dec] The New Zealand row: its plants, styles and models exist, its kit hangs on real achievements and its tour; Milford's road
// goes straight up through Homer Tunnel at one in ten and comes out the other side; the Crown Range climbs to 1,060 m; Queenstown ends at the lake.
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
const IDS = ['aoraki', 'crownrange', 'milford', 'queenstown'];
const PARK = Object.fromEntries(read('routes/parks/index.json').map((p) => [p.id, p]));
const points = (id) => [...readFileSync(new URL(`../routes/parks/${id}.gpx`, import.meta.url), 'utf8').matchAll(/lat="([\d.-]+)" lon="([\d.-]+)"><ele>([\d.-]+)/g)].map((m) => m.slice(1, 4).map(Number));

test('every planted species, building style and placed model exists', () => {
  const known = new Set(Object.values(PACK_META).flatMap((m) => Object.keys(m.variants || {})));
  for (const id of IDS) {
    const s = read(`routes/scenes/${id}.json`), z = s.vegetation.zones, models = new Set(s.kits.flatMap((k) => Object.keys(read(k.file || k).assets)));
    for (const m of [...z.bands.flatMap((b) => [b.mix, b.sunny, b.shady, b.wet]), z.town, z.broadleaf, z.conifer].filter(Boolean)) for (const k of Object.keys(m)) assert.ok(known.has(k), `${id}: ${k}`);
    for (const st of s.buildingKit.styles) assert.ok(STYLE_PRESETS[st.preset], `${id}: ${st.preset}`);
    for (const p of s.place) assert.ok(models.has(p.asset), `${id}: ${p.asset}`);
  }
});

test('the pack builds every model it lists, and its trees are its own', () => {
  const g = PACKS.aotearoa.make({}); for (const k of Object.values(PACK_META.aotearoa.models).flat()) assert.ok(g[k], k);
  const want = new Set(Object.values(read('routes/scenes/crownrange.json').suite.trees)); want.delete('treefern');
  const sp = makeUpstateTrees({ aotearoa: true, only: want }).species; for (const k of want) assert.ok(sp[k], k);
  const others = makeUpstateTrees({ desert: true, andes: true, italia: true, japan: true, only: want }).species; assert.deepEqual(Object.keys(others), [], 'no other kit answers to their names');
});

test('the kit hangs on achievements and a tour that exist', () => {
  const ach = new Set([...IDS.flatMap((id) => [...read(`routes/cities/${id}-achievements.json`).achievements, ...(read(`routes/cities/${id}-achievements.json`).retired || [])].map((a) => a.id)), ...read('routes/general-achievements.json').achievements.map((a) => a.id)]);
  const mine = KIT_ITEMS.flatMap((i) => i.unlock.map((u) => [i.id, u])).filter(([, u]) => u.type === 'achievement' && u.ids.some((a) => IDS.some((id) => a.startsWith(`${id}-`)) || a === 'general-region-nz'));
  assert.ok(mine.length >= 12, String(mine.length));
  for (const [id, u] of mine) for (const a of u.ids) assert.ok(ach.has(a), `${id}: ${a}`);
  assert.deepEqual(TOURS.find((t) => t.id === 'tour-long-white-cloud').stages.map((s) => s.item), IDS.filter((id) => id !== 'queenstown').map((id) => `builtin-park-${id}`));
  for (const id of IDS) assert.equal(countryOf(PARK[id].park), 'New Zealand');
});

test('Milford Road: through Homer Tunnel on a straight one in ten, and out of its far end', () => {
  const t = read('routes/scenes/milford.json').mountainRoad.tunnels[0], e = points('milford').map((p) => p[2]), a = e[Math.round(t.fromM / 10)], b = e[Math.round(t.toM / 10)];
  assert.ok(t.toM - t.fromM > 1150 && t.toM - t.fromM < 1300); assert.ok(b - a > 105 && b - a < 130, `${a} → ${b}`);
  for (let m = t.fromM; m < t.toM - 60; m += 50) { const g = (e[(m + 50) / 10 | 0] - e[m / 10 | 0]) / 50; assert.ok(g > .05 && g < .13, `${m}: ${g}`); }
  assert.ok(e.length * 10 > t.toM + 250, 'the finish is in the open');
});

test('the Crown Range tops out above 1,050 m; Aoraki climbs its valley; Queenstown ends by the lake', () => {
  const c = points('crownrange').map((p) => p[2]); assert.ok(c.at(-1) > 1050 && c.at(-1) === Math.max(...c));
  const a = points('aoraki').map((p) => p[2]); assert.ok(a.at(-1) > 715 && a[0] < 570);
  assert.ok(points('queenstown').at(-1)[2] < 313);
});
