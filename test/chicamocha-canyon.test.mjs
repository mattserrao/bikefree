// Chicamocha's canyon (chicamocha treatment, 24 Dec 2026): the river falls all the way and is drawn where the scene asks, the camera's looks into the canyon rise over the rail, nothing hangs on the cliffs any more.
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync } from 'node:fs';
import { levels, evenly, GorgeRiver } from '../js/world/toolbox/landscape/gorge-river.js';
const S = JSON.parse(readFileSync(new URL('../routes/scenes/chicamocha.json', import.meta.url)));

test('the water never runs uphill, however uneven its bed', () => {
  const bed = Array.from({ length: 80 }, (_, i) => 500 - i * .4 + 9 * Math.sin(i * .9)), y = levels(bed); for (let i = 1; i < y.length; i++) assert.ok(y[i] <= y[i - 1] + 1e-9, `at ${i}`);
  const P = evenly([{ x: 0, z: 0 }, { x: 100, z: 0 }, { x: 100, z: 55 }], 10); assert.equal(P.length, 16); for (let i = 1; i < P.length; i++) assert.ok(Math.hypot(P[i].x - P[i - 1].x, P[i].z - P[i - 1].z) < 10.01);
});
test('the river is one mesh that the land is kept under', () => {
  const added = [], R = new GorgeRiver({ add: (g) => added.push(g) }, [{ path: [[0, 0], [0, 400], [300, 700]], widthM: 60 }], { heightAt: (x) => 100 - x * .01, toLocal: (a, b) => ({ x: b, z: a }) });
  assert.equal(added.length, 1); assert.deepEqual(R.laid, [R.mesh]); const n = R.mesh.geometry.attributes.normal; for (let i = 0; i < n.count; i += 17) assert.ok(n.getY(i) > .5); R.dispose();
});
test('the scene: river, bridge, five looks at most, level yards, goats in flocks', () => {
  assert.equal(S.gorgeRiver.length, 1); assert.ok(S.gorgeRiver[0].path.length > 60); assert.equal(S.bridges[0].name, 'Puente de Pescadero');
  assert.ok(S.glances.length <= 5 && S.glances.every((g) => g.liftM > 0 && g.downDeg > 0 && g.maxDeg <= 58));
  assert.ok(S.place.filter((p) => /^co_tapiab?$/.test(p.asset) && p.atM < 19000).length === 8); assert.ok(!S.place.some((p) => p.asset === 'co_cabra')); assert.ok(S.place.filter((p) => p.asset === 'co_cabras').length >= 12);
  assert.ok(S.place.filter((p) => p.asset === 'co_condor').length === 4); assert.equal(S.cables.move, true); assert.ok(S.life.movers.some((m) => m.kit === 'mv_paraglider') && S.life.movers.some((m) => m.kit === 'mv_condor'));
});
