// The parts that came with Sydney's treatment: the stream of bats (effects/evening-flight.js), fireworks from named places and during a stretch (effects/fireworks.js), Australian city kinds (city/kinds-australia.js), a street that ends (roadside/avenue.js openEnd).
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import * as THREE from '../vendor/three.js';
import { EveningFlight, evenPath } from '../js/world/toolbox/effects/evening-flight.js';
import { Fireworks } from '../js/world/toolbox/effects/fireworks.js';
import { KINDS } from '../js/world/toolbox/city/city-blocks.js';
import { unstep } from '../js/world/toolbox/city/old-town.js';
import { AUSTRALIA } from '../js/world/toolbox/city/kinds-australia.js';

test('evening flight: out for its stretch alone, one draw, half as many on Light', () => {
  const P = evenPath([[0, 10, 0], [100, 20, 0], [200, 30, 50]]); assert.equal(P.length, 16); assert.ok(P[0].distanceTo(new THREE.Vector3(0, 10, 0)) < 1e-6 && P.at(-1).distanceTo(new THREE.Vector3(200, 30, 50)) < 1e-6);
  const cfg = { fromM: 100, toM: 300, path: [[0, 0, 10], [0, 1, 20], [1, 2, 30]], count: 100 }, at = { toLocal: (la, lo) => ({ x: lo * 100, z: -la * 100 }) }, F = new EveningFlight(new THREE.Group(), cfg, at), L = new EveningFlight(new THREE.Group(), cfg, { ...at, low: true });
  assert.equal(F.mesh.geometry.instanceCount, 100); assert.equal(L.mesh.geometry.instanceCount, 50); F.tick(.1, 50); assert.equal(F.mesh.visible, false); for (let i = 0; i < 30; i++) F.tick(.1, 150); assert.equal(F.mesh.visible, true); assert.equal(F.u.uOn.value, 1); for (let i = 0; i < 40; i++) F.tick(.1, 400); assert.equal(F.mesh.visible, false); F.dispose(); L.dispose();
});
test('fireworks: from the places a scene names, while the ride is on the stretch; a scene that names none is as before', () => {
  const cam = new THREE.PerspectiveCamera(60, 1.6, .1, 5000), F = new Fireworks(new THREE.Group(), [], { seconds: 20 }); F.start(); assert.ok(!F.busy); F.ride(500); assert.ok(!F.busy, 'nothing to rise from');
  F.risesFrom([{ x: 1000, y: 100, z: 0 }], { high: [70, 190], during: [400, 600] }); F.ride(300); assert.ok(!F.busy); F.ride(500); assert.ok(F.busy); for (let i = 0; i < 60; i++) F.tick(.1, cam, 700);
  const S = F.S.filter((q) => q.w > -90); assert.ok(S.length > 3); for (const q of S) assert.ok(Math.abs(q.x - 1000) < 26 && q.y >= 170 && q.y <= 290); F.dispose();
});
test('Australian kinds: known to the city, and Sydney uses only kinds that exist', () => {
  for (const k in AUSTRALIA) { assert.ok(KINDS[k], k); assert.ok(AUSTRALIA[k].minM < AUSTRALIA[k].maxM); } const S = JSON.parse(readFileSync(new URL('../routes/scenes/sydney.json', import.meta.url))); for (const z of S.cityBlocks.zones) assert.ok(KINDS[z.kind], z.kind);
  const K = JSON.parse(readFileSync(new URL('../models/town/town-rk.json', import.meta.url))).assets; for (const t of S.oldTown.stretches) for (const h of t.houses || []) assert.ok(K[h], h);
});
test('a packed house kit gives back its numbers (tools/pack_town.py)', () => {
  const b64 = (a) => Buffer.from(Uint8Array.from(a)).toString('base64');
  assert.deepEqual([...new Uint8Array(unstep(b64([10, 246, 3, 4, 250, 255]), 1, 2))], [10, 4, 0, 254, 3, 253]);   // two numbers a corner: 10, 0, 3 and 4, 254, 253
  assert.deepEqual([...new Uint16Array(unstep(b64([44, 255, 1, 255]), 2, 1))], [300, 299]);
  const A = JSON.parse(readFileSync(new URL('../models/town/town-rk.json', import.meta.url))).assets; for (const [n, a] of Object.entries(A)) for (const L of a.lods) { assert.equal(L.d, 1, n); const I = new Uint16Array(unstep(L.i, 2, 1)), P = new Int16Array(unstep(L.p, 2, 4)); assert.equal(P.length, L.n * 4); assert.ok(I.every((i) => i < L.n), n); assert.ok(P.every((v) => Math.abs(v / L.s) < 40), n); }
});
