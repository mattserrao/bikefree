// [shimanami treatment, 24 Dec 2026] Shimanami Kaidō: still water keeps the shaders' other routes as they were, the tide race's numbers, the castle's moat clear of the road, the town's rows and corners, no slabs of crop and no foreign houses.
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync, readdirSync } from 'node:fs';
import { stillVertex, stillFragment, stillUniforms } from '../js/engine/still-water.js'; import { whirlData, TideRace } from '../js/engine/tide-race.js'; import { SCENE_FIELDS } from '../js/world/toolbox/scene-schema.js';
const read = (p) => readFileSync(new URL(`../${p}`, import.meta.url), 'utf8'), S = JSON.parse(read('routes/scenes/shimanami.json')), at = (la, lo) => ({ x: (lo - 133) * 92200, z: (34.1 - la) * 111320 });

test('still water: off without the field; the replaced lines are still in the sea\'s shaders', () => {
  assert.deepEqual(stillUniforms(undefined, null), {}); const U = stillUniforms(S.stillWater, { toLocal: at }); assert.equal(U.uStill.value.length, 6); assert.ok(S.stillWater.length <= 6);
  assert.throws(() => stillVertex('nothing of it')); assert.throws(() => stillFragment('nothing of it'));
});
test('the tide race: up to twelve whirls, seen only near by', () => {
  assert.ok(whirlData(Array(20).fill(S.tideRace.whirls[0]), at).length === 12); const T = new TideRace(S.tideRace, at), q = T.D[0]; T.tick({ x: q[0], z: q[1] }); assert.ok(T.mesh.visible); T.tick({ x: q[0] + 9000, z: q[1] }); assert.ok(!T.mesh.visible); T.dispose();
});
test('Imabari: corners at every row\'s end, a keep, a rampart, no slabs, no houses of the old set', () => {
  const n = (a) => S.street.items.filter((q) => q.asset === a).length; assert.equal(n('tenshu'), 1); assert.equal(n('sumi'), 4); assert.ok(n('jokaku') + n('jokaku1') > 90); assert.ok([0, 1, 2].reduce((a, k) => a + n(`kadoya${k}`), 0) >= 40);
  assert.ok(!S.place.some((q) => /^jp_champ|^jp_shiro/.test(q.asset))); assert.deepEqual(S.homes.map, []);
});
test('both parts are in the schema and off everywhere else', () => {
  for (const f of ['stillWater', 'tideRace']) { assert.ok(SCENE_FIELDS[f], f); for (const n of readdirSync(new URL('../routes/scenes/', import.meta.url)).filter((x) => x.endsWith('.json') && x !== 'shimanami.json' && !(f === 'stillWater' && (x === 'sacalobra.json' || x === 'apostles.json')))) assert.ok(!read(`routes/scenes/${n}`).includes(`"${f}"`), `${n}: ${f}`); }
});
