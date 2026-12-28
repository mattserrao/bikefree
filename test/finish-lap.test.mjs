// Where the finish camera ends (25 Dec 2026): Venice's stays in the square, Tokyo's laps turn round to the clock gate they have ridden through.
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync, readdirSync } from 'node:fs';
import { SCENE_FIELDS } from '../js/world/toolbox/scene-schema.js';
const scene = (id) => JSON.parse(readFileSync(new URL(`../routes/scenes/${id}.json`, import.meta.url)));
test('Venice: the finish camera stays behind the rider, not in the Basilica’s porch', () => { const f = scene('venice').finishView; assert.ok(f.pushM < 0 && f.pushM > -40); assert.equal(f.bearingDeg, 98); });
test('Tokyo: laps stop past the clock gate, so their view looks back at it', () => {
  const S = scene('tokyo'), f = S.finishView; assert.ok(S.raceDay.finishM + f.coastM > 78); assert.equal((f.lap.bearingDeg - f.bearingDeg + 360) % 360, 180); assert.ok(f.lap.pushM < 0 && f.pushM < 0);
});
test('finishView.lap is off for every route that does not ask', () => {
  assert.ok(SCENE_FIELDS.finishView.keys.includes('lap')); const all = readdirSync(new URL('../routes/scenes/', import.meta.url)).filter((f) => /^[a-z0-9]+\.json$/.test(f)).map((f) => f.slice(0, -5));
  assert.deepEqual(all.filter((id) => scene(id).finishView?.lap), ['guanajuato', 'marrakech', 'meteora', 'tokyo']);
});
