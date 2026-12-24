// The vineyard terraces painted on slopes: where they lie, and that a route which doesn't ask keeps its shader. [lavaux treatment, 24 Dec 2026]
import test from 'node:test';
import assert from 'node:assert/strict';
import { vineMask, vineAt, vineSlopes } from '../js/world/toolbox/materials/vine-slopes.js';

test('the terraces lie inside their circles, soft at the rim', () => {
  const K = vineMask([{ x: 0, z: 0, r: 200 }, { x: 330, z: 0, r: 200 }]);
  assert.equal(vineAt(K, 0, 0), 1); assert.equal(vineAt(K, 0, 5000), 0); assert.ok(vineAt(K, 0, 190) < .6); assert.equal(K.data.length, K.w * K.h);
});
test('none without the scene field; pictures and colours with it', () => {
  assert.equal(vineSlopes(null, () => ({ x: 0, z: 0 })), null); assert.equal(vineSlopes({ spots: [] }, () => ({ x: 0, z: 0 })), null);
  const V = vineSlopes({ spots: [[46.4, 6.9, 200]] }, () => ({ x: 10, z: 20 })); assert.ok(V.uniforms.uVsM.value.isDataTexture); for (const u of Object.keys(V.uniforms)) assert.ok(V.pars.includes(u), u);
});
