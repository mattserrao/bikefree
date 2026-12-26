// [masca treatment, 25 Dec 2026] Masca's own parts: the laurel forest's trees, the road to the sea, the village on its ridge.
import { test } from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync } from 'node:fs';
import { ENGINE_ROUTES } from '../js/engine/routes.js'; import { LAUREL_KINDS, LAUREL_CROWNS, LAUREL_BARK } from '../js/engine/laurel-trees.js';
const read = (p) => JSON.parse(readFileSync(new URL('../' + p, import.meta.url), 'utf8')), S = read('routes/scenes/masca.json');

test('the laurel forest: every kind has its crown and bark, and only Masca plants it', () => {
  for (const [n, [form, h, r]] of Object.entries(LAUREL_KINDS)) { assert.ok(LAUREL_CROWNS[form] && LAUREL_BARK[form], n); assert.ok(h > r, n); }
  for (const [id, r] of Object.entries(ENGINE_ROUTES)) if (id !== 'masca') assert.ok(!Object.values(r.trees || {}).some((t) => LAUREL_KINDS[t]), id);
});
test('one light from the start to the sea (the owner\'s choice), and the weather says so', () => {
  assert.ok(!ENGINE_ROUTES.masca.rideLight); assert.equal(S.weather.labels.clear, 'Late sun on the cliffs'); assert.equal(ENGINE_ROUTES.masca.look.label, S.weather.labels.clear);
});
test('the crowd of Las Portelas stands in the village, and nobody stands between the finish and the sea', () => {
  const C = S.raceDay.crowd, P = C.filter((c) => c.name === 'Las Portelas'); assert.ok(P.length && P.every((c) => c.fromM > 12900 && c.toM < 13340)); const F = C.at(-1); assert.equal(F.sides, 'left'); assert.equal(S.raceDay.barriers.at(-1).sides, 'left');
});
test('the houses of Masca stand on the back of the ridge at heights of their own', () => {
  const H = S.roadKit.items.filter((q) => /^mc_casa/.test(q.asset) && q.ll); assert.ok(H.length > 25); for (const q of H) assert.ok(q.y > 570 && q.y < 620, q.asset);
});
