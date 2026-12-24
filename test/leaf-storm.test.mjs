// The storm of leaves (js/world/toolbox/effects/leaf-storm.js) and the woods seen from afar (js/engine/far-crowns.js). [ghisallo treatment, 24 Dec 2026]
import test from 'node:test';
import assert from 'node:assert/strict';
import * as THREE from '../vendor/three.js';
import { LeafStorm, strengthAt, gust } from '../js/world/toolbox/effects/leaf-storm.js';
import { crownUniforms, crownGround } from '../js/engine/far-crowns.js';

const frameAt = (s, lat) => ({ position: new THREE.Vector3(lat, s * .08, -s), right: new THREE.Vector3(1, 0, 0) });

test('it blows only in its stretches, and comes and goes without a step', () => {
  const Z = [{ fromM: 500, toM: 900, k: 1 }, { fromM: 300, toM: 1200, k: .1 }]; assert.equal(strengthAt(Z, 0), 0); assert.equal(strengthAt(Z, 700), 1); assert.equal(strengthAt(Z, 1100), .1); assert.equal(strengthAt([], 5), 0);
  let was = strengthAt(Z, 0); for (let s = 0; s < 1400; s += 2) { const k = strengthAt(Z, s); assert.ok(Math.abs(k - was) < .06, `${s} m`); was = k; }
  for (let t = 0; t < 300; t += .5) assert.ok(gust(t) > .2 && gust(t) < 1.7);
});
test('one draw in the air, those on the ground only near the rider and on the road\'s own height; fewer on Light', () => {
  const g = new THREE.Group(), L = new LeafStorm(g, { zones: [{ fromM: 100, toM: 500, k: 1 }], carpet: [{ fromM: 100, toM: 580, perM: 3 }], count: 900 }, { quality: 'balanced', frameAt, end: 1000 }), cam = { position: new THREE.Vector3(0, 26, -300) };
  assert.equal(L.mesh.geometry.instanceCount, 900); assert.equal(L.lying.length, 4); L.tick(.016, cam, 10); assert.equal(L.mesh.visible, false); assert.equal(L.lying.filter((m) => m.visible).length, 1);
  L.tick(.016, cam, 300); assert.equal(L.mesh.visible, true); assert.ok(L.lying.filter((m) => m.visible).length < 4); const P = L.uniforms.uPlane.value; assert.ok(Math.abs(P.x - 24.13) < .05, 'the plane lies on the road under the camera'); assert.ok(Math.abs(P.z + .08) < 1e-3);
  const M = new THREE.Matrix4(), p = new THREE.Vector3(); for (let i = 0; i < L.lying[0].count; i += 7) { L.lying[0].getMatrixAt(i, M); p.setFromMatrixPosition(M); const over = p.y + p.z * .08; assert.ok(over > .1 && over < .4); }
  L.dispose(); assert.equal(g.children.length, 0);
  const low = new LeafStorm(g, { zones: [], carpet: [{ fromM: 0, toM: 200 }], count: 900 }, { quality: 'low', frameAt, end: 1000 }); assert.equal(low.lying.length, 0); assert.ok(low.mesh.geometry.instanceCount < 350);
});
test('far woods: a route that does not ask keeps the ground\'s shader to the letter', () => {
  assert.deepEqual(crownUniforms({}), {}); assert.deepEqual(crownGround({}), { key: '', pars: '', surface: '', rock: '' });
  const U = crownUniforms({ crowns: { colors: ['#112233'] } }); assert.equal(U.uCrownC.value.length, 4); assert.match(crownGround(U).pars, /uCrownC\[4\]/);
});
