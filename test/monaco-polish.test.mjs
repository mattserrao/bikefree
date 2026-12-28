// Monaco's second polish: the racing line in the asphalt, the leaning mirror of a wet road, and nothing painted off the road.
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
import * as THREE from '../vendor/three.js';
import { rubberMap, onePars, oneKey } from '../js/engine/one-road.js';
import { leanAt } from '../js/engine/road-mirror.js';
import { mirrored, FarCut } from '../js/world/toolbox/core/mirror-view.js';

const S = JSON.parse(fs.readFileSync(new URL('../routes/scenes/monaco.json', import.meta.url))), R = S.road.rubber;
test('rubber stays on the carriageway and runs out to nothing', () => {
  for (const [a, b, d0, d1, k] of R.marks) { assert.ok(b > a && k <= 1); assert.ok(Math.abs(d0) < 3.4 && Math.abs(d1) < 3.4); } for (const [, d] of R.line) assert.ok(Math.abs(d) < 3);
  const m = rubberMap({ marks: [[100, 130, 0, 1, .8]], line: [[0, 0, .4], [500, 1, .8]] }, 500), at = (s) => m.data[Math.floor(s / 500 * m.w) * 4 + 1]; assert.equal(at(90), 0); assert.ok(at(115) > .7); assert.ok(at(129.5) < .3); assert.equal(at(140), 0);
});
test('only a scene that asks has rubber in its road', () => { assert.ok(!onePars({ road: { one: 1 } }).includes('uRub')); assert.ok(onePars({ road: { one: 1, rubber: R } }).includes('uRub')); assert.notEqual(oneKey({ road: {} }), oneKey({ road: { rubber: R } })); });
test('the mirror leans with the road, and level it is the old one', () => {
  const l = leanAt({ x: 0, y: 5, z: 0 }, { x: 0, y: 7, z: -20 }); assert.ok(Math.abs(Math.hypot(l.nx, l.ny, l.nz) - 1) < 1e-9 && l.nz > 0 && l.ny > .99);
  const c = new THREE.PerspectiveCamera(60, 1.6, .1, 5000); c.position.set(3, 9, 4); c.lookAt(0, 6, -20); c.updateMatrixWorld(); const a = mirrored(new THREE.PerspectiveCamera(), c, 2, {}), b = mirrored(new THREE.PerspectiveCamera(), c, 2, {}, { x: 0, y: 2, z: 0, nx: 0, ny: 1, nz: 0 });
  assert.ok(a.position.distanceTo(b.position) < 1e-6); a.projectionMatrix.elements.forEach((v, i) => assert.ok(Math.abs(v - b.projectionMatrix.elements[i]) < 1e-4)); assert.ok(a.quaternion.angleTo(b.quaternion) < 1e-5);
});
test('a mirror leaves out what is far or looks small, and puts it back', () => {
  const at = [[10, 5], [100, 5], [100, 1], [500, 60]], on = at.map(() => true), b = { matrixWorld: new THREE.Matrix4(), _instanceInfo: at.map((_, i) => ({ geometryIndex: i, active: true, get visible() { return on[i]; } })), getBoundingSphereAt: (i, s) => s.set(new THREE.Vector3(0, 0, 0), at[i][1]), getMatrixAt: (i, m) => m.makeTranslation(at[i][0], 0, 0), setVisibleAt: (i, v) => { on[i] = v; } };
  const c = new FarCut(420, .04); c.hide(b, { x: 0, z: 0 }); assert.deepEqual(on, [true, true, false, false]); c.show(); assert.deepEqual(on, [true, true, true, true]); assert.equal(c.off.length, 0);
});
