// [cartagena treatment, 23 Dec 2026] the Caribbean fronts and their boards, the beach that is seen from the road, and that no other route takes any of it unasked
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync, readdirSync } from 'node:fs';
import { CARIBBEAN, CARIBBEAN_SHOPS, wideCo, uprightCo } from '../js/world/toolbox/city/caribbean-blocks.js'; import { herdsFor } from '../js/world/toolbox/life/regional-herds.js';
const scene = (id) => JSON.parse(readFileSync(new URL(`../routes/scenes/${id}.json`, import.meta.url)));

test('every kind of house has its shops, and what stands behind it exists', () => {
  for (const [k, q] of Object.entries(CARIBBEAN)) { assert.ok(CARIBBEAN_SHOPS[k]?.length, k); assert.ok(q.minM < q.maxM && q.walls.every((c) => /^#[0-9a-f]{6}$/.test(c))); if (q.back) assert.ok(CARIBBEAN[q.back[0]]); assert.ok(CARIBBEAN_SHOPS[k].every((r) => r >= 0 && r < 13)); }
});
test('the boards: a trade and a name on each, none longer than fits', () => {
  const all = Array.from({ length: 104 }, (_, i) => wideCo(i)); assert.ok(all.every((t) => t.length > 4 && t.length < 26)); assert.ok(new Set(all).size > 70); for (let i = 0; i < 96; i++) assert.ok([...uprightCo(i)].length < 9);
});
test('Cartagena: nothing stands in the lane but what hangs over it; the beach side has no houses and no wild trees; nothing grazes in the city', () => {
  const S = scene('cartagena'); for (const q of S.street.items) if (!/^ct_(banderin|paraguas|arco)/.test(q.asset)) assert.ok(q.lat >= 4, `${q.asset} at ${q.atM}: ${q.lat}`);
  assert.ok(S.viewLanes.some((q) => q.fromM < 6800 && q.toM > 9200 && q.widthM >= 60)); assert.ok(!S.cityBlocks.infill.some((q) => q.side === 'right' && q.fromM < 9200 && q.toM > 7100)); assert.deepEqual(herdsFor('colombia', 'cartagena-places.bin.gz'), []); assert.ok(S.streetPeople.oldTown);
});
test('no other route (but Amalfi, Siena, Shimanami and Kotor, for the last) asks for the Caribbean houses, the lit paving or the old streets\' own footing', () => {
  for (const f of readdirSync(new URL('../routes/scenes/', import.meta.url))) if (/^[a-z]+\.json$/.test(f) && f !== 'cartagena.json') { const o = scene(f.slice(0, -5)); assert.ok(!JSON.stringify(o.cityBlocks?.zones || []).includes('"ct-'), f); assert.ok((!o.cityBlocks?.lightPaving || /^(rio|kigali)\.json$/.test(f)) && (f === 'siena.json' || f === 'amalfi.json' || f === 'shimanami.json' || f === 'kotor.json' || f === 'meteora.json' || f === 'vallesagrado.json' || !o.streetPeople?.oldTown), f); }
});
