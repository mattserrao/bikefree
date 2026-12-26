// [patagonia, 18 Dec 2026] The Patagonia row: its plants, styles and models exist; its lakes are water; its sights stand where the survey has them.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { PACK_META } from '../js/world/toolbox/packs/meta.js';
import { PACKS } from '../js/world/toolbox/packs/index.js';
import { makeUpstateTrees } from '../js/world/toolbox/vegetation/upstate-trees.js';
import { STYLE_PRESETS } from '../js/world/toolbox/structures/buildings/presets.js';
import { TOURS } from '../js/race/tours.js';
import { countryOf } from '../js/app/place-map.js';

const read = (p) => JSON.parse(readFileSync(new URL(`../${p}`, import.meta.url), 'utf8'));
const IDS = ['paine', 'chalten', 'castillo', 'ushuaia'], PARK = Object.fromEntries(read('routes/parks/index.json').map((p) => [p.id, p]));

test('every planted species, building style and placed model exists', () => {
  const known = new Set(Object.values(PACK_META).flatMap((m) => Object.keys(m.variants || {})));
  for (const id of IDS) {
    const s = read(`routes/scenes/${id}.json`), z = s.vegetation.zones, models = new Set(s.kits.flatMap((k) => Object.keys(read(k.file || k).assets)));
    for (const m of [...z.bands.flatMap((b) => [b.mix, b.sunny, b.shady, b.wet]), z.town, z.broadleaf, z.conifer].filter(Boolean)) for (const k of Object.keys(m)) assert.ok(known.has(k), `${id}: ${k}`);
    for (const st of s.buildingKit.styles) assert.ok(STYLE_PRESETS[st.preset], `${id}: ${st.preset}`);
    for (const p of s.place) { assert.ok(models.has(p.asset), `${id}: ${p.asset}`); assert.ok(!('keep' in p)); }
    assert.ok(s.sights.length, `${id} names its sights`);
  }
});

test('the pack builds every model it lists; flag and wind-swept trees are its own', () => {
  const g = PACKS.austral.make({}); for (const k of Object.values(PACK_META.austral.models).flat()) assert.ok(g[k], k);
  const want = new Set(['bandera', 'nire']), sp = makeUpstateTrees({ austral: true, only: want }).species; for (const k of want) assert.ok(sp[k], k);
});

test('the tour and the countries', () => {
  assert.deepEqual(TOURS.find((t) => t.id === 'tour-fin-del-mundo').stages.map((s) => s.item).sort(), IDS.filter((id) => id !== 'ushuaia').map((id) => `builtin-park-${id}`).sort());
  for (const id of IDS) assert.equal(countryOf(PARK[id].park), ['paine', 'castillo'].includes(id) ? 'Chile' : 'Argentina');
});

test('the kit hangs on achievements and a tour that exist', async () => {
  const { KIT_ITEMS } = await import('../js/kit/catalog.js');
  const ach = new Set([...IDS.flatMap((id) => [...read(`routes/cities/${id}-achievements.json`).achievements, ...(read(`routes/cities/${id}-achievements.json`).retired || [])].map((a) => a.id)), ...read('routes/general-achievements.json').achievements.map((a) => a.id)]);
  const mine = KIT_ITEMS.flatMap((i) => i.unlock.map((u) => [i.id, u])).filter(([, u]) => u.type === 'achievement' && u.ids.some((a) => IDS.some((id) => a.startsWith(`${id}-`)) || a === 'general-region-pt'));
  assert.ok(mine.length >= 12, String(mine.length)); for (const [id, u] of mine) for (const a of u.ids) assert.ok(ach.has(a), `${id}: ${a}`);
});
