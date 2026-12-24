// [km18 treatment] a route's own savings (routes.js cardsM, pieces, shade): nothing is lost by them, and no other route has them unasked.
import test from 'node:test'; import assert from 'node:assert/strict';
import * as THREE from '../vendor/three.js'; import { gather } from '../js/engine/thin.js'; import { lessShade } from '../js/engine/sun-shadow.js';
test('small pieces join a neighbour and no corner is lost', () => {
  const cells = new Map([['0,0', Array(900).fill(1)], ['1,0', Array(30).fill(2)], ['1,1', Array(60).fill(3)], ['9,9', Array(12).fill(4)]]), all = [...cells.values()].flat().sort().join();
  gather(cells, 300); assert.equal([...cells.values()].flat().sort().join(), all); assert.equal(cells.size, 2); assert.equal(cells.get('9,9').length, 12);      // (one that stands alone stays)
});
test('shadows: far models none, small things in the near map only, the rest as they were', () => {
  const scene = new THREE.Scene(), S = {}, add = (name, r) => { const m = new THREE.Mesh(new THREE.SphereGeometry(r)); m.name = name; m.castShadow = true; scene.add(m); return m; };
  const far = add('Placed house LOD 2', 8), mid = add('Placed house LOD 1', 8), bird = add('Hummingbirds', .1), bench = add('bench', 1), house = add('Buildings', 80), rider = add('rider-body', 1);
  lessShade(S, scene, { smallM: 3, far: 'LOD 1', none: 'LOD 2|birds' }); assert.deepEqual([far, mid, bird, bench, house, rider].map((m) => m.castShadow), [false, true, false, true, true, true]); assert.deepEqual(S.small, [bench]); assert.deepEqual(S.farOnly, [mid]);
});
