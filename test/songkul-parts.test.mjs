// Song-Kul: the storm over the far shore (js/engine/far-storm.js), the bay beside the road, the walls under the bends, the herders on horseback. [songkul treatment, 26 Dec 2026]
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync, readdirSync } from 'node:fs';
import { stormAt, FarStorm } from '../js/engine/far-storm.js'; import { SCENE_FIELDS } from '../js/world/toolbox/scene-schema.js'; import { ANIMALS } from '../js/world/toolbox/life/figures/animals.js';
const read = (f) => readFileSync(new URL('../' + f, import.meta.url), 'utf8'), S = JSON.parse(read('routes/scenes/songkul.json'));
test('the storm comes up along the ride, moves over the far shore and stays there to the line', () => {
  const K = S.farStorm.keys, a = stormAt(K, 0), z = stormAt(K, 40000); assert.deepEqual(a, { k: 0, at: 0 }); assert.deepEqual(z, { k: 1, at: 1 }); let was = -1; for (let s = K[0][0]; s < K.at(-1)[0]; s += 50) { const q = stormAt(K, s); assert.ok(q.at >= was && q.k >= 0 && q.k <= 1); was = q.at; }
  const F = new FarStorm(S.farStorm, (la, lo) => ({ x: lo, z: la })); F.tick(0); assert.ok(!F.mesh.visible); F.tick(30000); assert.ok(F.mesh.visible && F.u.uK.value === 1); F.dispose();
});
test('only Song-Kul asks for it', () => { assert.ok(SCENE_FIELDS.farStorm); for (const f of readdirSync(new URL('../routes/scenes/', import.meta.url))) if (/^[a-z0-9]+\.json$/.test(f) && f !== 'songkul.json' && f !== 'hardknott.json' && f !== 'chicago.json') assert.ok(!read(`routes/scenes/${f}`).includes('"farStorm"'), f); });
test('its animals exist, nobody stands in the lane, the flock is over before the rider', () => {
  for (const h of [...S.herdSpots, ...S.herdCrossing, ...S.stampede, ...S.herdRun]) for (const k of [].concat(h.kind)) assert.ok(ANIMALS[k], k);
  for (const h of S.herdRun) assert.equal(typeof h.kind, 'string', 'a run takes one kind'); for (const h of S.herdCrossing) assert.ok(h.clearM >= 30 && h.leadM > h.clearM); for (const q of S.roadKit.items) assert.ok(q.lat >= 7.5, `${q.asset} at ${q.atM}`);
  assert.equal(S.stampede.filter((q) => q.fileM == null).reduce((n, q) => n + q.count, 0), 20);
});
test('walls hold up the bends; no camera turn leaves the ride', () => { assert.equal(S.terraceWalls.length, 2); for (const g of S.glances) assert.ok(g.toM > g.fromM && g.toM < 31130); });
