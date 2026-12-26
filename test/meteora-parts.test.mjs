// The parts Meteora brought (tools/meteora/): weathered rock, the net on its rope, light that comes once, windows that go out with the lamps. [meteora treatment, 25 Dec 2026]
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { WEATHERED } from '../js/engine/weathered-rock.js';
import { loadAt, netGeometry } from '../js/world/toolbox/effects/rope-hoist.js';
import { SummitLight } from '../js/engine/summit-light.js';
import { SCENE_FIELDS } from '../js/world/toolbox/scene-schema.js';

const read = (p) => readFileSync(new URL(`../${p}`, import.meta.url), 'utf8'), S = JSON.parse(read('routes/scenes/meteora.json'));

test('only the towers wear the weathered rock', () => {
  for (const n of ['Placed gr_vrachosa LOD 0', 'Placed gr_vrachosmegalo LOD 2']) assert.ok(WEATHERED.test(n), n);
  for (const n of ['Placed gr_rocka LOD 0', 'Placed mt_monikeep LOD 0', 'Engine ground']) assert.ok(!WEATHERED.test(n), n);
});

test('the net leaves the ground at the first metre, is up at the second, and holds something', () => {
  const q = S.hoists[0]; assert.equal(loadAt(q, 0), q.footM); assert.equal(loadAt(q, q.riseM[1] + 1), q.topM); const m = loadAt(q, (q.riseM[0] + q.riseM[1]) / 2); assert.ok(m > q.footM && m < q.topM);
  const g = netGeometry({}); assert.equal(g.position.length, g.normal.length); assert.ok(g.position.every(Number.isFinite) && Math.max(...g.index) < g.position.length / 3);
});

test('first light comes once: on the next lap it stays as its last key says', () => {
  const none = { traverse() {} }, L = new SummitLight({ once: true, keys: [[0, 600, 0], [100, 500, 2], [200, 300, 0]] }); L.tick(100, none); assert.equal(L.u.uSummit.value.z, 2); L.tick(100, none, true); assert.equal(L.u.uSummit.value.z, 0);
  const M = new SummitLight({ keys: [[0, 600, 0], [100, 500, 2]] }); M.tick(0, none, true); assert.equal(M.u.uSummit.value.z, 0);
});

test('off unless a scene asks', () => {
  assert.ok(SCENE_FIELDS.hoists); for (const n of readdirSync(new URL('../routes/scenes/', import.meta.url)).filter((n) => /^[a-z]+\.json$/.test(n) && n !== 'meteora.json' && n !== 'stelvio.json')) { const t = read(`routes/scenes/${n}`); assert.ok(!t.includes('"hoists"') && !t.includes('"litBy"') && !t.includes('gr_vrachosa'), n); }
});
