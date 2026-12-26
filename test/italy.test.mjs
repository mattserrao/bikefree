// [italy, 15 Dec] The Italy slice: every tree the four scenes plant has a variant count in some pack (a species of the scene's
// second pack was planted as "castagnoNaN" near the road and never drawn), and each route's jersey hangs on a real achievement.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { PACK_META } from '../js/world/toolbox/packs/meta.js';
import { KIT_ITEMS } from '../js/kit/catalog.js';
import { TOURS } from '../js/race/tours.js';

const read = (p) => JSON.parse(readFileSync(new URL(`../${p}`, import.meta.url), 'utf8'));
const IDS = ['cipressapoggio', 'siena', 'ghisallo', 'trecime'];

test('every planted species has its variants', () => {
  const known = new Set(Object.values(PACK_META).flatMap((m) => Object.keys(m.variants || {})));
  for (const id of IDS) {
    const z = read(`routes/scenes/${id}.json`).vegetation.zones;
    const mixes = [...z.bands.flatMap((b) => [b.mix, b.sunny, b.shady]), z.town, z.broadleaf, z.conifer].filter(Boolean);
    for (const m of mixes) for (const s of Object.keys(m)) assert.ok(known.has(s), `${id}: ${s}`);
  }
});

test('the kit hangs on achievements and a tour that exist', () => {
  const ach = new Set([...[...IDS, 'amalfi'].flatMap((id) => [...read(`routes/cities/${id}-achievements.json`).achievements, ...(read(`routes/cities/${id}-achievements.json`).retired || [])].map((a) => a.id)), ...read('routes/general-achievements.json').achievements.map((a) => a.id)]);
  const rules = KIT_ITEMS.flatMap((i) => i.unlock.map((u) => [i.id, u]));
  const italian = rules.filter(([, u]) => u.type === 'achievement' && u.ids.some((a) => IDS.some((id) => a.startsWith(`${id}-`)) || a === 'general-region-it'));
  assert.ok(italian.length >= 12);
  for (const [id, u] of italian) for (const a of u.ids) assert.ok(ach.has(a), `${id}: ${a}`);
  const tour = TOURS.find((t) => t.id === 'corsa-quattro-terre');
  assert.deepEqual(tour.stages.map((s) => s.item), ['amalfi', ...IDS.slice(1)].map((id) => `builtin-park-${id}`));
});
