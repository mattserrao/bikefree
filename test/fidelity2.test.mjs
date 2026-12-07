// Fidelity 2 (6 Dec 2026): the far shadow cascade (pipeline.js farCascade), the near grass blades (grass-blades.js).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import * as THREE from '../vendor/three.js';
import { farCascade, FAR_CASCADE } from '../js/world/pipeline.js';
import { bladeClumpGeometry, BLADES, BLADE_REACH } from '../js/world/toolbox/landscape/grass-blades.js';

function world(qualityKey) {
  const scene = new THREE.Scene(), sun = new THREE.DirectionalLight(0xffffff, 3);
  scene.add(new THREE.AmbientLight()); scene.add(sun); scene.add(sun.target); scene.add(new THREE.Mesh());
  Object.assign(sun.shadow.camera, { left: -40, right: 40, top: 40, bottom: -40 });
  sun.position.set(0, 2000, 0);
  return { qualityKey, sun, scene, baked: {}, sunDir: new THREE.Vector3(0, 1, 0), renderer: { shadowMap: { enabled: true } } };
}

test('far cascade: High only, a black shadow-only light placed right after the sun (shadow light 1), removed off High', () => {
  const w = world('high');
  const L = farCascade(w, new THREE.Vector3(10, 0, 20));
  assert.ok(L && L.castShadow && L.intensity === 0);
  const kids = w.scene.children;
  assert.equal(kids.indexOf(L), kids.indexOf(w.sun) + 1);
  assert.equal(L.shadow.camera.right, FAR_CASCADE.high.span);
  assert.equal(farCascade(w, new THREE.Vector3()), L, 'kept, not remade');
  w.qualityKey = 'balanced';
  assert.equal(farCascade(w, new THREE.Vector3()), null);
  assert.equal(kids.indexOf(L), -1);
  assert.equal(farCascade(world('balanced'), new THREE.Vector3()), null);
});

test('grass blades: a clump of BLADES tapered blades, root at y 0, tips marked by uv.y 1; none on Phone', () => {
  const g = bladeClumpGeometry();
  assert.equal(g.index.count / 3, BLADES * 5);
  const y = g.attributes.position.array, uv = g.attributes.uv.array;
  let minY = Infinity; for (let i = 1; i < y.length; i += 3) minY = Math.min(minY, y[i]);
  assert.equal(minY, 0);
  assert.ok(Math.max(...uv.filter((_, i) => i % 2)) === 1);
  assert.equal(BLADE_REACH.low, 0);
});

test('budgets: the bench flags a view over its tier\'s draw calls, triangles, programs or heap', async () => {
  const { overBudget, BUDGETS } = await import('../tools/lib/budgets.mjs');
  assert.deepEqual(overBudget({ calls: 180, triangles: 1.2e6, programs: 90, heapMB: 400 }, 'balanced'), []);
  const o = overBudget({ calls: 320, triangles: 7e6, programs: 200, heapMB: 2000 }, 'high');
  assert.equal(o.length, 4);
  for (const q of ['low', 'balanced', 'high']) assert.ok(BUDGETS[q].calls <= 300, 'under 300 calls at peak on every tier');
});

test('far cars: one atlas of every kind\'s far car, each vertex marked with its kind', async () => {
  const { carAtlas, carGeometry, CAR_KINDS, ParkedCars, carMaterial } = await import('../js/world/toolbox/life/figures/cars.js');
  const g = carAtlas(), n = CAR_KINDS.reduce((a, k) => a + carGeometry(k, 'far').attributes.position.count, 0);
  assert.equal(g.attributes.position.count, n);
  assert.equal(g.attributes.aKind.array[n - 1], CAR_KINDS.length - 1);
  const P = new ParkedCars(); P.add(0, 0, 0, 0, { kind: 'sedan', paint: '#ff0000' }).add(5, 0, 0, 0, { kind: 'van', paint: '#00ff00' });
  const set = P.lodSet(carMaterial()); set.allFar();
  const far = set.meshes.find((m) => /far$/.test(m.name));
  assert.equal(far.count, 2);
  assert.deepEqual([...far.geometry.attributes.iKind.array.slice(0, 2)].sort(), [CAR_KINDS.indexOf('sedan'), CAR_KINDS.indexOf('van')].sort());
  assert.equal(set.meshes.filter((m) => m.visible !== false && m.count > 0).length, 1, 'all far: one draw');
});

test('distance LODs: each band\'s mesh shown only while the camera is in its range of the set\'s edge', async () => {
  const { distanceLods } = await import('../js/world/graph-heroes.js');
  const a = { visible: true }, b = { visible: true }, set = [{ x: 0, z: 0, r: 100, bands: [[a, 0, 260], [b, 260, 1600]] }];
  distanceLods(set, { position: { x: 200, z: 0 } }); assert.deepEqual([a.visible, b.visible], [true, false]);
  distanceLods(set, { position: { x: 1000, z: 0 } }); assert.deepEqual([a.visible, b.visible], [false, true]);
  distanceLods(set, { position: { x: 5000, z: 0 } }); assert.deepEqual([a.visible, b.visible], [false, false]);
});
