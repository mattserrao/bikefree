// Teide [teide treatment, 26 Dec 2026]: the volcano seen from the cleft to the line, the pines by name only, a brown flow only where a zone asks for its colour
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { PINE_KINDS, PINE_FORMS, PINE_CROWNS } from '../js/engine/canary-pines.js';
import { KINDS } from '../js/engine/more-trees.js';
import { SCENE_FIELDS } from '../js/world/toolbox/scene-schema.js';
import { NO_FOOTING } from '../js/world/toolbox/city/kit-place.js';
const read = (p) => JSON.parse(readFileSync(new URL(`../${p}`, import.meta.url), 'utf8')), S = read('routes/scenes/teide.json');

test('the Canary pine in its ages: every kind has a form or a crown, and none takes the name of another tree', () => {
  for (const [n, [form]] of Object.entries(PINE_KINDS)) { assert.ok(PINE_FORMS[form] || PINE_CROWNS[form], n); assert.equal(KINDS[n], PINE_KINDS[n], n); }
  assert.equal(KINDS.pinocanario[0], 'canarypine');      // (the plain one stays as it was for the other islands)
});
test('everything Teide places is in its kits, and nothing of the road kit stands in the lane', () => {
  const A = Object.assign({}, ...[S.roadKit.kit, ...S.roadKit.kits].map((f) => read(f).assets)), K = Object.assign({}, ...S.kits.map((f) => read(f).assets));
  for (const q of S.roadKit.items) { assert.ok(A[q.asset], q.asset); if (!q.ll) assert.ok(q.lat > 4.5, `${q.asset} at ${q.atM}: ${q.lat} m`); }
  for (const q of S.place) assert.ok(K[q.asset], q.asset); for (const k of ['lavaSea', 'columnRock', 'landPaint', 'cloudSea', 'roadKit', 'grandTrees']) assert.ok(SCENE_FIELDS[k] && S[k], k);
  assert.ok(NO_FOOTING.test('td_huevoa_malpais') && NO_FOOTING.test('td_cinchado_vrachos'));
});
test('the ride: 25.1 km, both timed climbs as they were', () => {
  const D = read('routes/cities/teide-segments.json').segments, L = Object.fromEntries(D.map((s) => [s.id, s.lengthM])); assert.equal(L['teide-climb-through-the-pines'], 11840); assert.equal(L['teide-climb-to-the-cable-car'], 6220);
  assert.ok(read('routes/parks/index.json').find((r) => r.id === 'teide').stats.turnS > 25000);      // ("Ride 25 km in one ride" can be earned)
});
