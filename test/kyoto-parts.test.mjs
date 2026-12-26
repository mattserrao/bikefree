// [kyoto treatment, 25 Dec 2026] Kyoto's evening ride (tools/kyoto/): several still lakes on one ride, fires on a hillside, the ground beside a lake kept as it was baked, and everything the scene stands in the street is in its kits.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { stillAt, StillLakes } from '../js/engine/still-lake.js';
import { ShoreFires } from '../js/world/toolbox/effects/shore-fires.js';
import { SCENE_FIELDS } from '../js/world/toolbox/scene-schema.js';
import * as THREE from '../vendor/three.js';

const read = (f) => readFileSync(new URL(`../${f}`, import.meta.url), 'utf8'), S = JSON.parse(read('routes/scenes/kyoto.json'));

test('a list of still lakes: never two at once, one picture for all', () => {
  assert.ok(Array.isArray(S.stillLake) && S.stillLake.length === 3); for (let s = 0; s < 16100; s += 10) assert.ok(S.stillLake.filter((q) => stillAt(q, s) > 0).length < 2, String(s));
  const L = new StillLakes(S.stillLake, () => ({ x: 0, z: 0 })); assert.ok(L.list.every((q) => q.u === L.list[0].u && q.mirror === L.list[0].mirror)); L.dispose();
  assert.ok(SCENE_FIELDS.stillLake.keys.includes('hide'));
});
test('fires on a hillside: a point brings its own height, dry ones lay no light on water; without them as before', () => {
  const make = (c) => { const F = new ShoreFires(new THREE.Group(), c, { toLocal: (a, b) => ({ x: a, z: b }), metre: () => 0 }), g = F.flame.geometry; return [[...g.attributes.aAt.array].map((v) => Math.round(v * 10) / 10), g.attributes.position.count]; };
  assert.deepEqual(make({ points: [[1, 2, 80]], waterM: 10, dry: true }), [[1, 80, 2], 4]); assert.deepEqual(make({ points: [[1, 2]], waterM: 10 }), [[1, 10.4, 2], 8]);
  assert.ok(S.shoreFires.points.length > 90 && S.shoreFires.points.every((p) => p[2] > 55));
});
test('the ground beside a lake is lifted as before unless a scene asks', () => {
  assert.match(read('js/world/toolbox/landscape/real-terrain.js'), /config\.lipSlope \?\? \.04/); assert.ok(SCENE_FIELDS.lipSlope);
  assert.deepEqual(readdirSync(new URL('../routes/scenes/', import.meta.url)).filter((f) => f.endsWith('.json') && read(`routes/scenes/${f}`).includes('"lipSlope"')), ['kyoto.json']);
});
test('all that stands in the streets is in the kits, and the lamps\' light reaches the whole ride', () => {
  const A = new Set([S.street.kit, ...S.street.kits].flatMap((f) => Object.keys(JSON.parse(read(f)).assets))); for (const q of S.street.items) assert.ok(A.has(q.asset), q.asset);
  const P = [...read('routes/parks/kyoto.gpx').matchAll(/lat="([\d.-]+)" lon="([\d.-]+)"/g)].map((m) => [+m[1] * 111320, +m[2] * 111320 * Math.cos(35 * Math.PI / 180)]);
  for (const k of [0, 1]) { const v = P.map((p) => p[k]); assert.ok(Math.max(...v) - Math.min(...v) + 180 < 2048 * S.cityBlocks.lightCellM, 'the light\'s picture is 2048 cells wide at the most'); }
});
test('fireflies: each zone keeps to its side and its stretch, half as many on a phone; only Kyoto asks for them', async () => {
  const { planFieldFireflies } = await import('../js/world/toolbox/effects/field-fireflies.js'), frameAt = (m) => ({ x: 0, z: -m, fx: 0, fz: -1 }), cfg = { zones: [{ fromM: 100, toM: 300, side: 'right', lat: [7, 40], per100: 50, upM: [.4, 2.8] }] };
  const a = planFieldFireflies(cfg, frameAt), b = planFieldFireflies(cfg, frameAt, true); assert.equal(a.length, 100); assert.equal(b.length, 50);
  assert.ok(a.every((q) => q.x >= 7 && q.x <= 40 && -q.z >= 100 && -q.z <= 300 && q.up >= .4 && q.up <= 2.8)); assert.deepEqual(planFieldFireflies(cfg, frameAt), a);
  assert.ok(S.fieldFireflies.zones.length); assert.ok(SCENE_FIELDS.fieldFireflies);
});
test('what Kyoto asks of shared parts stays off elsewhere: cherry distances, far shadows, fine water', () => {
  assert.equal(S.sakura.bands.length, 3); assert.ok(S.street.shadow); assert.equal(S.water.lakeBlock, 6); assert.equal(S.lipReachM, 6);
  assert.match(read('js/world/stylized-terrain.js'), /water\.lakeBlock \?\? 0/); assert.match(read('js/world/toolbox/landscape/real-terrain.js'), /config\.lipReachM \?\? 40/);
  for (const f of readdirSync(new URL('../routes/scenes/', import.meta.url))) if (/\.json$/.test(f) && f !== 'kyoto.json') assert.ok(!/"lakeBlock"|"lipReachM"/.test(read(`routes/scenes/${f}`)), f);
});
